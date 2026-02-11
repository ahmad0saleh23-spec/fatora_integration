# Changelog

All notable changes to the JoFotara E-Invoicing Integration module will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-XX

### Added
- Initial release of JoFotara E-Invoicing Integration
- Automatic invoice submission to JoFotara upon validation
- QR code reception and storage from ISTD
- Support for B2B, B2C, and B2G transaction types
- Configuration panel for API credentials and settings
- Test and Production environment support
- Connection testing functionality
- Comprehensive audit logging with 7-year retention
- Retry mechanism for failed submissions with exponential backoff
- Batch invoice submission (up to 100 invoices)
- Pre-submission invoice validation
- QR code printing on invoice documents
- Multi-company support
- Role-based access control (User and Administrator groups)
- Invoice status tracking
- Manual retry for failed submissions
- Environment switching with confirmation
- Validated invoice write protection
- Complete API error handling
- Security features (token encryption, HTTPS-only)

### Security
- API Bearer Tokens encrypted before database storage
- Tokens masked in audit logs
- HTTPS-only communication with ISTD
- Write protection for validated invoices

### Documentation
- Complete setup guide
- User documentation
- Technical documentation
- README with troubleshooting
- Module description page

## [Unreleased]

### Planned Features
- Bulk invoice cancellation support
- Enhanced reporting and analytics
- Email notifications for failed submissions
- Webhook support for real-time status updates
- Credit note support
- Multi-language support (Arabic/English)

---

For support and questions, please contact your Odoo implementation partner or ISTD JoFotara support.
