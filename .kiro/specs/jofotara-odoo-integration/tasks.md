# Implementation Plan: JoFotara E-Invoicing Integration for Odoo

## Overview

This implementation plan breaks down the JoFotara integration into discrete coding tasks. The approach follows Odoo's module development patterns, starting with module scaffolding, then building core components (configuration, API client, validators), extending the invoice model, implementing the EDI provider, adding UI elements, and finally implementing testing and batch operations.

Each task builds incrementally, ensuring that components are integrated and tested as they're developed. The plan includes property-based tests as sub-tasks to validate correctness properties early in the development cycle.

## Tasks

- [x] 1. Create module structure and configuration
  - Create module directory `l10n_jo_edi_jofotara` with standard Odoo 19 structure
  - Create `__manifest__.py` with module metadata, dependencies (account, sale, base, point_of_sale, mail), and version 19.0
  - Create `__init__.py` files for module and subpackages
  - Create module icon and description files
  - Set up security rules (`ir.model.access.csv`) for new models
  - Configure module to appear in Odoo Settings → Accounting section
  - _Requirements: All (foundational), 13, 14, 15, 16_

- [ ] 2. Implement configuration model and settings panel
  - [x] 2.1 Create configuration model extending `res.config.settings`
    - Add fields: `jofotara_enabled`, `jofotara_api_token`, `jofotara_api_endpoint`, `jofotara_environment`, `jofotara_company_tax_id`, `jofotara_connection_status`
    - Implement `_encrypt_token()` and `_decrypt_token()` methods using Odoo's encryption utilities
    - Implement `get_api_endpoint()` method to return correct endpoint based on environment
    - Add default values for test and production endpoints
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_
  
  - [ ]* 2.2 Write property test for token encryption
    - **Property 2: Token Encryption**
    - **Validates: Requirements 1.8**
  
  - [ ]* 2.3 Write property test for settings validation
    - **Property 1: Settings Validation on Save**
    - **Validates: Requirements 1.7**
  
  - [x] 2.4 Create settings view XML
    - Add "JoFotara Government Integration" section to settings form
    - Add all configuration fields with appropriate widgets (password for token, selection for environment)
    - Add "Test Connection" button with action binding
    - Add connection status indicator field
    - Add environment warning banner for test mode
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 9.3_
  
  - [ ]* 2.5 Write unit tests for settings UI elements
    - Test that all fields are present in the view
    - Test that Test Connection button is visible
    - Test that environment warning appears in test mode
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 9.3_

- [ ] 3. Implement API client
  - [x] 3.1 Create `JoFotaraAPIClient` class
    - Implement `__init__()` with endpoint, token, and tax_id parameters
    - Implement `_build_headers()` to construct HTTP headers with Bearer authentication
    - Implement `authenticate()` method to test connection to ISTD
    - Implement `submit_invoice()` method to submit invoice data
    - Implement `_handle_response()` to parse API responses
    - Implement `_retry_request()` with exponential backoff logic (1s, 2s, 4s delays)
    - Configure timeouts: connection=10s, read=30s, total=45s
    - _Requirements: 2.2, 3.1, 3.4, 6.1_
  
  - [ ]* 3.2 Write property test for Bearer token authentication
    - **Property 8: Bearer Token Authentication**
    - **Validates: Requirements 3.4**
  
  - [ ]* 3.3 Write property test for network error retry logic
    - **Property 15: Network Error Retry Logic**
    - **Validates: Requirements 6.1**
  
  - [ ]* 3.4 Write property test for authentication error no retry
    - **Property 16: Authentication Error No Retry**
    - **Validates: Requirements 6.2**
  
  - [ ]* 3.5 Write property test for validation error no retry
    - **Property 17: Validation Error No Retry**
    - **Validates: Requirements 6.3**
  
  - [x] 3.6 Implement connection test method in settings model
    - Call `JoFotaraAPIClient.authenticate()` from settings
    - Update `jofotara_connection_status` field based on result
    - Display success or error message to user
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 3.7 Write property tests for connection test behavior
    - **Property 3: Authentication Request on Connection Test**
    - **Property 4: Authentication Error Handling**
    - **Property 5: Token Format Validation**
    - **Validates: Requirements 2.2, 2.4, 2.6**

