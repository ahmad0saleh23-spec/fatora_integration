# Jordan - JoFotara E-Invoicing Integration

## Overview

This Odoo module integrates with Jordan's mandatory **JoFotara** e-invoicing system operated by the Income and Sales Tax Department (ISTD). It enables automatic submission of invoices to ISTD for validation and compliance with Jordan's e-invoicing mandate effective **April 1, 2025**.

## Features

- ✅ Automatic invoice submission to JoFotara upon validation
- ✅ **OAuth 2.0 and Bearer Token authentication** support
- ✅ QR code reception and storage from ISTD
- ✅ Support for B2B, B2C, and B2G transactions
- ✅ **Point of Sale (POS) integration** - automatic submission of POS invoices
- ✅ **Pre-configured Jordan tax rates** (16%, 10%, 4%, 0%, Exempt)
- ✅ Comprehensive audit logging (7-year retention)
- ✅ Intelligent retry mechanism for failed submissions
- ✅ Test and Production environment support
- ✅ Batch invoice submission (up to 100 invoices)
- ✅ Pre-submission invoice validation
- ✅ QR code printing on invoice documents
- ✅ **Message thread integration** - submission history in invoice chatter
- ✅ **Attachment storage** - request/response payloads and QR codes
- ✅ Multi-company and multi-branch support

## Requirements

### System Requirements
- Odoo 16.0 or later
- Python 3.8 or later
- Internet connectivity for API communication

### Python Dependencies
```bash
pip install requests qrcode cryptography
```

### JoFotara Requirements
- Valid API credentials from ISTD:
  - **OAuth Mode**: Client ID and Client Secret
  - **Bearer Token Mode**: API Bearer Token
- Company Tax ID registered with ISTD
- Company Registration Number (optional)
- Branch Code (for multi-branch operations)
- API endpoint access (test and/or production)

## Installation

1. Copy this module to your Odoo addons directory
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Update the app list in Odoo
4. Install the module from Apps menu

## Configuration

### Initial Setup

1. Navigate to **Settings → JoFotara Government Integration**
2. Enable the integration
3. Select your **Environment**: "Test" or "Production"
4. Configure **Company Information**:
   - **Company Tax ID**: Your company's tax identification number
   - **Company Registration Number**: Your commercial registration number
   - **Branch Code**: Your branch identifier (for multi-branch operations)
5. Choose **Authentication Mode**:
   
   **Option A: OAuth Authentication (Recommended)**
   - **Client ID**: Your ISTD-provided OAuth client ID
   - **Client Secret**: Your ISTD-provided OAuth client secret
   - Click **Generate Token** to obtain access token
   
   **Option B: Bearer Token Authentication**
   - **API Bearer Token**: Your ISTD-provided authentication token
   
6. Click **Test Connection** to verify credentials
7. Configure **Advanced Options** (optional):
   - Enable digital certificate signing
   - Enable offline queue for POS
   - Set auto-retry interval

### Environment Configuration

**Test Environment:**
- Use for testing and development
- Does not affect live tax reporting
- Warning banner displayed in UI

**Production Environment:**
- Use for live invoice submissions
- Submissions count toward tax compliance
- Requires confirmation when switching from Test

## Usage

### Automatic Submission

When the integration is enabled, invoices are automatically submitted to JoFotara when validated:

1. Create an invoice as usual
2. Validate the invoice
3. Module automatically submits to JoFotara
4. QR code is received and stored
5. Invoice status updated to "Validated by ISTD"
6. Submission details logged in invoice chatter
7. Request/response payloads saved as attachments

### POS Integration

Point of Sale orders automatically integrate with JoFotara:

1. Complete a POS order and payment
2. POS generates an accounting invoice
3. Invoice is automatically submitted to JoFotara
4. QR code is received and can be printed on receipt
5. All POS invoices follow the same validation flow

**Note**: Integration works through the invoice layer (POS → Invoice → JoFotara), not directly from POS to JoFotara.

### Manual Retry

If a submission fails:

1. Open the failed invoice
2. Review the error message
3. Correct any issues
4. Click **Retry Submission** button

### Batch Submission

To submit multiple invoices:

1. Go to **Accounting → Customers → Invoices**
2. Select up to 100 invoices
3. Click **Action → Submit to JoFotara**
4. Monitor progress in the wizard
5. Review summary of results

### Invoice Status

Each invoice displays its JoFotara status:

- **Not Submitted**: Not yet sent to JoFotara
- **Submitting**: Submission in progress
- **Submitted**: Successfully sent, awaiting validation
- **Validated**: Approved by ISTD with QR code
- **Failed**: Submission failed (retry available)
- **Disabled**: Integration is disabled

### Message Thread

All JoFotara submission events are logged in the invoice chatter:

- Submission attempts with timestamps
- Validation confirmations
- Error messages with details
- Retry attempts
- Complete submission history

Access the chatter from the invoice form view to review the complete submission timeline.

### Attachments

The module automatically stores:

- **Request Payload**: JSON data sent to JoFotara (`jofotara_request_*.json`)
- **Response Data**: Complete API response (`jofotara_response_*.json`)
- **QR Code Image**: PNG image of the QR code (`jofotara_qr_code_*.png`)

