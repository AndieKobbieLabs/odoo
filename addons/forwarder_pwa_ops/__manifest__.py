{
    "name": "Forwarder Operations",
    "summary": "Pre-dispatch address risk and operational workflows for forwarders",
    "version": "20.0.1.1.0",
    "category": "Inventory/Inventory",
    "license": "LGPL-3",
    "depends": ["stock", "mail", "web"],
    "data": [
        "security/forwarder_groups.xml",
        "security/ir.access.csv",
        "data/ir_cron_data.xml",
        "views/stock_picking_views.xml",
        "views/forwarder_configuration_views.xml",
        "views/res_company_views.xml",
        "wizard/risk_override_views.xml",
    ],
    "installable": True,
    "application": False,
}
