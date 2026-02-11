# Task 7.1 Implementation: JoFotara Audit Log Model

## Overview

This document describes the implementation of the `jofotara.audit.log` model for the JoFotara E-Invoicing Integration module. The audit log provides comprehensive tracking of all API interactions with the JoFotara system for compliance and troubleshooting purposes.

## Implementation Date

February 2025

## Requirements Validated

This implementation validates the following requirements:
- **Requirement 7.1**: Create Submission_Log entry for every API request
- **Requirement 7.2**: Record timestamp, invoice number, request payload, response status, response body, and error messages
- **Requirement 7.3**: Provide view to access logs filtered by date, status, and invoice
- **Requirement 7.4**: Retain entries for minimum 7 years
- **Requirement 7.5**: Mask Bearer_Token in log entries
- **Requirement 7.6**: Log connection test attempts

## Files Created/Modified

### 1. Model Implementation
**File**: `fatora_integration/models/jofotara_audit_log.py`

**Key Features**:
- Complete audit log model with all required fields
- Automatic timestamp recording
- Support for three operation types: test_connection, submit_invoice, retry_submission
- Indexes on invoice_id and timestamp for performance
- Computed field for operation display with retry count

**Core Methods**:

#### `log_api_call(invoice, operation, request, response, success, error, retry_count)`
Creates an audit log entry for an API call. Automatically masks sensitive data before storage.

**Parameters**:
- `invoice`: account.move record
- `operation`: str - 'test_connection', 'submit_invoice', or 'retry_submission'
- `request`: dict - Request data sent to API
- `response`: dict - Response received from API (or None if request failed)
- `success`: bool - Whether the operation succeeded
- `error`: str - Error message if operation failed
- `retry_count`: int - Number of retry attempts

**Returns**: jofotara.audit.log record

**Example Usage**:
```python
log = self.env['jofotara.audit.log'].log_api_call(
    invoice=invoice_record,
    operation='submit_invoice',
    request={'invoice_number': 'INV/2025/0001', 'amount': 100.0},
    response={'status_code': 200, 'qr_code': 'abc123'},
    success=True,
    error=None,
    retry_count=0
)
```

#### `mask_sensitive_data(data)`
Removes Bearer tokens and other sensitive data from logs.

**Masking Patterns**:
- Bearer tokens in Authorization headers: `Bearer <token>` → `Bearer ***MASKED***`
- API token fields: `"jofotara_api_token": "secret"` → `"jofotara_api_token": "***MASKED***"`
- Generic token fields: `"api_token": "secret"` → `"api_token": "***MASKED***"`

**Parameters**:
- `data`: dict or str - Data to mask

**Returns**: dict or str - Data with sensitive information masked

**Example**:
```python
data = {
    'headers': {'Authorization': 'Bearer abc123def456'},
    'invoice': 'INV/2025/0001'
}
masked = self.env['jofotara.audit.log'].mask_sensitive_data(data)
# Result: {'headers': {'Authorization': 'Bearer ***MASKED***'}, 'invoice': 'INV/2025/0001'}
```

#### `get_invoice_logs(invoice_id)`
Retrieves all audit logs for a specific invoice, ordered by timestamp descending.

**Parameters**:
- `invoice_id`: int - ID of the invoice

**Returns**: jofotara.audit.log recordset

**Example**:
```python
logs = self.env['jofotara.audit.log'].get_invoice_logs(invoice.id)
for log in logs:
    print(f"{log.timestamp}: {log.operation} - Success: {log.success}")
```

#### `cleanup_old_logs()`
Cleans up audit logs older than 7 years. Should be called by scheduled action.

**Returns**: int - Number of logs deleted

**Example**:
```python
deleted_count = self.env['jofotara.audit.log'].cleanup_old_logs()
print(f"Deleted {deleted_count} old audit logs")
```

### 2. View Implementation
**File**: `fatora_integration/views/jofotara_audit_log_views.xml`

**Views Created**:

#### Tree View
- Displays key information: timestamp, invoice number, operation, success status, HTTP status, retry count
- Read-only (create, edit, delete disabled)
- Error message field hidden by default (optional column)

#### Form View
- Organized into groups: Basic Info and Status Info
- Three-tab notebook:
  - **Request Tab**: Shows request payload with text widget
  - **Response Tab**: Shows response body with text widget
  - **Error Details Tab**: Shows error message (only visible when error exists)