All attachments are accessible from the invoice's Attachments section and retained for 7 years.

## Tax Configuration

The module includes pre-configured Jordan tax rates:

- **Standard VAT (16%)**: Default sales and purchase tax
- **Reduced VAT (10%)**: Reduced rate for specific goods/services
- **Reduced VAT (4%)**: Lower reduced rate
- **Zero-rated (0%)**: Zero-rated transactions (exports, etc.)
- **Exempt**: Tax-exempt transactions

Access and configure taxes from **Accounting → Configuration → Taxes**.

The validator ensures only compliant Jordan tax rates (0%, 4%, 10%, 16%) are used in submissions.

## Audit Logs

Access audit logs from **Accounting → Configuration → JoFotara Audit Logs**

Logs include:
- Timestamp of API call
- Invoice reference
- Request payload (with masked token)
- Response status and body
- Error messages (if any)
- Retry count

Logs are retained for 7 years for compliance.

## Error Handling

### Network Errors
- Automatic retry with exponential backoff (3 attempts)
- Delays: 1s, 2s, 4s between retries
- Manual retry available after exhaustion

### Authentication Errors
- No automatic retry
- Administrator notification
- Check API token configuration

### Validation Errors
- No automatic retry
- Clear error messages
- Indicates which fields need correction

## Security

- OAuth tokens and Bearer tokens are encrypted in database
- Automatic token refresh for OAuth mode
- Tokens are masked in audit logs
- HTTPS-only communication with ISTD
- Optional digital certificate signing support
- Role-based access control:
  - **JoFotara User**: View status, retry submissions
  - **JoFotara Administrator**: Full configuration access
- Validated invoices are write-protected
- Multi-company data isolation

## Troubleshooting

### Connection Test Fails

**Problem**: "Authentication failed" error

**Solutions**:
- **OAuth Mode**: 
  - Verify Client ID and Client Secret are correct
  - Click "Generate Token" to obtain a fresh access token
  - Check token expiry date
- **Bearer Token Mode**:
  - Verify Bearer Token is correct and not expired
- Check API endpoint URL matches your environment
- Ensure internet connectivity
- Verify ISTD service is operational

### Invoice Submission Fails

**Problem**: "Validation error" from ISTD

**Solutions**:
- Review error message details
- Check all required fields are filled
- Verify tax rates are valid (0%, 4%, 10%, 16%)
- Ensure invoice totals are correct
- Verify partner information is complete

### QR Code Not Appearing

**Problem**: QR code missing on printed invoice

**Solutions**:
- Verify invoice status is "Validated"
- Check QR code field is populated
- Review submission history in invoice chatter
- Check attachments for QR code image
- Ensure report template is not customized
- Try regenerating the invoice PDF

### POS Invoices Not Submitting

**Problem**: POS orders not being submitted to JoFotara

**Solutions**:
- Verify POS orders are generating invoices (check Accounting → Invoices)
- Ensure integration is enabled in settings
- Check invoice validation status
- Review error messages in invoice chatter
- Verify POS invoice has all required fields (customer, tax ID for B2B)

### Batch Submission Timeout

**Problem**: Batch submission takes too long

**Solutions**:
- Reduce batch size (max 100 invoices)
- Check network connectivity
- Verify ISTD API response times
- Submit in smaller batches during off-peak hours

## Technical Details

### Module Structure

```
fatora_integration/
├── __init__.py
├── __manifest__.py
├── README.md
├── models/
│   ├── __init__.py
│   ├── res_config_settings.py
│   ├── account_move.py
│   └── jofotara_audit_log.py
├── wizards/
│   ├── __init__.py
│   └── jofotara_batch_submit.py
├── lib/
│   ├── __init__.py
│   ├── jofotara_api_client.py
│   ├── jofotara_validator.py
│   └── jofotara_qr_handler.py
├── views/
│   ├── res_config_settings_views.xml
│   ├── account_move_views.xml
│   ├── jofotara_audit_log_views.xml
│   └── jofotara_menu.xml
├── security/
│   ├── jofotara_security.xml
│   └── ir.model.access.csv
├── report/
│   └── account_invoice_report_template.xml
└── static/
    └── description/
        ├── index.html
        └── icon.svg
```

### API Communication

The module communicates with JoFotara API using:
- **Protocol**: HTTPS
- **Authentication**: OAuth 2.0 (with automatic token refresh) or Bearer Token
- **Format**: JSON
- **Timeout**: 45 seconds total (10s connection, 30s read)
- **Retry Logic**: 3 attempts with exponential backoff for network errors

### Data Format

Invoice data is submitted in JSON format following ISTD specifications:
- Header: Supplier and customer information
- Lines: Item details with quantities, prices, taxes
- Summary: Totals and tax amounts

## Support

For technical support:
- **Module Issues**: Contact your Odoo implementation partner
- **API Issues**: Contact ISTD JoFotara support
- **Documentation**: See `doc/` directory for detailed guides

## License

LGPL-3

## Credits

**Author**: Odoo S.A.

**Contributors**:
- Development Team

**Maintainer**: Odoo S.A.

---

© 2025 Odoo S.A. | JoFotara is a trademark of the Income and Sales Tax Department of Jordan