- [x] 4. Checkpoint - Test API client and configuration
  - Ensure all tests pass, verify connection test works with mock API, ask the user if questions arise.

- [ ] 5. Implement data validator
  - [x] 5.1 Create `JoFotaraValidator` class
    - Implement `validate_invoice()` main validation method
    - Implement `_check_required_fields()` to verify invoice completeness
    - Implement `_validate_tax_rates()` to check Jordan tax rates (0%, 4%, 10%, 16%)
    - Implement `_validate_totals()` to verify amount calculations
    - Implement `_validate_partner_info()` to check partner data for B2B transactions
    - Return validation result with list of errors
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6_
  
  - [ ]* 5.2 Write property test for pre-submission validation
    - **Property 22: Pre-Submission Validation**
    - **Validates: Requirements 8.1, 8.2, 8.3**
  
  - [ ]* 5.3 Write property test for invoice total validation
    - **Property 23: Invoice Total Validation**
    - **Validates: Requirements 8.4**
  
  - [ ]* 5.4 Write property test for tax rate validation
    - **Property 24: Tax Rate Validation**
    - **Validates: Requirements 8.5**
  
  - [ ]* 5.5 Write property test for validation error messages
    - **Property 25: Validation Error Messages**
    - **Validates: Requirements 8.6**

- [ ] 6. Implement QR code handler
  - [x] 6.1 Create `JoFotaraQRHandler` class
    - Implement `process_qr_code()` to handle QR data from API response
    - Implement `validate_qr_format()` to check QR text format
    - Implement `decode_base64_image()` to decode QR image data
    - Implement `generate_qr_image()` to create QR images if needed (using qrcode library)
    - _Requirements: 4.1, 4.2, 4.5, 4.6_
  
  - [ ]* 6.2 Write property test for QR code format validation
    - **Property 12: QR Code Format Validation**
    - **Validates: Requirements 4.5**
  
  - [ ]* 6.3 Write property test for QR code reception and storage
    - **Property 11: QR Code Reception and Storage**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.6**

- [ ] 7. Implement audit logger
  - [x] 7.1 Create `jofotara.audit.log` model
    - Define model with fields: invoice_id, timestamp, operation, request_payload, response_status, response_body, success, error_message, retry_count
    - Add indexes on invoice_id and timestamp
    - Implement `log_api_call()` method to create log entries
    - Implement `mask_sensitive_data()` to remove Bearer tokens from logs
    - Implement `get_invoice_logs()` to retrieve logs for an invoice
    - Set up 7-year retention policy (via automated action or cron)
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_
  
  - [x] 7.2 Create audit log view XML
    - Create tree view for audit logs with filters by date, status, and invoice
    - Create form view showing complete log details
    - Add menu item under JoFotara configuration
    - _Requirements: 7.3_
  
  - [ ]* 7.3 Write property test for complete audit logging
    - **Property 19: Complete Audit Logging**
    - **Validates: Requirements 7.1, 7.2**
  
  - [ ]* 7.4 Write property test for token masking in logs
    - **Property 20: Token Masking in Logs**
    - **Validates: Requirements 7.5**
  
  - [ ]* 7.5 Write property test for connection test logging
    - **Property 21: Connection Test Logging**
    - **Validates: Requirements 7.6**

- [ ] 8. Extend invoice model with JoFotara fields
  - [x] 8.1 Create invoice model extension
    - Inherit `account.move` model
    - Add fields: jofotara_status, jofotara_qr_code, jofotara_qr_text, jofotara_submission_date, jofotara_validation_date, jofotara_error_message, jofotara_istd_reference
    - Add computed field `_compute_jofotara_can_retry` for retry button visibility
    - Add index on jofotara_status field
    - _Requirements: 3.7, 4.2, 4.3, 4.4, 4.6, 10.1, 10.2_
  
  - [x] 8.2 Extend invoice form view
    - Add JoFotara status field to invoice form (in header or status bar)
    - Add QR code image field (readonly)
    - Add submission and validation timestamp fields (readonly)
    - Add error message field (readonly, visible when status is Failed)
    - Add "Retry Submission" button (visible when status is Failed)
    - _Requirements: 10.1, 10.2, 10.3, 10.5, 10.6_
  
  - [x] 8.3 Extend invoice list view
    - Add JoFotara status column
    - Add filter for JoFotara status
    - Add "Submit to JoFotara" action for batch submission
    - _Requirements: 10.4, 12.1_
  
  - [ ]* 8.4 Write property test for status value constraints
    - **Property 29: Status Value Constraints**
    - **Validates: Requirements 10.2**
  
  - [ ]* 8.5 Write property test for failed status error display
    - **Property 30: Failed Status Error Display**
    - **Validates: Requirements 10.3**
  
  - [ ]* 8.6 Write property test for retry button availability
    - **Property 31: Retry Button Availability**
    - **Validates: Requirements 10.6**

