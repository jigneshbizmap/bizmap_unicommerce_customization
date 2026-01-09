
import frappe

import frappe

def on_item_update(doc, method):
    if not doc.sync_with_unicommerce:
        return

    if not frappe.db.exists(
        "Ecommerce Item",
        {
            "erpnext_item_code": doc.item_code,
            "integration": "Unicommerce",
        },
    ):
        return

    frappe.enqueue(
        "exim.api.sync_item_to_unicommerce",
        queue="short",
        item_code=doc.item_code,
        enqueue_after_commit=True,
    )


def sync_item_to_unicommerce(item_code):
    from ecommerce_integrations.unicommerce.product import upload_items_to_unicommerce
    upload_items_to_unicommerce([item_code])


from ecommerce_integrations.unicommerce.api_client import UnicommerceAPIClient
from ecommerce_integrations.unicommerce.utils import create_unicommerce_log
from datetime import datetime, timedelta
import time



@frappe.whitelist()
def sync_unicommerce_shipment_status():
    frappe.enqueue("exim.api.sync_unicommerce_shipment_status_worker")
    return "Sync started"

@frappe.whitelist()
def sync_unicommerce_shipment_status_worker():
    client = UnicommerceAPIClient()
    settings = frappe.get_cached_doc("Unicommerce Settings")
    facilities = settings.get_integration_to_erpnext_wh_mapping().keys()

    total_packages = 0
    updated_packages = 0
    errors = []

    for facility in facilities:
        one_hour_ago = int(time.mktime((datetime.now() - timedelta(hours=1)).timetuple()))
        packages = client.search_shipping_packages(facility_code=facility, updated_since=one_hour_ago)

        if packages is None:
            errors.append(f"API failed for facility {facility}")
            continue

        total_packages += len(packages)

        for pkg in packages:
            success = update_sales_invoice_from_package(pkg)
            if success:
                updated_packages += 1

    # Log summary only
    summary = (
        f"Unicommerce Shipment Sync Completed:\n"
        f"Total packages: {total_packages}\n"
        f"Updated packages: {updated_packages}\n"
        f"Errors: {len(errors)}\n"
    )
    if errors:
        summary += "\n".join(errors)

    frappe.log_error(title="Unicommerce Shipment Sync Summary", message=summary)
    return summary

def update_sales_invoice_from_package(pkg):
    shipment_code = pkg.get("code")
    status = pkg.get("status")
    tracking_code = pkg.get("trackingNumber")
    shipping_provider = pkg.get("shippingProvider")
    shipping_method = pkg.get("shippingMethod")

    if not shipment_code:
        return False

    invoice_name = frappe.db.get_value(
        "Sales Invoice",
        {"unicommerce_shipping_package_code": shipment_code},
        "name"
    )

    if not invoice_name:
        return False

    frappe.db.set_value(
        "Sales Invoice",
        invoice_name,
        {
            "unicommerce_shipping_package_status": status,
            "unicommerce_tracking_code": tracking_code,
            "unicommerce_shipping_provider": shipping_provider,
            "unicommerce_shipping_method": shipping_method,
            "unicommerce_manifest_generated": 1
            if status in ["DISPATCHED", "DELIVERED"] else 0,
        },
        update_modified=False,
    )
    return True



# delivery_note.py overrides
def create_delivery_note(so, sales_invoice):
	try:
		from frappe.model.mapper import make_mapped_doc

		# 1️⃣ Create DN from Sales Order (DO NOT clear items)
		res = make_mapped_doc(
			method="erpnext.selling.doctype.sales_order.sales_order.make_delivery_note",
			source_name=so.name,
		)

		# 2️⃣ Build SI item map using so_detail
		si_item_map = {
			item.so_detail: item
			for item in sales_invoice.items
			if item.so_detail
		}

		final_items = []

		# 3️⃣ Update mapped DN items
		for dn_item in res.items:
			si_item = si_item_map.get(dn_item.so_detail)
			if not si_item:
				continue

			dn_item.qty = si_item.qty
			dn_item.rate = si_item.rate
			dn_item.amount = si_item.amount
			dn_item.warehouse = si_item.warehouse
			dn_item.batch_no = si_item.batch_no
			dn_item.against_sales_invoice = sales_invoice.name
			dn_item.si_detail = si_item.name

			final_items.append(dn_item)

		# 4️⃣ Keep only matched items
		res.items = final_items

		# 5️⃣ Copy taxes from SI
		res.taxes = []
		for tax in sales_invoice.taxes:
			res.append(
				"taxes",
				{
					"charge_type": tax.charge_type,
					"account_head": tax.account_head,
					"tax_amount": tax.tax_amount,
					"description": tax.description,
					"item_wise_tax_detail": tax.item_wise_tax_detail,
					"dont_recompute_tax": tax.dont_recompute_tax,
				},
			)

		# 6️⃣ Unicommerce refs
		res.unicommerce_order_code = sales_invoice.unicommerce_order_code
		res.unicommerce_shipment_id = sales_invoice.unicommerce_shipping_package_code

		res.save()
		res.submit()

		create_unicommerce_log(method="create_delivery_note", status="Success", make_new=True)
		frappe.flags.request_id = None
		return res

	except Exception as e:
		create_unicommerce_log(status="Error", exception=e, rollback=True)
		raise
     


invoice.py
import frappe
from typing import Any, Dict, List, Optional
from frappe.utils import cint
from ecommerce_integrations.unicommerce.constants import MODULE_NAME
from ecommerce_integrations.ecommerce_integrations.doctype.ecommerce_item import ecommerce_item
from ecommerce_integrations.unicommerce.invoice import _assign_wh_and_so_row
from ecommerce_integrations.unicommerce import WHAllocation

from typing import Any, Dict, List, NewType, Optional

JsonDict = Dict[str, Any]
SOCode = NewType("SOCode", str)

ItemWHAlloc = Dict[str, str]


WHAllocation = Dict[SOCode, List[ItemWHAlloc]]

def _get_line_items(
	line_items,
	warehouse: str,
	so_code: str,
	cost_center: str,
	warehouse_allocations: Optional[WHAllocation] = None,
) -> List[Dict[str, Any]]:
	""" Invoice items can be different and are consolidated, hence recomputing is required """

	# 🔹 STEP 1: Fetch Sales Order Items (for so_detail mapping)
	so_items = frappe.get_all(
		"Sales Order Item",
		filters={"parent": so_code},
		fields=["name", "item_code"],
	)

	# item_code → [so_item_name, so_item_name]
	so_item_map = {}
	for row in so_items:
		so_item_map.setdefault(row.item_code, []).append(row.name)

	si_items = []

	# 🔹 STEP 2: Create Sales Invoice Items
	for item in line_items:
		item_code = ecommerce_item.get_erpnext_item_code(
			integration=MODULE_NAME, integration_item_code=item["itemSku"]
		)

		for __ in range(cint(item["quantity"])):
			so_detail = None

			# Fallback mapping using item_code
			if item_code in so_item_map and so_item_map[item_code]:
				so_detail = so_item_map[item_code].pop(0)

			si_items.append(
				{
					"item_code": item_code,
					# Note: Discount is already removed from this price.
					"rate": item["unitPrice"],
					"qty": 1,
					"stock_uom": "Nos",
					"warehouse": warehouse,
					"cost_center": cost_center,
					"sales_order": so_code,
					"so_detail": so_detail,  # ✅ KEY FIX
				}
			)

	# 🔹 STEP 3: Warehouse allocation overrides (BEST & EXACT)
	if warehouse_allocations:
		return _assign_wh_and_so_row(si_items, warehouse_allocations, so_code)

	return si_items