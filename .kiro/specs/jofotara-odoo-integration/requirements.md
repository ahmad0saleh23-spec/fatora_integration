# Requirements Document: JoFotara E-Invoicing Integration for Odoo

## Introduction

This document specifies requirements for integrating Odoo 19 ERP with Jordan's mandatory JoFotara e-invoicing system operated by the Income and Sales Tax Department (ISTD). The integration enables businesses to comply with Jordan's e-invoicing mandate (effective April 1, 2025) by automatically submitting invoices to ISTD for validation and receiving QR codes for compliant invoice documentation.

The system supports B2B (Business-to-Business), B2C (Business-to-Consumer), and B2G (Business-to-Government) transactions, ensuring all invoices are issued in structured electronic formats (XML/JSON) and validated through the JoFotara platform.

**Module Dependencies:**
- Accounting (account)
- Sales (sale)
- Contacts (base)
- Point of Sale (point_of_sale) - for POS invoice integration

**POS Integration Approach:**
The module does NOT integrate directly with POS. Instead, it follows the correct flow:
POS Order → Accounting Invoice (account.move) → JoFotara Submission

**Odoo Models Integrated:**
- account.move (Invoice header)
- account.move.line (Invoice lines)
- res.partner (Customer information)
- account.tax (VAT mapping for Jordan taxes)
- res.company (Seller tax details)
- ir.attachment (Store XML/JSON and API responses)
- mail.thread (Log JoFotara status and communications)

## Glossary

- **JoFotara**: Jordan's national e-invoicing platform operated by ISTD
- **ISTD**: Income and Sales Tax Department of Jordan
- **E-Invoice**: Electronic invoice in structured format (XML/JSON) submitted to JoFotara
- **QR_Code**: Quick Response code issued by ISTD after invoice validation
- **Odoo_System**: The Odoo 19 ERP instance (DB="areeb", USER="ahmad0saleh23@gmail.com")
- **API_Endpoint**: JoFotara API service URL for invoice submission
- **Bearer_Token**: Authentication token for API access
- **Tax_ID**: Company's tax identification number registered with ISTD
- **Invoice_Validation**: ISTD's process of verifying invoice compliance
- **Integration_Module**: Odoo custom module for JoFotara connectivity (l10n_jo_edi_jofotara)
- **Settings_Panel**: Configuration interface in Odoo Settings for JoFotara parameters
- **Submission_Log**: Record of all API communications with JoFotara
- **Environment**: Test or Production mode for API endpoints
- **Jordan_VAT**: Standard VAT rate of 16% in Jordan
- **Zero_Rated_Tax**: 0% tax rate for specific goods/services
- **Exempt_Tax**: Tax-exempt transactions
- **POS_Invoice**: Invoice generated from Point of Sale orders (account.move)

## Requirements

### Requirement 1: Configuration Management

**User Story:** As a system administrator, I want to configure JoFotara integration settings in Odoo, so that the system can authenticate and communicate with ISTD's e-invoicing platform.

#### Acceptance Criteria

1. WHEN the administrator accesses Odoo Settings → Accounting, THE Settings_Panel SHALL display a "JoFotara Government Integration" section
2. THE Settings_Panel SHALL provide a secure text field for Bearer_Token storage
3. THE Settings_Panel SHALL provide a text field for API_Endpoint URL with default values for test and production environments
4. THE Settings_Panel SHALL provide a required text field for Company Tax_ID
5. THE Settings_Panel SHALL provide an Environment selector with options "Test" and "Production"
6. THE Settings_Panel SHALL provide an enable/disable toggle for the integration
7. THE Settings_Panel SHALL be visible in Odoo 19 Settings under the Accounting section
8. WHEN the administrator saves settings, THE Odoo_System SHALL validate that required fields (Bearer_Token, Tax_ID) are not empty
9. WHEN the administrator saves settings, THE Odoo_System SHALL encrypt the Bearer_Token before storage

### Requirement 2: Connection Testing

**User Story:** As a system administrator, I want to test the connection to JoFotara, so that I can verify my credentials and configuration are correct before processing live invoices.