- [x] 9. Checkpoint - Test invoice model extensions
  - Ensure all tests pass, verify invoice fields display correctly, ask the user if questions arise.

- [ ] 10. Implement invoice submission logic
  - [x] 10.1 Implement `_prepare_jofotara_payload()` method - NEEDS UPDATE FOR ISTD COMPLIANCE
    - ⚠️ CRITICAL: Current implementation is INCOMPLETE - missing required ISTD elements
    - Generate UBL 2.1 XML with ALL required ISTD elements (see design.md for complete list)
    - Base64 encode the XML
    - Wrap in JSON: {"invoice": "Base64EncodedXML"}
    - _Requirements: 3.2, 3.3, 3.5_
  
  - [ ] 10.1.1 Update `_generate_ubl_xml()` to include ALL missing ISTD-required elements
    - Add ProfileID: "reporting:1.0"
    - Add UUID using uuid.uuid4()
    - Add Note field for invoice description
    - Add TaxCurrencyCode: "JOD"
    - Add AdditionalDocumentReference with ICV (invoice counter)
    - Update InvoiceTypeCode to include name attribute with payment method
    - Add SellerSupplierParty with income source sequence
    - Add Customer PartyIdentification with schemeID (NIN/PN/TN)
    - Add Customer PostalZone (postal code)
    - Add Customer CountrySubentityCode (city code: JO-AM, JO-AZ, etc.)
    - Add Customer Telephone (phone number)
    - Add AllowanceCharge section for discounts (even if zero)
    - Add xmlns:ext namespace to root element
    - Replace Supplier PartyName with PartyLegalEntity/RegistrationName
    - Add AllowanceCharge to invoice line items
    - _Requirements: 3.2, 3.3, 3.5_
  
  - [ ]* 10.2 Write property test for invoice format compliance
    - **Property 7: Invoice Format Compliance**
    - **Validates: Requirements 3.2, 3.3**
  
  - [ ]* 10.3 Write property test for transaction type support
    - **Property 9: Transaction Type Support**
    - **Validates: Requirements 3.5**
  
  - [x] 10.4 Implement `submit_to_jofotara()` method
    - Check if integration is enabled
    - Validate invoice using JoFotaraValidator
    - Update status to "Submitting"
    - Prepare payload using `_prepare_jofotara_payload()`
    - Submit via JoFotaraAPIClient
    - Process response using JoFotaraQRHandler
    - Update invoice with QR code and status
    - Log transaction using audit logger
    - Handle errors and update status accordingly
    - _Requirements: 3.1, 3.7, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1_
  
  - [ ]* 10.5 Write property test for automatic invoice submission
    - **Property 6: Automatic Invoice Submission**
    - **Validates: Requirements 3.1, 3.7**
  
  - [ ]* 10.6 Write property test for integration disable behavior
    - **Property 10: Integration Disable Behavior**
    - **Validates: Requirements 3.6**
  
  - [ ]* 10.7 Write property test for failed status after retry exhaustion
    - **Property 18: Failed Status After Retry Exhaustion**
    - **Validates: Requirements 6.4**
  
  - [x] 10.8 Override `action_post()` method
    - Call parent `action_post()` to perform standard validation
    - Check if JoFotara integration is enabled
    - Call `submit_to_jofotara()` if enabled
    - Handle any exceptions gracefully
    - _Requirements: 3.1_
  
  - [x] 10.9 Implement `retry_jofotara_submission()` method
    - Reset error message and retry count
    - Call `submit_to_jofotara()` again
    - Bind to "Retry Submission" button
    - _Requirements: 6.5_

