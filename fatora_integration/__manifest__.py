# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Fatora Integration - Jordan E-Invoicing',
    'version': '1.0',
    'category': 'Accounting/Localizations/EDI',
    'summary': 'Jordan E-Invoicing Integration with JoFatora (ISTD)',
    'description': """
Jordan E-Invoicing Integration
================================

This module integrates Odoo with Jordan's mandatory JoFatora e-invoicing system 
operated by the Income and Sales Tax Department (ISTD).

Key Features:
-------------
* Automatic invoice submission to JoFatora upon validation
* OAuth authentication with automatic token refresh
* QR code reception and storage from ISTD
* Support for B2B, B2C, and B2G transactions
* POS integration - automatic submission of POS invoices
* Comprehensive audit logging for compliance
* Message thread integration - complete submission history in chatter
* Attachment storage - request/response payloads and QR codes
* Retry mechanism for failed submissions
* Test and Production environment support
* Batch invoice submission (up to 100 invoices)
* Invoice validation before submission
* Pre-configured Jordan tax rates (0%, 4%, 10%, 16%)
* Multi-branch support with branch code configuration
* 7-year compliance archival

Requirements:
-------------
* Valid JoFatora API credentials (OAuth Client ID/Secret or Bearer Token)
* Company Tax ID registered with ISTD
* Internet connectivity for API communication

Configuration:
--------------
Go to Settings > Accounting > JoFatora E-Invoicing Integration to configure:
* Authentication Mode (OAuth or Bearer Token)
* OAuth Client ID and Client Secret (for production)
* API Endpoint (Test/Production)
* Company Tax ID
* Branch Code (for multi-branch companies)
* Enable/Disable integration
* Advanced options (payload signing, offline queue, auto-retry)

POS Integration:
----------------
POS orders automatically generate invoices that are submitted to JoFatora.
QR codes are stored in the invoice and available for printing on POS receipts.
Flow: POS Order → Invoice (account.move) → JoFatora Submission

Tax Configuration:
------------------
Pre-configured Jordan tax rates are automatically installed:
* Jordan VAT 16% (standard rate)
* Jordan VAT 10% (special rate)
* Jordan VAT 4% (reduced rate)
* Jordan Zero-Rated 0%
* Jordan Tax Exempt

Access these in: Accounting → Configuration → Taxes

Compliance:
-----------
This module helps businesses comply with Jordan's e-invoicing mandate 
effective April 1, 2025. All submissions are logged and archived for 
7 years to meet ISTD audit requirements.
    """,
    'author': 'Odoo S.A.',
    'website': 'https://www.odoo.com',
    'depends': [
        'account',      # Accounting - Required for invoice integration
        'sale',         # Sales - Required for sales orders
        'stock',        # Inventory - Required for stock/warehouse management
        'point_of_sale', # POS - Required for Point of Sale integration
        'base',         # Base - Core Odoo functionality
    ],
    'data': [
        'security/jofotara_security.xml',
        'security/ir.model.access.csv',
        'data/jofotara_cron_data.xml',
        'views/res_config_settings_views.xml',
        'views/account_move_views.xml',
        'views/jofotara_audit_log_views.xml',
        'views/jofotara_menu.xml',
        'wizards/jofotara_batch_submit_views.xml',
        'wizards/jofotara_environment_switch_views.xml',
        'report/account_invoice_report_template.xml',
        'report/jofotara_validated_invoices_report.xml',
    ],
    'external_dependencies': {
        'python': [
            'requests',
            'qrcode',
            'cryptography',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
