# Design Document: JoFotara E-Invoicing Integration for Odoo

## Overview

This design specifies the architecture and implementation approach for integrating Odoo 19 ERP with Jordan's JoFotara e-invoicing system. The integration is implemented as a custom Odoo module (`l10n_jo_edi_jofotara`) that extends the standard invoice workflow to automatically submit invoices to the ISTD platform and receive validation QR codes.

The module follows Odoo's EDI (Electronic Data Interchange) framework pattern, leveraging existing invoice lifecycle hooks to intercept validation events and trigger API submissions. The design emphasizes reliability through retry mechanisms, comprehensive logging for audit compliance, and a user-friendly configuration interface.

**Odoo Version:** 19.0

**Module Dependencies:**
- account (Accounting)
- sale (Sales)
- base (Contacts)
- point_of_sale (POS) - optional, for POS invoice integration
- mail (for message thread integration)

**Key Design Principles:**
- Non-invasive integration: Minimal changes to core Odoo invoice workflow
- Fail-safe operation: Network failures don't block invoice creation
- Audit compliance: Complete logging of all API interactions
- User control: Easy enable/disable and environment switching
- Security: Encrypted credential storage and secure API communication
- POS Support: Automatic submission of POS-generated invoices
- Visibility: Settings accessible in Odoo Settings → Accounting section

**Odoo Models Extended/Used:**
- `account.move` - Invoice header (main integration point)
- `account.move.line` - Invoice line items
- `res.partner` - Customer/supplier information
- `account.tax` - Jordan VAT mapping (16%, 0%, exempt)
- `res.company` - Seller tax details and company info
- `ir.attachment` - Store XML/JSON payloads and API responses
- `mail.thread` - Log JoFotara status in invoice chatter
- `res.config.settings` - Configuration panel in Settings

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Odoo ERP"
        UI[Invoice UI]
        InvoiceModel[Invoice Model]
        SettingsUI[Settings Panel]
        ConfigModel[Configuration Model]
        
        subgraph "JoFotara Module"
            EDIProvider[EDI Provider]
            APIClient[API Client]
            QRHandler[QR Code Handler]
            Logger[Audit Logger]
            Validator[Data Validator]
        end
    end
    
    subgraph "External"
        ISTD[JoFotara API]
    end
    
    UI --> InvoiceModel
    InvoiceModel --> EDIProvider
    EDIProvider --> Validator
    Validator --> APIClient
    APIClient --> ISTD
    ISTD --> APIClient
    APIClient --> QRHandler
    QRHandler --> InvoiceModel
    APIClient --> Logger
    SettingsUI --> ConfigModel
    ConfigModel --> APIClient
    
    style EDIProvider fill:#e1f5ff
    style APIClient fill:#e1f5ff
    style QRHandler fill:#e1f5ff
    style Logger fill:#e1f5ff
    style Validator fill:#e1f5ff
```

### Component Interaction Flow

**Invoice Submission Flow:**
1. User validates invoice in Odoo UI
2. Invoice model triggers `action_post()` method
3. EDI Provider intercepts post action (if integration enabled)
4. Data Validator checks invoice completeness
5. API Client formats invoice as JSON/XML
6. API Client submits to JoFotara with Bearer token authentication
7. JoFotara validates and returns QR code
8. QR Handler stores QR code in invoice record
9. Audit Logger records complete transaction
10. Invoice status updated to "Validated by ISTD"

**Error Handling Flow:**
1. API Client detects failure (network, auth, or validation error)
2. For network errors: Retry with exponential backoff (3 attempts)
3. For auth/validation errors: No retry, log error
4. Update invoice status to "Submission Failed"
5. Display user-friendly error message
6. Allow manual retry via button

## Components and Interfaces

### 1. Configuration Model (`res.config.settings`)

**Purpose:** Store and manage JoFotara integration settings

**Fields:**
- `jofotara_enabled` (Boolean): Master enable/disable toggle
- `jofotara_api_token` (Char, encrypted): Bearer token for authentication
- `jofotara_api_endpoint` (Char): API base URL
- `jofotara_environment` (Selection): 'test' or 'production'
- `jofotara_company_tax_id` (Char, required): Company's ISTD tax ID
- `jofotara_connection_status` (Char, readonly): Connection status indicator

**Methods:**
- `test_jofotara_connection()`: Validates credentials with ISTD API
- `get_api_endpoint()`: Returns appropriate endpoint based on environment
- `_encrypt_token(token)`: Encrypts Bearer token before storage
- `_decrypt_token()`: Decrypts Bearer token for API use

**Interface:**
```python
class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    jofotara_enabled = fields.Boolean(
        string='Enable JoFotara Integration',
        config_parameter='l10n_jo_edi_jofotara.enabled'
    )
    
    jofotara_api_token = fields.Char(
        string='API Bearer Token',
        config_parameter='l10n_jo_edi_jofotara.api_token'
    )
    
    jofotara_api_endpoint = fields.Char(
        string='API Endpoint',
        config_parameter='l10n_jo_edi_jofotara.api_endpoint',
        default='https://api.jofotara.gov.jo/v1'
    )
    
    jofotara_environment = fields.Selection(
        [('test', 'Test'), ('production', 'Production')],
        string='Environment',
        config_parameter='l10n_jo_edi_jofotara.environment',
        default='test'
    )
    
    jofotara_company_tax_id = fields.Char(
        string='Company Tax ID',
        config_parameter='l10n_jo_edi_jofotara.company_tax_id',
        required=True
    )
    
    def test_jofotara_connection(self):
        """Test connection to JoFotara API"""
        # Returns: {'success': bool, 'message': str}
