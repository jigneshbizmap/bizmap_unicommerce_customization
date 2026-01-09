import frappe
import requests
import random
import json


def sync_item_group_with_unicommerce(doc, method):
    try:
        # Run only when checkbox is checked
        if not doc.custom_sync_item_group_with_unicommerce_category:
            return

        settings = frappe.get_single("Unicommerse API")
        access_token = settings.access_token

        if not access_token:
            frappe.throw("Access Token not found in Unicommerse API DocType or it is expired.")

        if not doc.unicommerce_product_category:

            # Generate new code
            random_number = random.randint(100, 999)
            category_code = f"{doc.name.upper().replace(' ', '')}{random_number}"

            #Ensure category_code is unique
            exists = frappe.db.exists(
                "Item Group",
                {"unicommerce_product_category": category_code}
            )

            if exists:
                frappe.throw(
                    f"Generated category code '{category_code}' already exists in Item Group: {exists}"
                )

            doc.db_set("unicommerce_product_category", category_code)

        else:
            # Do NOT modify if already exists
            category_code = doc.unicommerce_product_category

        
        hsn_code = doc.gst_hsn_code or ""

        
        payload = {
            "category": {
                "code": category_code,
                "name": doc.name,
                "hsnCode": hsn_code,
                "gstTaxTypeCode": "18",
                "taxTypeCode": "",
                "itemDetailFieldsText": "",
                "grnExpiryTolerance": 0,
                "dispatchExpiryTolerance": 0,
                "returnExpiryTolerance": 0,
                "expirable": False,
                "shelfLife": 0
            }
        }

        url = "https://samex.unicommerce.co.in/services/rest/v1/product/category/addOrEdit"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"bearer {access_token}"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code != 200:
            frappe.throw(f"Unicommerce API Error: {response.text}")

        frappe.logger("unicommerce").info(
            f"Item Group '{doc.name}' synced successfully. Response: {response.text}"
        )

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Unicommerce Item Group Sync Failed")
        frappe.throw(str(e))