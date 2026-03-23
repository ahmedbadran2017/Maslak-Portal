app_name = "maslak_portal"
app_title = "Maslak Portal"
app_publisher = "Maslak Group"
app_description = "Internal management portal for Maslak Group sourcing operations"
app_email = "info@maslak.group"
app_license = "MIT"

# Website route rules - serves the Vue SPA for all /maslak/* routes
website_route_rules = [
    {"from_route": "/maslak/<path:app_path>", "to_route": "maslak"},
    {"from_route": "/maslak", "to_route": "maslak"},
]

# Guest-accessible methods (no login required)
guest_methods = [
    "maslak_portal.api.auth.client_login",
]

# Install / Migrate hooks
after_install = "maslak_portal.install.after_install"
after_migrate = ["maslak_portal.install.after_migrate"]

# Whitelisted methods
override_whitelisted_methods = {}

# Fixtures - export custom fields when doing bench export-fixtures
fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            ["name", "in", [
                # Customer custom fields for Maslak clients
                "Customer-custom_maslak_client_type",
                "Customer-custom_sourcing_markets",
                "Customer-custom_commission_model",
                "Customer-custom_commission_rate",
                "Customer-custom_account_manager",
                "Customer-custom_agreement_document",
                "Customer-custom_portal_access",
                "Customer-custom_preferred_categories",
                "Customer-custom_portal_password_set",
            ]]
        ]
    }
]