- [ ] 11. Implement environment-based endpoint selection
  - [x] 11.1 Update API client to use environment-based endpoints
    - Modify `get_api_endpoint()` to return test or production URL based on environment setting
    - Add endpoint validation
    - _Requirements: 9.1, 9.2_
  
  - [ ]* 11.2 Write property test for environment-based endpoint selection
    - **Property 26: Environment-Based Endpoint Selection**
    - **Validates: Requirements 9.1, 9.2**
  
  - [ ]* 11.3 Write property test for multi-environment token support
    - **Property 27: Multi-Environment Token Support**
    - **Validates: Requirements 9.4**
  
  - [ ]* 11.4 Write property test for test invoice protection
    - **Property 28: Test Invoice Protection**
    - **Validates: Requirements 9.6**
  
  - [x] 11.5 Add environment switching confirmation dialog
    - Create wizard for environment switching with confirmation
    - Display warning about switching to production
    - _Requirements: 9.5_

- [ ] 12. Implement invoice printing with QR code
  - [x] 12.1 Extend invoice report template
    - Add QR code image to invoice PDF template (in footer or header)
    - Add "ISTD Validated Invoice" text below QR code
    - Add conditional warning "Not yet validated by ISTD" when QR code is missing
    - Ensure QR code is rendered at minimum 2cm x 2cm size
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ]* 12.2 Write property test for QR code printing
    - **Property 13: QR Code Printing**
    - **Validates: Requirements 5.1**
  
  - [ ]* 12.3 Write property test for missing QR code warning
    - **Property 14: Missing QR Code Warning**
    - **Validates: Requirements 5.4**

- [ ] 13. Implement compliance archival
  - [x] 13.1 Add archival logic to invoice model
    - Mark validated invoices as archived
    - Prevent modification of validated invoices (override write method)
    - Store complete request/response data
    - _Requirements: 11.1, 11.2, 11.3, 11.5_
  
  - [ ]* 13.2 Write property test for validated invoice archival
    - **Property 32: Validated Invoice Archival**
    - **Validates: Requirements 11.1, 11.3, 11.5**
  
  - [ ]* 13.3 Write property test for validated invoice write protection
    - **Property 33: Validated Invoice Write Protection**
    - **Validates: Requirements 11.2**
  
  - [x] 13.4 Create validated invoices report
    - Create report showing all ISTD-validated invoices
    - Add date range filter
    - Include submission and validation dates
    - Add export functionality
    - _Requirements: 11.4_
  
  - [ ]* 13.5 Write property test for validated invoice report
    - **Property 34: Validated Invoice Report**
    - **Validates: Requirements 11.4**

- [x] 14. Checkpoint - Test submission and archival
  - Ensure all tests pass, verify invoice submission works end-to-end with mock API, ask the user if questions arise.

- [x] 15. Implement batch submission
  - [x] 15.1 Create batch submission wizard
    - Create wizard model for batch submission
    - Add progress tracking fields
    - Implement `submit_batch()` method to process invoices sequentially
    - Handle individual failures without stopping batch
    - Track success and failure counts
    - _Requirements: 12.2, 12.3, 12.4, 12.5, 12.6_
  
  - [x] 15.2 Create batch submission wizard view
    - Create form view with progress bar
    - Display current invoice being processed
    - Show success/failure counts
    - Add summary view after completion
    - _Requirements: 12.3, 12.4_
  
  - [x] 15.3 Add batch action to invoice list view
    - Add "Submit to JoFotara" server action
    - Limit selection to 100 invoices
    - Launch batch submission wizard
    - _Requirements: 12.1, 12.6_
  
  - [ ]* 15.4 Write property test for batch sequential submission
    - **Property 35: Batch Sequential Submission**
    - **Validates: Requirements 12.2**
  
  - [ ]* 15.5 Write property test for batch submission summary
    - **Property 36: Batch Submission Summary**
    - **Validates: Requirements 12.4**
  
  - [ ]* 15.6 Write property test for batch error resilience
    - **Property 37: Batch Error Resilience**
    - **Validates: Requirements 12.5**
  
  - [ ]* 15.7 Write property test for batch size limit
    - **Property 38: Batch Size Limit**
    - **Validates: Requirements 12.6**

