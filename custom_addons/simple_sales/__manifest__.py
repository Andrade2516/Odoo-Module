
{
    'name': 'Simple Sales',
    'version': '19.0.1.3.0',
    'category': 'Sales',
    'summary': 'Simple custom sales management module',
    'description': """
        Simple Sales
        ============

        A lightweight sales management module
        developed as a custom Odoo 19 project.

        Features:
        - Sales order management
        - Customer selection
        - Product selection
        - Automatic calculations
        - Automatic product taxes
        - Sales order states
    """,
    'author': 'Tu nombre',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'product',
        'account',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence_data.xml',
        'views/sale_order_views.xml',



],
    'installable': True,
    'application': True,
}