```

### 2. Invoice Model Extension (`account.move`)

**Purpose:** Extend invoice model with JoFotara-specific fields and methods

**New Fields:**
- `jofotara_status` (Selection): Submission status
  - Values: 'not_submitted', 'submitting', 'submitted', 'validated', 'failed', 'disabled'
- `jofotara_qr_code` (Binary): QR code image from ISTD
- `jofotara_qr_text` (Text): QR code text representation
- `jofotara_submission_date` (Datetime): When submitted to ISTD
- `jofotara_validation_date` (Datetime): When validated by ISTD
- `jofotara_error_message` (Text): Error details if submission failed
- `jofotara_istd_reference` (Char): ISTD's reference number for the invoice

**Methods:**
- `action_post()`: Override to trigger JoFotara submission
- `submit_to_jofotara()`: Submit invoice to ISTD API
- `retry_jofotara_submission()`: Manual retry for failed submissions
- `_prepare_jofotara_payload()`: Format invoice data for API (generates UBL 2.1 XML, Base64 encodes, wraps in JSON)
- `_generate_ubl_xml()`: Generate complete UBL 2.1 XML invoice with all ISTD-required elements
- `_process_jofotara_response(response)`: Handle API response

**UBL 2.1 XML Generation Requirements (ISTD Official Specification):**

The `_generate_ubl_xml()` method MUST include ALL of the following ISTD-required elements:

1. **ProfileID**: `<cbc:ProfileID>reporting:1.0</cbc:ProfileID>` - Required by ISTD
2. **UUID**: `<cbc:UUID>` - Unique non-repeating identifier (use Python's uuid.uuid4())
3. **Note**: `<cbc:Note>` - Invoice notes/description (optional but recommended)
4. **TaxCurrencyCode**: `<cbc:TaxCurrencyCode>JOD</cbc:TaxCurrencyCode>` - Required
5. **AdditionalDocumentReference**: With ICV (Invoice Counter Value) - Required
   ```xml
   <cac:AdditionalDocumentReference>
     <cbc:ID>ICV</cbc:ID>
     <cbc:UUID>{invoice_counter}</cbc:UUID>
   </cac:AdditionalDocumentReference>
   ```
6. **InvoiceTypeCode with name attribute**: Payment method code - Required
   ```xml
   <cbc:InvoiceTypeCode name="011">388</cbc:InvoiceTypeCode>
   ```
   Payment codes: "011" (cash income), "021" (credit income), "012" (cash sales), "022" (credit sales), "013" (cash special tax), "023" (credit special tax)

7. **SellerSupplierParty**: Income source sequence (تسلسل مصدر الدخل) - Required
   ```xml
   <cac:SellerSupplierParty>
     <cac:Party>
       <cac:PartyIdentification>
         <cbc:ID>{income_source_sequence}</cbc:ID>
       </cac:PartyIdentification>
     </cac:Party>
   </cac:SellerSupplierParty>
   ```

8. **Customer PartyIdentification with schemeID**: Required for customer identification
   ```xml
   <cac:PartyIdentification>
     <cbc:ID schemeID="NIN">{customer_id}</cbc:ID>
   </cac:PartyIdentification>
   ```
   schemeID values: "NIN" (National ID), "PN" (Passport Number), "TN" (Tax Number)

9. **Customer PostalZone**: Postal code - Required
   ```xml
   <cbc:PostalZone>{postal_code}</cbc:PostalZone>
   ```

10. **Customer CountrySubentityCode**: City code - Required for sales tax
    ```xml
    <cbc:CountrySubentityCode>{city_code}</cbc:CountrySubentityCode>
    ```
    City codes: JO-AM (Amman), JO-AZ (Zarqa), JO-AQ (Aqaba), JO-IR (Irbid), etc.

11. **Customer Telephone**: Phone number - Required
    ```xml
    <cbc:Telephone>{phone_number}</cbc:Telephone>
    ```

12. **AllowanceCharge**: Discount section - Must be included even if zero
    ```xml
    <cac:AllowanceCharge>
      <cbc:ChargeIndicator>false</cbc:ChargeIndicator>
      <cbc:Amount currencyID="JOD">0.00</cbc:Amount>
    </cac:AllowanceCharge>
    ```

13. **xmlns:ext namespace**: Required in root element
    ```xml
    <Invoice xmlns:ext="urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2" ...>
    ```

14. **Supplier PartyLegalEntity**: Use PartyLegalEntity with RegistrationName instead of PartyName
    ```xml
    <cac:PartyLegalEntity>
      <cbc:RegistrationName>{company_name}</cbc:RegistrationName>
    </cac:PartyLegalEntity>
    ```

15. **Line Item AllowanceCharge**: Discount for each invoice line
    ```xml
    <cac:AllowanceCharge>
      <cbc:ChargeIndicator>false</cbc:ChargeIndicator>
      <cbc:Amount currencyID="JOD">{discount_amount}</cbc:Amount>
    </cac:AllowanceCharge>
    ```

**Invoice Format for API Submission:**
```json
{
  "invoice": "Base64EncodedUBL2.1XML"
}
```

**Methods:**

**Interface:**
```python
class AccountMove(models.Model):
    _inherit = 'account.move'
    
    jofotara_status = fields.Selection([
        ('not_submitted', 'Not Submitted'),
        ('submitting', 'Submitting'),
        ('submitted', 'Submitted'),
        ('validated', 'Validated by ISTD'),
        ('failed', 'Submission Failed'),
        ('disabled', 'Integration Disabled')
    ], string='JoFotara Status', default='not_submitted', readonly=True)
    
    jofotara_qr_code = fields.Binary(
        string='ISTD QR Code',
        attachment=True
    )
    
    jofotara_qr_text = fields.Text(
        string='QR Code Text'
    )
    
    jofotara_submission_date = fields.Datetime(
        string='Submitted to ISTD',
        readonly=True
    )
    
    jofotara_validation_date = fields.Datetime(
        string='Validated by ISTD',
        readonly=True
    )
    
    jofotara_error_message = fields.Text(
        string='Error Message',
        readonly=True
    )
    
    jofotara_istd_reference = fields.Char(
        string='ISTD Reference',
        readonly=True
    )
    
    def action_post(self):
        """Override to trigger JoFotara submission after validation"""
        result = super().action_post()
        if self._should_submit_to_jofotara():
            self.submit_to_jofotara()
        return result
    
    def submit_to_jofotara(self):
        """Submit invoice to JoFotara API"""
        # Returns: {'success': bool, 'qr_code': str, 'reference': str}
    
    def retry_jofotara_submission(self):
        """Retry failed submission"""
        # Callable from UI button