- Read-only form

#### Search View
**Filters**:
- Successful operations
- Failed operations
- Operations with retries
- By operation type (test connection, submit invoice, retry submission)
- By date (today, last 7 days, last 30 days)

**Group By**:
- Invoice
- Operation
- Success status
- Date

#### Action
- Default filter: Last 30 days
- Help text explaining audit log purpose
- Accessible from JoFotara menu

### 3. Cron Job Configuration
**File**: `fatora_integration/data/jofotara_cron_data.xml`

**Scheduled Action**:
- **Name**: JoFotara: Cleanup Old Audit Logs
- **Model**: jofotara.audit.log
- **Method**: cleanup_old_logs()
- **Interval**: Monthly
- **Active**: Yes
- **Priority**: 10

This ensures compliance with the 7-year retention policy by automatically removing logs older than 7 years.

### 4. Menu Configuration
**File**: `fatora_integration/views/jofotara_menu.xml`

**Menu Structure**:
```
Accounting
└── Configuration
    └── JoFotara
        └── Audit Logs
```

The audit logs are accessible under the JoFotara configuration menu in the Accounting module.

### 5. Security Configuration
**File**: `fatora_integration/security/ir.model.access.csv`

**Access Rights**:
- **JoFotara Users**: Read-only access to audit logs
- **JoFotara Administrators**: Full access (read, write, create, delete)

This ensures that regular users can view logs for troubleshooting, while only administrators can manage them.

### 6. Test Implementation
**File**: `fatora_integration/tests/test_jofotara_audit_log.py`

**Test Coverage**:

1. **test_log_api_call_success**: Verifies successful API call logging
2. **test_log_api_call_failure**: Verifies failed API call logging
3. **test_mask_sensitive_data_bearer_token**: Tests Bearer token masking
4. **test_mask_sensitive_data_api_token_field**: Tests API token field masking
5. **test_mask_sensitive_data_string_input**: Tests masking with string input
6. **test_get_invoice_logs**: Tests retrieving logs for specific invoice
7. **test_operation_display_with_retry**: Tests operation display with retry count
8. **test_operation_display_without_retry**: Tests operation display without retry
9. **test_cleanup_old_logs**: Tests 7-year retention cleanup
10. **test_name_get**: Tests custom display name
11. **test_log_with_retry_count**: Tests logging with retry count
12. **test_log_without_response**: Tests logging when request fails before response

All tests use Odoo's TransactionCase for proper database transaction handling.

## Database Schema

### Table: jofotara_audit_log

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PRIMARY KEY | Unique identifier |
| invoice_id | INTEGER | FOREIGN KEY, NOT NULL, INDEX | Related invoice |
| timestamp | TIMESTAMP | NOT NULL, INDEX | When API call occurred |
| operation | VARCHAR(50) | NOT NULL | Operation type |
| request_payload | TEXT | | JSON request (masked) |
| response_status | INTEGER | | HTTP status code |
| response_body | TEXT | | API response |
| success | BOOLEAN | DEFAULT FALSE | Success status |
| error_message | TEXT | | Error details |
| retry_count | INTEGER | DEFAULT 0 | Number of retries |
| create_date | TIMESTAMP | | Record creation date |
| write_date | TIMESTAMP | | Last update date |
| create_uid | INTEGER | FOREIGN KEY | Creator user |
| write_uid | INTEGER | FOREIGN KEY | Last updater user |

**Indexes**:
- `idx_jofotara_audit_invoice`: On invoice_id for fast invoice log retrieval
- `idx_jofotara_audit_timestamp`: On timestamp for date-based filtering

## Usage Examples

### 1. Logging a Successful Invoice Submission

```python
# In account_move.py submit_to_jofotara() method
audit_log = self.env['jofotara.audit.log']

request_data = {
    'invoice_number': self.name,
    'amount': self.amount_total,
    'headers': {
        'Authorization': f'Bearer {api_token}'
    }
}

response_data = {
    'status_code': 200,
    'qr_code': 'base64_encoded_qr',
    'reference': 'ISTD-123456'
}

audit_log.log_api_call(
    invoice=self,
    operation='submit_invoice',
    request=request_data,
    response=response_data,
    success=True,
    error=None,
    retry_count=0
)
```

### 2. Logging a Failed Submission with Retry