#### Acceptance Criteria

1. THE Settings_Panel SHALL display a "Test Connection" button
2. WHEN the administrator clicks "Test Connection", THE Odoo_System SHALL send an authentication request to the configured API_Endpoint
3. WHEN the authentication succeeds, THE Odoo_System SHALL display a success message with connection status
4. IF the authentication fails, THEN THE Odoo_System SHALL display an error message with failure details
5. THE Settings_Panel SHALL display a connection status indicator (connected/disconnected/error)
6. WHEN testing connection, THE Odoo_System SHALL validate the Bearer_Token format before sending the request

### Requirement 3: Automatic Invoice Submission

**User Story:** As an accountant, I want invoices to be automatically submitted to JoFotara when validated in Odoo, so that I maintain compliance without manual intervention.

#### Acceptance Criteria

1. WHEN an invoice is validated in Odoo, THE Odoo_System SHALL automatically submit the invoice to JoFotara
2. THE Odoo_System SHALL format the invoice data as structured XML or JSON according to ISTD specifications
3. THE Odoo_System SHALL include all required fields: Tax_ID, invoice number, date, line items, amounts, and tax details
4. WHEN submitting an invoice, THE Odoo_System SHALL use Bearer_Token authentication in the HTTP Authorization header
5. THE Odoo_System SHALL support B2B, B2C, and B2G transaction types in the submission format
6. WHEN the integration is disabled, THE Odoo_System SHALL not submit invoices to JoFotara
7. WHEN an invoice is submitted, THE Odoo_System SHALL update the invoice status to "Submitted to JoFotara"

### Requirement 4: QR Code Reception and Storage

**User Story:** As an accountant, I want to receive and store QR codes from ISTD, so that invoices are compliant and can be verified by customers and authorities.

#### Acceptance Criteria

1. WHEN ISTD validates an invoice, THE Odoo_System SHALL receive the QR_Code in the API response
2. THE Odoo_System SHALL store the QR_Code in the invoice record
3. THE Odoo_System SHALL update the invoice status to "Validated by ISTD" after receiving the QR_Code
4. THE Odoo_System SHALL store the ISTD validation timestamp with the invoice
5. WHEN a QR_Code is received, THE Odoo_System SHALL decode and validate the QR_Code format
6. THE Odoo_System SHALL store the QR_Code as both image data and text representation

### Requirement 5: Invoice Printing with QR Code

**User Story:** As an accountant, I want printed invoices to include the ISTD QR code, so that customers can verify invoice authenticity and the business remains compliant.

#### Acceptance Criteria

1. WHEN an invoice with a QR_Code is printed, THE Odoo_System SHALL include the QR_Code image on the printed document
2. THE QR_Code SHALL be positioned prominently on the invoice (typically in the footer or header)
3. THE Odoo_System SHALL include text below the QR_Code stating "ISTD Validated Invoice"
4. WHEN an invoice without a QR_Code is printed, THE Odoo_System SHALL display a warning message "Not yet validated by ISTD"
5. THE Odoo_System SHALL ensure the QR_Code is scannable at a minimum size of 2cm x 2cm on printed output

### Requirement 6: Error Handling and Retry Mechanism

**User Story:** As a system administrator, I want the system to handle API failures gracefully and retry failed submissions, so that temporary network issues don't prevent compliance.

#### Acceptance Criteria

1. WHEN an invoice submission fails due to network error, THE Odoo_System SHALL retry the submission up to 3 times with exponential backoff
2. WHEN an invoice submission fails due to authentication error, THE Odoo_System SHALL not retry and SHALL display an error message to the administrator
3. WHEN an invoice submission fails due to validation error, THE Odoo_System SHALL not retry and SHALL display the ISTD error message to the user
4. THE Odoo_System SHALL update the invoice status to "Submission Failed" when all retries are exhausted
5. WHEN a submission fails, THE Odoo_System SHALL allow manual retry from the invoice form
6. THE Odoo_System SHALL display user-friendly error messages that explain the failure reason and suggested actions