```

### 3. API Client (`jofotara.api.client`)

**Purpose:** Handle all HTTP communication with JoFotara API

**Responsibilities:**
- Construct API requests with proper authentication
- Handle HTTP errors and timeouts
- Implement retry logic with exponential backoff
- Parse API responses
- Manage connection pooling

**Methods:**
- `authenticate()`: Test authentication with ISTD
- `submit_invoice(invoice_data)`: Submit invoice for validation
- `_build_headers()`: Construct HTTP headers with Bearer token
- `_handle_response(response)`: Parse and validate API response
- `_retry_request(request_func, max_retries=3)`: Retry logic wrapper

**Interface:**
```python
class JoFotaraAPIClient:
    def __init__(self, api_endpoint, bearer_token, company_tax_id):
        self.api_endpoint = api_endpoint
        self.bearer_token = bearer_token
        self.company_tax_id = company_tax_id
        self.session = requests.Session()
    
    def authenticate(self):
        """Test authentication with JoFotara API
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
    
    def submit_invoice(self, invoice_data):
        """Submit invoice to JoFotara for validation
        
        Args:
            invoice_data (dict): Formatted invoice data
            
        Returns:
            dict: {
                'success': bool,
                'qr_code': str (base64 encoded image),
                'qr_text': str,
                'reference': str,
                'validation_date': str (ISO format),
                'error': str (if failed)
            }
        """
    
    def _build_headers(self):
        """Build HTTP headers with authentication
        
        Returns:
            dict: HTTP headers including Bearer token
        """
        return {
            'Authorization': f'Bearer {self.bearer_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def _retry_request(self, request_func, max_retries=3):
        """Retry request with exponential backoff
        
        Args:
            request_func (callable): Function that makes the HTTP request
            max_retries (int): Maximum number of retry attempts
            
        Returns:
            Response object or raises exception
        """
```

### 4. Data Validator (`jofotara.validator`)

**Purpose:** Validate invoice data before submission to ISTD

**Validation Rules:**
- Company Tax ID is configured
- Invoice has required fields: number, date, partner, lines
- All invoice lines have descriptions and amounts
- Tax rates are valid for Jordan
- Invoice totals are correctly calculated
- Partner has required information (name, address for B2B)

**Methods:**
- `validate_invoice(invoice)`: Main validation entry point
- `_check_required_fields(invoice)`: Verify required fields present
- `_validate_tax_rates(invoice)`: Check tax rates are ISTD-compliant
- `_validate_totals(invoice)`: Verify amount calculations
- `_validate_partner_info(invoice)`: Check partner data completeness

**Interface:**
```python
class JoFotaraValidator:
    def validate_invoice(self, invoice):
        """Validate invoice data for JoFotara submission
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            dict: {
                'valid': bool,
                'errors': list of str (validation error messages)
            }
        """
    
    def _check_required_fields(self, invoice):
        """Check all required fields are present"""
        required_fields = [
            'name',  # Invoice number
            'invoice_date',
            'partner_id',
            'invoice_line_ids',
            'amount_total',
            'amount_tax'
        ]
        # Returns: list of missing field names
    
    def _validate_tax_rates(self, invoice):
        """Validate tax rates are ISTD-compliant"""
        # Jordan VAT rates: 0%, 4%, 10%, 16%
        # Returns: list of invalid tax rate errors
    
    def _validate_totals(self, invoice):
        """Verify invoice totals are correctly calculated"""
        # Returns: list of calculation errors
```

### 5. QR Code Handler (`jofotara.qr.handler`)

**Purpose:** Process and store QR codes received from ISTD

**Responsibilities:**
- Decode base64 QR code images
- Validate QR code format
- Generate QR code images if needed
- Store QR codes in invoice records
- Prepare QR codes for printing

**Methods:**
- `process_qr_code(qr_data)`: Process QR code from API response
- `validate_qr_format(qr_text)`: Validate QR code text format
- `decode_base64_image(base64_str)`: Decode QR code image
- `generate_qr_image(qr_text)`: Generate QR code image from text

**Interface:**
```python
class JoFotaraQRHandler:
    def process_qr_code(self, qr_data):
        """Process QR code from ISTD response
        
        Args:
            qr_data (dict): {
                'image': str (base64),
                'text': str
            }
            
        Returns:
            dict: {
                'qr_code_binary': bytes,
                'qr_text': str,
                'valid': bool
            }
        """
    
    def validate_qr_format(self, qr_text):
        """Validate QR code text format
        
        Args:
            qr_text (str): QR code text content
            
        Returns:
            bool: True if format is valid
        """
    
    def decode_base64_image(self, base64_str):
        """Decode base64 QR code image
        
        Args:
            base64_str (str): Base64 encoded image
            
        Returns:
            bytes: Decoded image data
        """
```

### 6. Audit Logger (`jofotara.audit.logger`)

**Purpose:** Log all API interactions for compliance and troubleshooting

**Log Storage:** Custom model `jofotara.audit.log`

**Log Fields:**
- `invoice_id` (Many2one): Related invoice
- `timestamp` (Datetime): When the API call occurred
- `operation` (Selection): 'test_connection', 'submit_invoice', 'retry_submission'
- `request_payload` (Text): JSON request sent to API (with masked token)
- `response_status` (Integer): HTTP status code
- `response_body` (Text): API response
- `success` (Boolean): Whether operation succeeded
- `error_message` (Text): Error details if failed
- `retry_count` (Integer): Number of retries attempted

**Methods:**
- `log_api_call(invoice, operation, request, response, success, error)`: Create log entry
- `get_invoice_logs(invoice_id)`: Retrieve all logs for an invoice
- `mask_sensitive_data(data)`: Remove Bearer token from logs

**Interface:**
```python
class JoFotaraAuditLog(models.Model):
    _name = 'jofotara.audit.log'
    _description = 'JoFotara API Audit Log'
    _order = 'timestamp desc'
    
    invoice_id = fields.Many2one(
        'account.move',
        string='Invoice',
        required=True,
        ondelete='cascade'
    )
    
    timestamp = fields.Datetime(
        string='Timestamp',
        default=fields.Datetime.now,
        required=True
    )
    
    operation = fields.Selection([
        ('test_connection', 'Test Connection'),
        ('submit_invoice', 'Submit Invoice'),
        ('retry_submission', 'Retry Submission')
    ], string='Operation', required=True)
    
    request_payload = fields.Text(
        string='Request Payload'
    )
    
    response_status = fields.Integer(
        string='HTTP Status'
    )
    
    response_body = fields.Text(
        string='Response Body'
    )
    
    success = fields.Boolean(
        string='Success',
        default=False
    )
    
    error_message = fields.Text(
        string='Error Message'
    )
    
    retry_count = fields.Integer(
        string='Retry Count',
        default=0
    )
    
    @api.model
    def log_api_call(self, invoice, operation, request, response, success, error=None):
        """Create audit log entry"""
        # Mask Bearer token in request
        # Store complete transaction details
```

## Data Models

### Invoice Payload Format (JSON)

The invoice data submitted to JoFotara follows this structure:

```json
{
  "header": {
    "invoice_number": "INV/2025/0001",
    "invoice_date": "2025-01-15",
    "invoice_type": "B2B",
    "currency": "JOD",
    "supplier": {
      "tax_id": "1234567890",
      "name": "Company Name",
      "address": "Street Address",
      "city": "Amman",
      "country": "JO"
    },
    "customer": {
      "tax_id": "0987654321",
      "name": "Customer Name",
      "address": "Customer Address",
      "city": "Amman",
      "country": "JO"
    }
  },
  "lines": [
    {
      "line_number": 1,
      "description": "Product/Service Description",
      "quantity": 10.0,
      "unit_price": 100.0,
      "discount": 0.0,
      "tax_rate": 16.0,
      "tax_amount": 160.0,
      "line_total": 1160.0
    }
  ],
  "summary": {
    "subtotal": 1000.0,
    "total_tax": 160.0,
    "total_discount": 0.0,
    "total_amount": 1160.0
  }
}
```

### API Response Format

**Success Response:**
```json
{
  "status": "success",
  "data": {
    "reference": "ISTD-2025-123456",
    "validation_date": "2025-01-15T10:30:00Z",
    "qr_code": {
      "image": "base64_encoded_image_data",
      "text": "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
    }
  }
}
```

**Error Response:**
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid tax rate for line 1",
    "details": {
      "field": "lines[0].tax_rate",
      "value": "15.0",
      "expected": "One of: 0, 4, 10, 16"
    }
  }
}
```

### Database Schema Changes

**New Table: `jofotara_audit_log`**
```sql
CREATE TABLE jofotara_audit_log (
    id SERIAL PRIMARY KEY,
    invoice_id INTEGER REFERENCES account_move(id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL,
    operation VARCHAR(50) NOT NULL,
    request_payload TEXT,
    response_status INTEGER,
    response_body TEXT,
    success BOOLEAN DEFAULT FALSE,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    create_date TIMESTAMP,
    write_date TIMESTAMP,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id)
);

CREATE INDEX idx_jofotara_audit_invoice ON jofotara_audit_log(invoice_id);
CREATE INDEX idx_jofotara_audit_timestamp ON jofotara_audit_log(timestamp);
```

**Modified Table: `account_move`** (new columns)
```sql
ALTER TABLE account_move ADD COLUMN jofotara_status VARCHAR(20) DEFAULT 'not_submitted';
ALTER TABLE account_move ADD COLUMN jofotara_qr_code BYTEA;
ALTER TABLE account_move ADD COLUMN jofotara_qr_text TEXT;
ALTER TABLE account_move ADD COLUMN jofotara_submission_date TIMESTAMP;
ALTER TABLE account_move ADD COLUMN jofotara_validation_date TIMESTAMP;
ALTER TABLE account_move ADD COLUMN jofotara_error_message TEXT;
ALTER TABLE account_move ADD COLUMN jofotara_istd_reference VARCHAR(100);

CREATE INDEX idx_account_move_jofotara_status ON account_move(jofotara_status);
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Settings Validation on Save

*For any* settings save operation, if required fields (Bearer_Token or Tax_ID) are empty, the system should reject the save and display validation errors.

**Validates: Requirements 1.7**

### Property 2: Token Encryption

*For any* Bearer_Token saved in settings, the stored value in the database should be encrypted and not equal to the plaintext token.

**Validates: Requirements 1.8**

### Property 3: Authentication Request on Connection Test

*For any* connection test with valid configuration, the system should send an HTTP request to the configured API endpoint with Bearer token authentication.

**Validates: Requirements 2.2**

### Property 4: Authentication Error Handling

*For any* authentication failure response, the system should display an error message containing the failure details from the API.

**Validates: Requirements 2.4**

### Property 5: Token Format Validation

*For any* connection test attempt, if the Bearer_Token format is invalid, the system should reject the test before sending any HTTP request.

**Validates: Requirements 2.6**

### Property 6: Automatic Invoice Submission

*For any* invoice validation when integration is enabled, the system should automatically submit the invoice to JoFotara and update the status to "Submitted to JoFotara".

**Validates: Requirements 3.1, 3.7**

### Property 7: Invoice Format Compliance

*For any* invoice submitted to JoFotara, the formatted payload should be valid JSON or XML containing all required fields: Tax_ID, invoice number, date, line items, amounts, and tax details.

**Validates: Requirements 3.2, 3.3**

### Property 8: Bearer Token Authentication

*For any* invoice submission request, the HTTP Authorization header should contain "Bearer {token}" where token is the configured Bearer_Token.

**Validates: Requirements 3.4**

### Property 9: Transaction Type Support

*For any* invoice of type B2B, B2C, or B2G, the formatted submission payload should include the correct transaction type indicator.

**Validates: Requirements 3.5**

### Property 10: Integration Disable Behavior

*For any* invoice validation when integration is disabled, no submission to JoFotara should occur and the status should remain "Disabled".

**Validates: Requirements 3.6**

### Property 11: QR Code Reception and Storage

*For any* successful ISTD validation response, the system should receive the QR code, store it in both image and text format, update status to "Validated by ISTD", and store the validation timestamp.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.6**

### Property 12: QR Code Format Validation

*For any* QR code received from ISTD, the system should validate the format before storage, and reject invalid formats with an error.

**Validates: Requirements 4.5**

### Property 13: QR Code Printing

*For any* invoice with a QR code, the printed output should include the QR code image.

**Validates: Requirements 5.1**

### Property 14: Missing QR Code Warning

*For any* invoice without a QR code, the printed output should display the warning message "Not yet validated by ISTD".

**Validates: Requirements 5.4**

### Property 15: Network Error Retry Logic

*For any* invoice submission that fails with a network error, the system should retry up to 3 times with exponential backoff before marking the submission as failed.

**Validates: Requirements 6.1**

### Property 16: Authentication Error No Retry

*For any* invoice submission that fails with an authentication error (HTTP 401/403), the system should not retry and should display the error to the administrator.

**Validates: Requirements 6.2**

### Property 17: Validation Error No Retry

*For any* invoice submission that fails with a validation error (HTTP 400), the system should not retry and should display the ISTD error message to the user.

**Validates: Requirements 6.3**

### Property 18: Failed Status After Retry Exhaustion

*For any* invoice submission where all retry attempts are exhausted, the system should update the invoice status to "Submission Failed".

**Validates: Requirements 6.4**

### Property 19: Complete Audit Logging

*For any* API request to JoFotara, the system should create a log entry containing timestamp, invoice number, request payload, response status, response body, and error messages (if any).

**Validates: Requirements 7.1, 7.2**

### Property 20: Token Masking in Logs

*For any* log entry containing request data, the Bearer_Token should be masked and not appear in plaintext.

**Validates: Requirements 7.5**

### Property 21: Connection Test Logging

*For any* connection test attempt, the system should create a log entry with the operation type "test_connection" and the result.

**Validates: Requirements 7.6**

### Property 22: Pre-Submission Validation

*For any* invoice validation attempt, the system should check that Company Tax_ID is configured and all required fields for ISTD submission are present, preventing validation if any are missing.

**Validates: Requirements 8.1, 8.2, 8.3**

### Property 23: Invoice Total Validation

*For any* invoice before submission, the system should validate that invoice amounts match calculated totals, rejecting invoices with mismatched totals.

**Validates: Requirements 8.4**

### Property 24: Tax Rate Validation

*For any* invoice before submission, the system should validate that all tax rates are recognized by ISTD (0%, 4%, 10%, 16%), rejecting invoices with invalid rates.

**Validates: Requirements 8.5**

### Property 25: Validation Error Messages

*For any* validation failure, the system should display error messages that specifically identify which fields need correction.

**Validates: Requirements 8.6**

### Property 26: Environment-Based Endpoint Selection

*For any* API request, the system should use the test endpoint when environment is "Test" and the production endpoint when environment is "Production".

**Validates: Requirements 9.1, 9.2**

### Property 27: Multi-Environment Token Support

*For any* environment configuration, the system should allow storing and using different Bearer_Token values for Test and Production environments.

**Validates: Requirements 9.4**

### Property 28: Test Invoice Protection

*For any* invoice marked as test data, the system should prevent submission when environment is set to "Production".

**Validates: Requirements 9.6**

### Property 29: Status Value Constraints

*For any* invoice JoFotara status update, the value should be one of: "Not Submitted", "Submitting", "Submitted", "Validated", "Failed", or "Disabled".

**Validates: Requirements 10.2**

### Property 30: Failed Status Error Display

*For any* invoice with JoFotara status "Failed", the system should display the error message received from ISTD.

**Validates: Requirements 10.3**

### Property 31: Retry Button Availability

*For any* invoice with status "Failed", the system should display a "Retry Submission" button on the invoice form.

**Validates: Requirements 10.6**

### Property 32: Validated Invoice Archival

*For any* invoice validated by ISTD, the system should mark it as archived and store the complete API request and response data.

**Validates: Requirements 11.1, 11.3, 11.5**

### Property 33: Validated Invoice Write Protection

*For any* invoice that has been validated by ISTD, attempts to modify the invoice should be prevented.

**Validates: Requirements 11.2**

### Property 34: Validated Invoice Report

*For any* date range query, the system should return all ISTD-validated invoices within that range.

**Validates: Requirements 11.4**

### Property 35: Batch Sequential Submission

*For any* batch of selected invoices, the system should submit them sequentially to JoFotara in the order they were selected.

**Validates: Requirements 12.2**

### Property 36: Batch Submission Summary

*For any* completed batch submission, the system should display a summary containing counts of successful and failed submissions.

**Validates: Requirements 12.4**

### Property 37: Batch Error Resilience

*For any* batch submission where one invoice fails, the system should continue processing the remaining invoices in the batch.

**Validates: Requirements 12.5**

### Property 38: Batch Size Limit

*For any* batch submission attempt with more than 100 invoices, the system should reject the operation and display an error message about the size limit.

**Validates: Requirements 12.6**

## Error Handling

### Error Categories

**1. Network Errors**
- Connection timeout
- DNS resolution failure
- Network unreachable
- SSL/TLS handshake failure

**Handling Strategy:**
- Retry up to 3 times with exponential backoff (1s, 2s, 4s)
- Log each retry attempt
- After exhaustion, mark as "Submission Failed"
- Allow manual retry

**2. Authentication Errors**
- HTTP 401 Unauthorized
- HTTP 403 Forbidden
- Invalid Bearer token format

**Handling Strategy:**
- No automatic retry
- Display error to administrator
- Suggest checking API token configuration
- Log error details

**3. Validation Errors**
- HTTP 400 Bad Request
- Missing required fields
- Invalid data format
- Invalid tax rates

**Handling Strategy:**
- No automatic retry
- Display ISTD error message to user
- Highlight problematic fields
- Prevent invoice validation until corrected

**4. Server Errors**
- HTTP 500 Internal Server Error
- HTTP 502 Bad Gateway
- HTTP 503 Service Unavailable

**Handling Strategy:**
- Retry up to 3 times (ISTD may be temporarily down)
- Log error details
- Display message: "ISTD service temporarily unavailable"
- Allow manual retry later

**5. Configuration Errors**
- Missing API token
- Missing Tax ID
- Invalid endpoint URL

**Handling Strategy:**
- Prevent submission attempt
- Display configuration error message
- Direct user to settings panel
- Log configuration issue

### Error Message Format

All error messages follow this structure:

```python
{
    'error_type': 'network' | 'authentication' | 'validation' | 'server' | 'configuration',
    'error_code': 'SPECIFIC_ERROR_CODE',
    'message': 'User-friendly error description',
    'details': {
        'field': 'problematic_field_name',  # For validation errors
        'expected': 'expected_value',
        'received': 'actual_value'
    },
    'suggested_action': 'What the user should do to fix this',
    'retry_allowed': True | False
}
```

### Timeout Configuration

- **Connection timeout:** 10 seconds
- **Read timeout:** 30 seconds
- **Total request timeout:** 45 seconds

These values are configurable via system parameters.

## Testing Strategy

### Dual Testing Approach

This integration requires both unit tests and property-based tests to ensure comprehensive coverage:

**Unit Tests** focus on:
- Specific configuration examples (settings panel fields, buttons)
- UI element presence and behavior
- Integration points between Odoo and the module
- Edge cases (empty QR codes, malformed responses)
- Specific error scenarios

**Property-Based Tests** focus on:
- Universal properties across all inputs (all invoices, all tokens, all API responses)
- Data validation logic with randomized inputs
- Retry mechanisms with various failure scenarios
- Format compliance with generated invoice data
- Security properties (encryption, masking) with random tokens

### Property-Based Testing Configuration

**Library:** We will use `hypothesis` for Python-based property testing in Odoo.

**Configuration:**
- Minimum 100 iterations per property test
- Each test tagged with feature name and property number
- Tag format: `# Feature: jofotara-odoo-integration, Property N: [property description]`

**Example Property Test Structure:**

```python
from hypothesis import given, strategies as st
import hypothesis

# Feature: jofotara-odoo-integration, Property 2: Token Encryption
@given(token=st.text(min_size=10, max_size=100))
def test_token_encryption_property(token):
    """For any Bearer_Token, the stored value should be encrypted"""
    settings = env['res.config.settings'].create({
        'jofotara_api_token': token
    })
    settings.execute()
    
    stored_token = env['ir.config_parameter'].get_param(
        'l10n_jo_edi_jofotara.api_token'
    )
    
    assert stored_token != token, "Token should be encrypted"
    assert len(stored_token) > 0, "Encrypted token should not be empty"
```

### Test Coverage Requirements

**Unit Test Coverage:**
- Settings panel UI elements: 100%
- Invoice model extensions: 100%
- API client methods: 100%
- Error handling paths: 100%
- QR code handler: 100%

**Property Test Coverage:**
- All 38 correctness properties must have corresponding property tests
- Each property test must run minimum 100 iterations
- Properties must cover all transaction types (B2B, B2C, B2G)
- Properties must cover all error categories

### Integration Testing

**Mock ISTD API:**
- Create mock server that simulates JoFotara API responses
- Support success, validation error, auth error, and network error scenarios
- Validate request format and authentication
- Return realistic QR codes and references

**Test Scenarios:**
1. Complete invoice lifecycle (create → validate → submit → receive QR → print)
2. Batch submission with mixed success/failure
3. Retry mechanism with network failures
4. Environment switching (test → production)
5. Configuration changes during active submissions
6. Concurrent invoice submissions

### Manual Testing Checklist

Before deployment, manually verify:
- [ ] Settings panel displays correctly in Odoo UI
- [ ] Test connection button works with valid/invalid credentials
- [ ] Invoice submission triggers on validation
- [ ] QR code appears on printed invoices
- [ ] Error messages are user-friendly and actionable
- [ ] Audit logs are created and accessible
- [ ] Batch submission progress indicator works
- [ ] Manual retry button functions correctly
- [ ] Environment warning banner appears in test mode
- [ ] Validated invoices cannot be modified

### Performance Testing

**Load Testing:**
- Test batch submission of 100 invoices
- Measure API response times
- Verify no memory leaks during extended operation
- Test concurrent submissions from multiple users

**Performance Targets:**
- Single invoice submission: < 5 seconds
- Batch of 100 invoices: < 10 minutes
- Settings page load: < 1 second
- Invoice list with status filter: < 2 seconds
