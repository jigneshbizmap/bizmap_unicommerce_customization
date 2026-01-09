import requests
import frappe
import json

def update_unicommerce_access_token():
    """Fetch new Unicommerce access token and update Frappe Single DocType field."""

    url = "https://samex.unicommerce.co.in/oauth/token"
    params = {
        "grant_type": "password",
        "client_id": "my-trusted-client",
        "username": "suraj@emperorakbar.com",
        "password": "q!9F2jbNbaBRHQ4"
    }

    try:
        # Make GET request with query parameters
        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise HTTPError for 4xx/5xx

        data = response.json()
        access_token = data.get("access_token")
        if not access_token:
            frappe.log_error("Unicommerce Access Token Missing", str(data))
            return

        # Update Single DocType
        doc = frappe.get_single("Unicommerse API")
        doc.access_token = access_token
        doc.save(ignore_permissions=True)

        frappe.db.commit()
        frappe.logger().info("Unicommerce Access Token Updated Successfully")

    except requests.exceptions.HTTPError as e:
        frappe.log_error(f"Unicommerce HTTP Error: {e}", frappe.get_traceback())
    except Exception as e:
        frappe.log_error(f"Unicommerce Token Update Failed: {e}", frappe.get_traceback())





def sync_products_items_to_unicommerce():
    # ─────────────────────────────────────────────
    # Unicommerce configuration
    # ─────────────────────────────────────────────
    UNICOMMERCE_BASE_URL = "https://samex.unicommerce.co.in"
    ACCESS_TOKEN = "1b527806-ae92-489e-9f35-7b71342c0fa8"

    api_url = f"{UNICOMMERCE_BASE_URL}/services/rest/v1/catalog/itemTypes/createOrEdit"

    headers = {
        "Authorization": f"bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    # ─────────────────────────────────────────────
    # Fetch ONLY Products items
    # ─────────────────────────────────────────────
    items = frappe.get_all(
        "Item",
        filters={
            "item_group": "Products",
            "sync_with_unicommerce": 1,
            "custom_is_unicommerce_item": 1,
            "disabled": 0
        },
        fields=[
            "item_code",
            "unicommerce_item_length",
            "unicommerce_item_width",
            "unicommerce_item_height",
            "weight_per_unit",
            "custom_mrp"
        ]
    )

    print(f"🔄 Found {len(items)} Products items to sync")

    # ─────────────────────────────────────────────
    # Build itemTypes payload (DOC-COMPLIANT)
    # ─────────────────────────────────────────────
    item_types = []

    for item in items:
        item_types.append({
            "skuCode": item.item_code,
            "length": item.unicommerce_item_length or 0,   # mm
            "width": item.unicommerce_item_width or 0,     # mm
            "height": item.unicommerce_item_height or 0,   # mm
            "weight": int((item.weight_per_unit or 0) * 1000),  # kg → grams
            "maxRetailPrice": item.custom_mrp or 0
        })

    payload = {
        "itemTypes": item_types
    }

    # ─────────────────────────────────────────────
    # API Call
    # ─────────────────────────────────────────────
    response = requests.post(
        api_url,
        headers=headers,
        data=json.dumps(payload),
        timeout=60
    )

    result = response.json()

    if not result.get("successful"):
        frappe.log_error(
            title="Unicommerce Item Sync Failed",
            message=json.dumps(result, indent=2)
        )
        print("❌ Sync failed")
        return

    print(f"✅ Successfully synced {len(item_types)} items")