### Requirement 7: Audit Logging

**User Story:** As a compliance officer, I want all API communications logged, so that I can audit the integration and troubleshoot issues.

#### Acceptance Criteria

1. THE Odoo_System SHALL create a Submission_Log entry for every API request to JoFotara
2. THE Submission_Log SHALL record: timestamp, invoice number, request payload, response status, response body, and error messages
3. THE Odoo_System SHALL provide a view to access Submission_Log entries filtered by date, status, and invoice
4. THE Submission_Log SHALL retain entries for a minimum of 7 years to meet tax compliance requirements
5. WHEN logging sensitive data, THE Odoo_System SHALL mask the Bearer_Token in log entries
6. THE Odoo_System SHALL log connection test attempts with their results

### Requirement 8: Invoice Data Validation

**User Story:** As an accountant, I want the system to validate invoice data before submission, so that I can correct errors before they are rejected by ISTD.

#### Acceptance Criteria

1. WHEN an invoice is validated in Odoo, THE Odoo_System SHALL check that the Company Tax_ID is configured
2. WHEN an invoice is validated in Odoo, THE Odoo_System SHALL check that all required fields for ISTD submission are present
3. IF required fields are missing, THEN THE Odoo_System SHALL prevent invoice validation and display a list of missing fields
4. THE Odoo_System SHALL validate that invoice amounts match calculated totals before submission
5. THE Odoo_System SHALL validate that tax rates applied are recognized by ISTD
6. WHEN validation fails, THE Odoo_System SHALL display specific error messages indicating which fields need correction

### Requirement 9: Multi-Environment Support

**User Story:** As a system administrator, I want to test the integration in a test environment before using production, so that I can verify functionality without affecting live tax reporting.

#### Acceptance Criteria

1. WHEN Environment is set to "Test", THE Odoo_System SHALL use the ISTD test API_Endpoint
2. WHEN Environment is set to "Production", THE Odoo_System SHALL use the ISTD production API_Endpoint
3. THE Odoo_System SHALL display a prominent warning banner when operating in Test mode
4. THE Odoo_System SHALL allow different Bearer_Token values for Test and Production environments
5. WHEN switching environments, THE Odoo_System SHALL require administrator confirmation
6. THE Odoo_System SHALL prevent accidental submission of test invoices to production

### Requirement 10: Invoice Status Tracking

**User Story:** As an accountant, I want to see the JoFotara submission status on each invoice, so that I can quickly identify which invoices are compliant and which need attention.

#### Acceptance Criteria

1. THE Odoo_System SHALL add a "JoFotara Status" field to the invoice form
2. THE JoFotara Status SHALL display one of: "Not Submitted", "Submitting", "Submitted", "Validated", "Failed", or "Disabled"
3. WHEN the JoFotara Status is "Failed", THE Odoo_System SHALL display the error message from ISTD
4. THE Odoo_System SHALL provide a filter in the invoice list view to show invoices by JoFotara Status
5. THE Odoo_System SHALL display the submission timestamp and validation timestamp on the invoice form
6. WHEN an invoice is in "Failed" status, THE Odoo_System SHALL display a "Retry Submission" button

### Requirement 11: Compliance Archival

**User Story:** As a compliance officer, I want validated invoices archived according to Jordan tax law, so that the business meets legal record-keeping requirements.

#### Acceptance Criteria

1. WHEN an invoice is validated by ISTD, THE Odoo_System SHALL mark the invoice as archived for compliance
2. THE Odoo_System SHALL prevent modification of invoices that have been validated by ISTD
3. THE Odoo_System SHALL retain the original submitted invoice data along with the ISTD response
4. THE Odoo_System SHALL provide a report of all ISTD-validated invoices for a given date range
5. THE Odoo_System SHALL store the complete API request and response for each validated invoice
6. THE Odoo_System SHALL maintain archived invoices for a minimum of 7 years

### Requirement 12: Batch Processing Support

**User Story:** As an accountant, I want to submit multiple invoices to JoFotara in batch, so that I can efficiently process high volumes of invoices.

#### Acceptance Criteria