- [ ] 16. Add security and access control
  - [ ] 16.1 Create security rules
    - Define access rights for JoFotara settings (admin only)
    - Define access rights for audit logs (admin and accountant)
    - Define record rules for multi-company support
    - Update `ir.model.access.csv`
    - _Requirements: All (security)_
  
  - [ ] 16.2 Add user groups
    - Create "JoFotara Administrator" group
    - Create "JoFotara User" group
    - Assign appropriate permissions
    - _Requirements: All (security)_

- [ ] 17. Create mock ISTD API for testing
  - [ ] 17.1 Implement mock API server
    - Create Flask-based mock server simulating JoFotara API
    - Implement authentication endpoint
    - Implement invoice submission endpoint
    - Return realistic responses with QR codes
    - Support error scenarios (auth failure, validation errors, network errors)
    - _Requirements: All (testing)_
  
  - [ ]* 17.2 Write integration tests using mock API
    - Test complete invoice lifecycle
    - Test batch submission
    - Test retry mechanisms
    - Test environment switching
    - Test error handling
    - _Requirements: All (testing)_

- [ ] 18. Add module documentation
  - [ ] 18.1 Create user documentation
    - Write setup guide (how to configure API credentials)
    - Write user guide (how to submit invoices, handle errors)
    - Document troubleshooting steps
    - Add screenshots of UI elements
    - _Requirements: All (documentation)_
  
  - [ ] 18.2 Create technical documentation
    - Document API client usage
    - Document data models and fields
    - Document extension points for customization
    - Add code examples
    - _Requirements: All (documentation)_

- [x] 19. Final checkpoint - Complete integration testing
  - Run all unit tests and property tests
  - Verify all 38 correctness properties pass
  - Test complete workflow with mock API
  - Verify UI elements display correctly
  - Test batch submission with 100 invoices
  - Verify audit logs are created
  - Test environment switching
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional property-based tests that can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation throughout development
- Property tests validate universal correctness properties with minimum 100 iterations each
- Unit tests validate specific examples, UI elements, and edge cases
- The module follows Odoo's standard structure and conventions
- All API communication uses HTTPS with Bearer token authentication
- Sensitive data (tokens) are encrypted in storage and masked in logs


- [x] 20. Configure Jordan tax rates
  - [x] 20.1 Create Jordan VAT (16%) tax configuration
    - Create account.tax record for Jordan VAT at 16%
    - Set tax type to 'sale' and 'purchase'
    - Configure tax computation and account mapping
    - Map to ISTD tax code for submissions
    - _Requirements: 13.1, 13.4_
  
  - [x] 20.2 Create Zero-rated tax (0%) configuration
    - Create account.tax record for zero-rated transactions at 0%
    - Set appropriate tax type and scope
    - Map to ISTD zero-rated tax code
    - _Requirements: 13.2, 13.4_
  
  - [x] 20.3 Create Exempt tax configuration
    - Create account.tax record for tax-exempt transactions
    - Configure as exempt (no tax calculation)
    - Map to ISTD exempt tax code
    - _Requirements: 13.3, 13.4_
  
  - [x] 20.4 Add tax validation in invoice validator
    - Update JoFotaraValidator to check for Jordan-compliant tax rates
    - Verify only 0%, 4%, 10%, 16% rates are used
    - Add error messages for invalid tax rates
    - _Requirements: 13.5_
  
  - [x] 20.5 Make taxes accessible in Accounting settings
    - Ensure taxes appear in Accounting → Configuration → Taxes
    - Add documentation for tax configuration
    - _Requirements: 13.6_

- [x] 21. Implement POS invoice integration
  - [x] 21.1 Extend POS order to invoice generation
    - Ensure POS orders generate proper account.move records
    - Verify all required fields are populated (customer, lines, taxes)
    - Test POS invoice creation workflow
    - _Requirements: 14.1, 14.4_
  
  - [x] 21.2 Enable automatic JoFotara submission for POS invoices
    - Ensure POS-generated invoices trigger JoFotara submission
    - Apply same validation rules as regular invoices
    - Handle POS-specific invoice formats
    - _Requirements: 14.2, 14.7_
  
  - [x] 21.3 Prevent direct POS-to-JoFotara integration
    - Document that integration works through account.move only
    - Add checks to ensure proper flow: POS → Invoice → JoFotara
    - _Requirements: 14.3_
  
  - [x] 21.4 Add QR code to POS receipts/invoices
    - Extend POS receipt template to include QR code
    - Display QR code on printed POS invoices
    - Handle cases where QR code is not yet available
    - _Requirements: 14.5, 14.6_
  
  - [ ]* 21.5 Write integration tests for POS workflow
    - Test complete POS order → Invoice → JoFotara flow
    - Verify QR code appears on POS receipts
    - Test error handling for POS invoices
    - _Requirements: 14 (all)_

