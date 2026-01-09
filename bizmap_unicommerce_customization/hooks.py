app_name = "bizmap_unicommerce_customization"
app_title = "Bizmap Unicommerce Customization"
app_publisher = "jignesh.chaudhary@bizmap.in"
app_description = "jignesh.chaudhary@bizmap.in"
app_email = "jignesh.chaudhary@bimap.in"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "bizmap_unicommerce_customization",
# 		"logo": "/assets/bizmap_unicommerce_customization/logo.png",
# 		"title": "Bizmap Unicommerce Customization",
# 		"route": "/bizmap_unicommerce_customization",
# 		"has_permission": "bizmap_unicommerce_customization.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/bizmap_unicommerce_customization/css/bizmap_unicommerce_customization.css"
# app_include_js = "/assets/bizmap_unicommerce_customization/js/bizmap_unicommerce_customization.js"

# include js, css files in header of web template
# web_include_css = "/assets/bizmap_unicommerce_customization/css/bizmap_unicommerce_customization.css"
# web_include_js = "/assets/bizmap_unicommerce_customization/js/bizmap_unicommerce_customization.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "bizmap_unicommerce_customization/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "bizmap_unicommerce_customization/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "bizmap_unicommerce_customization.utils.jinja_methods",
# 	"filters": "bizmap_unicommerce_customization.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "bizmap_unicommerce_customization.install.before_install"
# after_install = "bizmap_unicommerce_customization.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "bizmap_unicommerce_customization.uninstall.before_uninstall"
# after_uninstall = "bizmap_unicommerce_customization.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "bizmap_unicommerce_customization.utils.before_app_install"
# after_app_install = "bizmap_unicommerce_customization.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "bizmap_unicommerce_customization.utils.before_app_uninstall"
# after_app_uninstall = "bizmap_unicommerce_customization.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "bizmap_unicommerce_customization.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Item": {
        "on_update": "bizmap_unicommerce_customization.api.on_item_update"
    },
    "Item Group":{
      "validate": "bizmap_unicommerce_customization.item_group.sync_item_group_with_unicommerce",
    }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
	"cron": {
        "0 */8 * * *": [
            "exim.exim.doctype.unicommerce_api_file.update_unicommerce_access_token"
        ],
        "*/10 * * * *": [
            "bizmap_unicommerce_customization.api.sync_unicommerce_shipment_status"
        ]
    }
    
}

# Testing
# -------

# before_tests = "bizmap_unicommerce_customization.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
    "ecommerce_integrations.unicommerce.delivery_note.create_delivery_note": "bizmap_unicommerce_customization.api.create_delivery_note"
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "bizmap_unicommerce_customization.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["bizmap_unicommerce_customization.utils.before_request"]
# after_request = ["bizmap_unicommerce_customization.utils.after_request"]

# Job Events
# ----------
# before_job = ["bizmap_unicommerce_customization.utils.before_job"]
# after_job = ["bizmap_unicommerce_customization.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"bizmap_unicommerce_customization.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# hooks.py


fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            [
                "name",
                "in",
                [   
                    "Sales Invoice Item-so_detail",
                    "Delivery Note Item-so_detail",
                    "Item-unicommerce_item_length",
                    "Item-unicommerce_item_width",
                    "Item-unicommerce_item_height",
                    "Item Group-custom_sync_item_group_with_unicommerce_category"
                ]
            ]
        ]
    },
    {
        "dt": "Client Script",
        "filters": [
            [
                "name",
                "in",
                [
                    "Sync Shipment Status"
                ]
            ]
        ]
    }
]



import ecommerce_integrations.unicommerce.invoice as invoice
from bizmap_unicommerce_customization.api import _get_line_items

invoice._get_line_items = _get_line_items