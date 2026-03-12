{
    'name': 'OdooMind - AI Assistant for Odoo',
    'version': '1.0',
    'summary': 'Conversational AI Assistant to control Odoo via natural language.',
    'description': """
    OdooMind lets users interact with Odoo using text or voice commands.
    Example:
    "Create a quotation for Abebe for 10 laptops at 20,000 birr each."
    """,
    'author': 'Beltech Solutions',
    'category': 'Productivity',
    'depends': ['base', 'sale'],
    'data': [
        'security/ir.model.access.csv',
        # 'views/sales_order_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            # 'odoomind/static/src/css/fa6.css',
            'odoomind/static/src/xml/odoomind_systray.xml',
            # '/odoomind/static/src/xml/odoomind_chatbox.xml',
            'odoomind/static/src/js/odoomind_systray.js',
            'odoomind/static/src/css/odoomind_systray.css',
        ],
    },
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}