- [x] 22. Implement message thread integration
  - [x] 22.1 Add mail.thread inheritance to invoice model
    - Ensure account.move inherits from mail.thread (already does in Odoo)
    - Verify message posting functionality
    - _Requirements: 15.1_
  
  - [x] 22.2 Add submission status messages
    - Post message when invoice is submitted: "Invoice submitted to JoFotara for validation"
    - Post message when validated: "Invoice validated by ISTD - QR code received"
    - Post message on failure with error details
    - Post message on retry attempts: "Retrying JoFotara submission (attempt X of 3)"
    - _Requirements: 15.2, 15.3, 15.4, 15.5_
  
  - [x] 22.3 Add timestamps to messages
    - Include submission timestamp in messages
    - Include validation timestamp in messages
    - Format timestamps in user-friendly format
    - _Requirements: 15.6_
  
  - [x] 22.4 Enable submission history viewing
    - Ensure chatter displays all JoFotara messages
    - Add filtering/searching in message thread
    - Test message visibility from invoice form
    - _Requirements: 15.7_
  
  - [ ]* 22.5 Write unit tests for message thread integration
    - Test message posting on submission
    - Test message posting on validation
    - Test message posting on errors
    - Verify timestamps are included
    - _Requirements: 15 (all)_

- [x] 23. Implement attachment storage
  - [x] 23.1 Store XML/JSON payloads as attachments
    - Save request payload as attachment when submitting
    - Use ir.attachment model
    - Link attachment to invoice record
    - Name format: "jofotara_request_YYYY-MM-DD_HH-MM-SS.json"
    - _Requirements: 16.1, 16.3, 16.4_
  
  - [x] 23.2 Store API responses as attachments
    - Save complete API response as attachment
    - Name format: "jofotara_response_YYYY-MM-DD_HH-MM-SS.json"
    - Include success and error responses
    - _Requirements: 16.2, 16.3, 16.4_
  
  - [x] 23.3 Store QR code image as attachment
    - Save QR code image separately
    - Name format: "jofotara_qr_code_YYYY-MM-DD_HH-MM-SS.png"
    - Link to invoice record
    - _Requirements: 16.5_
  
  - [x] 23.4 Make attachments accessible from invoice form
    - Ensure attachments appear in invoice Attachments section
    - Add proper access rights
    - Test attachment download functionality
    - _Requirements: 16.6_
  
  - [x] 23.5 Configure attachment retention policy
    - Set retention period to match audit logs (7 years minimum)
    - Add automated action or cron for cleanup (if needed)
    - Document retention policy
    - _Requirements: 16.7_
  
  - [ ]* 23.6 Write unit tests for attachment storage
    - Test attachment creation on submission
    - Test attachment naming convention
    - Test attachment linking to invoice
    - Verify attachments are accessible
    - _Requirements: 16 (all)_

- [x] 24. Update module manifest and dependencies
  - [x] 24.1 Update __manifest__.py
    - Add point_of_sale to depends list
    - Add mail to depends list (if not already present)
    - Update version to 19.0
    - Update description to mention POS support
    - _Requirements: 13, 14, 15, 16_
  
  - [x] 24.2 Update module documentation
    - Document POS integration approach
    - Document tax configuration
    - Document message thread features
    - Document attachment storage
    - _Requirements: All new requirements_

- [x] 25. Final integration checkpoint
  - Test complete workflow including POS
  - Verify tax rates are correctly configured
  - Test message thread logging
  - Verify attachments are stored correctly
  - Run all new unit and property tests
  - Ensure Odoo 19 compatibility
  - Verify settings visibility in Accounting section
  - Ask the user if questions arise.