```python
# After retry attempt fails
audit_log.log_api_call(
    invoice=self,
    operation='retry_submission',
    request=request_data,
    response=None,  # No response received
    success=False,
    error='Connection timeout after 30 seconds',
    retry_count=2
)
```

### 3. Logging a Connection Test

```python
# In res_config_settings.py test_jofotara_connection() method
audit_log = self.env['jofotara.audit.log']

# Create a dummy invoice for connection test logging
# (or use a special invoice record for system operations)
test_invoice = self.env['account.move'].search([], limit=1)

audit_log.log_api_call(
    invoice=test_invoice,
    operation='test_connection',
    request={'endpoint': api_endpoint},
    response={'status_code': 200, 'message': 'Connected'},
    success=True,
    error=None,
    retry_count=0
)
```

### 4. Retrieving Logs for an Invoice

```python
# Get all logs for an invoice
logs = self.env['jofotara.audit.log'].get_invoice_logs(invoice.id)

# Display in chatter or UI
for log in logs:
    message = f"{log.timestamp}: {log.operation_display}"
    if log.success:
        message += " - Success"
    else:
        message += f" - Failed: {log.error_message}"
    print(message)
```

### 5. Manual Cleanup (for testing)

```python
# Manually trigger cleanup
deleted = self.env['jofotara.audit.log'].cleanup_old_logs()
print(f"Cleaned up {deleted} old audit logs")
```

## Integration Points

### 1. Invoice Submission (account_move.py)
The audit log should be called from:
- `submit_to_jofotara()`: Log each submission attempt
- `retry_jofotara_submission()`: Log retry attempts
- `_process_jofotara_response()`: Log response processing

### 2. Configuration Testing (res_config_settings.py)
The audit log should be called from:
- `test_jofotara_connection()`: Log connection test results

### 3. API Client (jofotara_api_client.py)
The API client should return structured response data that includes:
- HTTP status code
- Response body
- Error messages
- Success/failure status

This data is then passed to the audit log by the calling methods.

## Compliance Notes

### 7-Year Retention
- Automated cleanup runs monthly via cron job
- Logs older than 7 years (2,555 days) are automatically deleted
- Complies with Jordan tax law requirements
- Manual cleanup can be triggered if needed

### Data Privacy
- Bearer tokens are automatically masked before storage
- API tokens in any field are masked
- Authorization headers are sanitized
- Original sensitive data is never stored in logs

### Audit Trail
- Complete request/response data stored (except sensitive fields)
- Timestamps recorded for all operations
- Retry attempts tracked with count
- Success/failure status clearly indicated
- Error messages preserved for troubleshooting

## Performance Considerations

### Indexes
- `invoice_id` index: Fast retrieval of all logs for an invoice
- `timestamp` index: Efficient date-based filtering and cleanup

### Storage
- Text fields used for JSON data (flexible, searchable)
- Binary data (QR codes) stored in invoice record, not audit log
- Automatic cleanup prevents unbounded growth

### Query Optimization
- Default search filter (last 30 days) limits result set
- Pagination in tree view for large result sets
- Computed fields stored for faster display

## Testing

### Unit Tests
Run the test suite:
```bash
odoo-bin -d test_db -i fatora_integration --test-enable --stop-after-init
```

### Manual Testing Checklist
- [ ] Create audit log entry via log_api_call()
- [ ] Verify Bearer token is masked in request_payload
- [ ] Verify API token fields are masked
- [ ] Retrieve logs for specific invoice
- [ ] Filter logs by date range
- [ ] Filter logs by success/failure
- [ ] Filter logs by operation type
- [ ] View log details in form view
- [ ] Verify cron job is created and active
- [ ] Test cleanup_old_logs() method
- [ ] Verify menu item appears in Accounting > Configuration
- [ ] Test access rights for users and administrators

## Future Enhancements

Potential improvements for future versions:
1. Export audit logs to CSV/Excel for external analysis
2. Dashboard with audit log statistics (success rate, error trends)
3. Email notifications for repeated failures
4. Integration with external logging systems (Sentry, ELK stack)
5. Configurable retention period (currently fixed at 7 years)
6. Audit log archival to external storage before deletion

## Conclusion

The audit log implementation provides comprehensive tracking of all JoFotara API interactions, ensuring compliance with Jordan's tax law requirements while providing valuable troubleshooting capabilities. The automatic masking of sensitive data protects security credentials, and the 7-year retention policy with automated cleanup ensures long-term compliance without manual intervention.
