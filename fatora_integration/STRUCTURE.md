# Module Structure

This document describes the complete structure of the `fatora_integration` module.

## Directory Structure

```
fatora_integration/
├── __init__.py                          # Main module initialization
├── __manifest__.py                      # Module metadata and dependencies
├── README.md                            # User-facing documentation
├── LICENSE                              # LGPL-3 license
├── CHANGELOG.md                         # Version history
├── STRUCTURE.md                         # This file
├── requirements.txt                     # Python dependencies
├── .gitignore                          # Git ignore rules
│
├── doc/                                # Documentation
│   └── setup_guide.md                  # Installation and setup guide
│
├── lib/                                # Business logic library
│   ├── __init__.py
│   ├── jofotara_api_client.py         # API communication (Task 3)
│   ├── jofotara_validator.py          # Invoice validation (Task 5)
│   └── jofotara_qr_handler.py         # QR code processing (Task 6)
│
├── models/                             # Odoo models
│   ├── __init__.py
│   ├── res_config_settings.py         # Configuration model (Task 2)
│   ├── account_move.py                # Invoice extension (Task 8, 10)
│   └── jofotara_audit_log.py          # Audit logging (Task 7)
│
├── wizards/                            # Wizard models
│   ├── __init__.py
│   ├── jofotara_batch_submit.py       # Batch submission (Task 15)
│   └── jofotara_batch_submit_views.xml # Batch wizard views (Task 15)
│
├── views/                              # XML views
│   ├── res_config_settings_views.xml  # Settings panel (Task 2)
│   ├── account_move_views.xml         # Invoice views (Task 8)
│   ├── jofotara_audit_log_views.xml   # Audit log views (Task 7)
│   └── jofotara_menu.xml              # Menu items
│
├── report/                             # Report templates
│   └── account_invoice_report_template.xml # Invoice with QR (Task 12)
│
├── security/                           # Access control
│   ├── jofotara_security.xml          # User groups and rules
│   └── ir.model.access.csv            # Model access rights
│
└── static/                             # Static assets
    └── description/
        ├── index.html                  # Module description page
        └── icon.svg                    # Module icon

```

## File Status

### ✅ Completed (Task 1)

All foundational files have been created:

- Module structure and directories
- `__manifest__.py` with complete metadata
- `__init__.py` files for all packages
- Security files (groups, access rules)
- Module icon and description
- Documentation (README, setup guide)
- Placeholder files for future tasks

### 🔄 To Be Implemented

The following files contain placeholders and will be implemented in subsequent tasks:

**Task 2**: Configuration model and settings panel
- `models/res_config_settings.py`
- `views/res_config_settings_views.xml`

**Task 3**: API client
- `lib/jofotara_api_client.py`

**Task 5**: Data validator
- `lib/jofotara_validator.py`

**Task 6**: QR code handler
- `lib/jofotara_qr_handler.py`

**Task 7**: Audit logger
- `models/jofotara_audit_log.py`
- `views/jofotara_audit_log_views.xml`

**Task 8**: Invoice model extension
- `models/account_move.py`
- `views/account_move_views.xml`

**Task 10**: Invoice submission logic
- Additional methods in `models/account_move.py`

**Task 12**: Invoice printing with QR code
- `report/account_invoice_report_template.xml`

**Task 15**: Batch submission
- `wizards/jofotara_batch_submit.py`
- `wizards/jofotara_batch_submit_views.xml`

## Dependencies

### Odoo Modules
- `account` - Accounting/Invoicing functionality
- `base` - Core Odoo framework

### Python Packages
- `requests` - HTTP client for API communication
- `qrcode` - QR code generation
- `Pillow` - Image processing
- `cryptography` - Token encryption

## Key Features by Component

### Configuration (`res_config_settings`)
- API credentials management
- Environment selection (Test/Production)
- Connection testing
- Token encryption

### Invoice Extension (`account_move`)
- JoFotara status tracking
- QR code storage
- Automatic submission on validation
- Manual retry functionality

### API Client (`jofotara_api_client`)
- HTTPS communication with ISTD
- Bearer token authentication
- Retry logic with exponential backoff
- Error handling

### Validator (`jofotara_validator`)
- Required fields validation
- Tax rate compliance (0%, 4%, 10%, 16%)
- Invoice total verification
- Partner information validation

### QR Handler (`jofotara_qr_handler`)
- Base64 image decoding
- QR format validation
- QR code generation
- Storage preparation

### Audit Logger (`jofotara_audit_log`)
- Complete API transaction logging
- Token masking for security
- 7-year retention
- Searchable audit trail

### Batch Submission (`jofotara_batch_submit`)
- Sequential invoice processing
- Progress tracking
- Success/failure summary
- 100 invoice limit

## Security Model

### User Groups
1. **JoFotara User**
   - View invoice status
   - Retry failed submissions
   - View own company's data

2. **JoFotara Administrator**
   - Full configuration access
   - View all audit logs
   - Manage integration settings
   - Switch environments

### Access Control
- Multi-company record rules
- Encrypted token storage
- HTTPS-only communication
- Write protection for validated invoices

## Next Steps

After Task 1 completion, proceed with:
1. **Task 2**: Implement configuration model and settings panel
2. **Task 3**: Implement API client
3. **Task 4**: Checkpoint - Test API client and configuration
4. Continue with remaining tasks as per implementation plan

## Notes

- All placeholder files include comments indicating which task will implement them
- The module follows Odoo's standard structure and naming conventions
- Security and access control are configured from the start
- Documentation is comprehensive and user-friendly
- The structure supports incremental development and testing