1. THE Odoo_System SHALL provide a "Submit to JoFotara" action in the invoice list view
2. WHEN multiple invoices are selected, THE Odoo_System SHALL submit them sequentially to JoFotara
3. THE Odoo_System SHALL display a progress indicator during batch submission
4. WHEN batch submission completes, THE Odoo_System SHALL display a summary of successful and failed submissions
5. THE Odoo_System SHALL continue processing remaining invoices if one submission fails
6. THE Odoo_System SHALL limit batch size to 100 invoices per operation to prevent timeout

### Requirement 13: Jordan Tax Configuration

**User Story:** As a system administrator, I want pre-configured Jordan tax rates in the system, so that invoices use the correct tax rates recognized by ISTD.

#### Acceptance Criteria

1. THE Integration_Module SHALL create or configure Jordan VAT at 16% rate
2. THE Integration_Module SHALL create or configure Zero-rated tax at 0% rate
3. THE Integration_Module SHALL create or configure Exempt tax (no tax applied)
4. THE Odoo_System SHALL map these tax rates to ISTD-compliant tax codes in submissions
5. WHEN validating invoices, THE Odoo_System SHALL verify that only Jordan-compliant tax rates (0%, 4%, 10%, 16%) are used
6. THE tax configuration SHALL be accessible in Accounting → Configuration → Taxes

### Requirement 14: Point of Sale Integration

**User Story:** As a POS operator, I want POS orders to generate invoices that are automatically submitted to JoFotara, so that retail transactions are compliant with e-invoicing requirements.

#### Acceptance Criteria

1. WHEN a POS order is completed and invoiced, THE Odoo_System SHALL generate an account.move record
2. THE generated invoice from POS SHALL be automatically submitted to JoFotara (if integration is enabled)
3. THE Odoo_System SHALL NOT attempt direct POS-to-JoFotara integration (must go through account.move)
4. THE POS invoice SHALL include all required fields for ISTD submission (customer info, line items, taxes)
5. THE QR_Code received from ISTD SHALL be stored in the invoice record and available for printing
6. WHEN printing POS receipts/invoices, THE Odoo_System SHALL include the ISTD QR code if available
7. THE Odoo_System SHALL handle POS invoices with the same validation and error handling as regular invoices

### Requirement 15: Message Thread Integration

**User Story:** As an accountant, I want to see JoFotara submission history in the invoice chatter, so that I can track all communications and status changes in one place.

#### Acceptance Criteria

1. THE Odoo_System SHALL log JoFotara submission attempts in the invoice message thread (chatter)
2. WHEN an invoice is submitted to JoFotara, THE Odoo_System SHALL post a message "Invoice submitted to JoFotara for validation"
3. WHEN ISTD validates an invoice, THE Odoo_System SHALL post a message "Invoice validated by ISTD - QR code received"
4. WHEN a submission fails, THE Odoo_System SHALL post a message with the error details
5. WHEN a retry is attempted, THE Odoo_System SHALL post a message "Retrying JoFotara submission (attempt X of 3)"
6. THE message thread SHALL include timestamps for all JoFotara-related activities
7. THE Odoo_System SHALL allow users to view the complete submission history from the invoice form

### Requirement 16: Attachment Storage

**User Story:** As a compliance officer, I want the system to store XML/JSON payloads and API responses as attachments, so that I have complete audit trails for each invoice.

#### Acceptance Criteria

1. WHEN submitting an invoice to JoFotara, THE Odoo_System SHALL store the XML/JSON payload as an attachment
2. WHEN receiving a response from ISTD, THE Odoo_System SHALL store the complete API response as an attachment
3. THE attachments SHALL be linked to the invoice record (account.move)
4. THE attachment names SHALL include timestamps and operation type (e.g., "jofotara_request_2025-02-09_10-30-00.json")
5. THE Odoo_System SHALL store the QR code image as a separate attachment
6. THE attachments SHALL be accessible from the invoice form under the "Attachments" section
7. THE Odoo_System SHALL retain attachments for the same duration as audit logs (minimum 7 years)
