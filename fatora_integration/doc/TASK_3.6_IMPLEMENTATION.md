# Task 3.6 Implementation: Connection Test Method in Settings Model

## Overview

This document describes the implementation of Task 3.6: "Implement connection test method in settings model" from the JoFotara Odoo Integration specification.

## Requirements Addressed

- **Requirement 2.1**: Test Connection button functionality
- **Requirement 2.2**: Send authentication request to configured API endpoint
- **Requirement 2.3**: Display success message with connection status
- **Requirement 2.4**: Display error message with failure details
- **Requirement 2.5**: Connection status indicator (connected/disconnected/error)

## Implementation Details

### Modified Files

1. **`models/res_config_settings.py`**
   - Enhanced `test_jofotara_connection()` method with full implementation
   - Added token format validation
   - Integrated with `JoFotaraAPIClient.authenticate()`
   - Added connection status updates
   - Implemented user notification system

2. **`tests/test_res_config_settings.py`**
   - Added 5 new test cases (test_21 through test_25)
   - Tests cover success, failure, exception, and validation scenarios
   - Uses mocking to avoid actual API calls during testing

### Key Features

#### 1. Configuration Validation

The method validates all required fields before attempting connection:

```python
# Validate configuration
if not self.jofotara_api_token:
    raise ValidationError(_('API Bearer Token is required to test connection.'))
if not self.jofotara_company_tax_id:
    raise ValidationError(_('Company Tax ID is required to test connection.'))
if not self.jofotara_api_endpoint:
    raise ValidationError(_('API Endpoint is required to test connection.'))
```

#### 2. Token Format Validation

Validates Bearer token format before sending request (Requirement 2.6):

```python
# Validate Bearer token format (basic validation)
token = self.jofotara_api_token.strip()
if not token or len(token) < 10:
    raise ValidationError(_('Bearer Token format is invalid. Token must be at least 10 characters.'))
```

#### 3. API Client Integration

Creates an instance of `JoFotaraAPIClient` and calls `authenticate()`:

```python
# Create API client instance
api_client = JoFotaraAPIClient(
    api_endpoint=self.jofotara_api_endpoint,
    bearer_token=decrypted_token,
    company_tax_id=self.jofotara_company_tax_id
)

# Call authenticate() method
result = api_client.authenticate()
```

#### 4. Connection Status Updates

Updates the `jofotara_connection_status` field based on result:

**On Success:**
```python
connection_status = 'Connected'
self.env['ir.config_parameter'].sudo().set_param(
    'fatora_integration.last_connection_test',
    connection_status
)
```

**On Failure:**
```python
error_message = result.get('message', 'Connection failed')
connection_status = f'Error: {error_message}'
self.env['ir.config_parameter'].sudo().set_param(
    'fatora_integration.last_connection_test',
    connection_status
)
```

#### 5. User Notifications

Displays appropriate messages to users:

**Success Notification:**
```python
return {
    'type': 'ir.actions.client',
    'tag': 'display_notification',
    'params': {
        'title': _('Connection Successful'),
        'message': result.get('message', _('Successfully connected to JoFotara API')),
        'type': 'success',
        'sticky': False,
    }
}
```

**Error Notification:**
```python
return {
    'type': 'ir.actions.client',
    'tag': 'display_notification',
    'params': {
        'title': _('Connection Failed'),
        'message': error_message,
        'type': 'danger',
        'sticky': True,
    }
}
```

#### 6. Exception Handling

Gracefully handles unexpected errors:

```python
except Exception as e:
    error_msg = str(e)
    connection_status = f'Error: {error_msg}'
    self.env['ir.config_parameter'].sudo().set_param(
        'fatora_integration.last_connection_test',
        connection_status
    )
    
    _logger.error(f'JoFotara connection test error: {error_msg}', exc_info=True)
    
    # Display error message to user
    return {
        'type': 'ir.actions.client',
        'tag': 'display_notification',
        'params': {
            'title': _('Connection Test Error'),
            'message': _('An error occurred while testing the connection: %s') % error_msg,
            'type': 'danger',
            'sticky': True,
        }
    }
```

## Test Coverage

### New Test Cases

1. **`test_21_test_connection_invalid_token_format`**
   - Validates that short tokens are rejected
   - Ensures token format validation works

2. **`test_22_test_connection_success`**
   - Mocks successful API authentication
   - Verifies connection status is updated to "Connected"
   - Checks success notification is displayed
   - Validates API client is called with correct parameters

3. **`test_23_test_connection_failure`**
   - Mocks failed API authentication
   - Verifies connection status includes error message
   - Checks error notification is displayed
   - Validates error details are shown to user

4. **`test_24_test_connection_exception`**
   - Mocks exception during API call
   - Verifies graceful error handling
   - Checks error notification is displayed

5. **`test_25_test_connection_uses_decrypted_token`**
   - Verifies that decrypted token is used for API calls
   - Ensures token encryption/decryption works correctly

### Mocking Strategy

Tests use `unittest.mock.patch` to mock the `JoFotaraAPIClient`:

```python
@patch('odoo.addons.fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient')
def test_22_test_connection_success(self, mock_client_class):
    mock_client = MagicMock()
    mock_client.authenticate.return_value = {
        'success': True,
        'message': 'Successfully connected to JoFotara API'
    }
    mock_client_class.return_value = mock_client
    # ... test code
```

This approach:
- Avoids actual API calls during testing
- Allows testing of different scenarios (success, failure, exceptions)
- Verifies correct parameters are passed to API client
- Ensures fast test execution

## User Experience

### Success Flow

1. User navigates to Settings → JoFotara Government Integration
2. User enters API Bearer Token, Company Tax ID, and API Endpoint
3. User clicks "Test Connection" button
4. System validates configuration
5. System calls JoFotara API
6. Green success notification appears: "Connection Successful"
7. Connection status field shows "Connected"

### Failure Flow

1. User navigates to Settings → JoFotara Government Integration
2. User enters invalid credentials
3. User clicks "Test Connection" button
4. System validates configuration
5. System calls JoFotara API
6. Red error notification appears with failure details
7. Connection status field shows "Error: [details]"
8. Notification is sticky (remains visible until dismissed)

### Validation Error Flow

1. User clicks "Test Connection" with incomplete configuration
2. System validates required fields
3. Validation error dialog appears
4. User corrects the issue and retries

## Integration with Existing Components

### API Client

The implementation integrates with the existing `JoFotaraAPIClient` class:

- Uses the `authenticate()` method implemented in Task 3.1
- Passes decrypted Bearer token
- Handles response format from API client
- Respects retry logic and timeout configuration

### Configuration Model

The implementation extends the existing configuration model:

- Uses existing encryption/decryption methods
- Updates existing `jofotara_connection_status` computed field
- Stores test results in `ir.config_parameter`
- Integrates with existing validation logic

### Settings View

The implementation works with the existing settings view:

- Bound to "Test Connection" button created in Task 2.4
- Updates connection status indicator in real-time
- Displays notifications in Odoo's standard notification area

## Validation Results

All validation checks passed:

✓ Method test_jofotara_connection exists
✓ Validates required configuration fields
✓ Validates Bearer token format (Req 2.6)
✓ Imports and instantiates JoFotaraAPIClient
✓ Calls authenticate() method (Req 2.2)
✓ Updates connection status field on success
✓ Updates connection status field on failure
✓ Displays success message to user (Req 2.3)
✓ Displays error message with failure details (Req 2.4)
✓ Handles exceptions gracefully
✓ Returns notification action

## Next Steps

Task 3.6 is now complete. The next tasks in the implementation plan are:

- **Task 3.7**: Write property tests for connection test behavior
  - Property 3: Authentication Request on Connection Test
  - Property 4: Authentication Error Handling
  - Property 5: Token Format Validation

- **Task 4**: Checkpoint - Test API client and configuration

## Notes

- The implementation uses basic token format validation (minimum 10 characters). More sophisticated validation could be added if ISTD provides specific token format requirements.
- The connection status is stored in `ir.config_parameter` to persist across sessions and be accessible by the computed field.
- Error messages are logged using Python's logging module for debugging and troubleshooting.
- The implementation follows Odoo's standard patterns for user notifications and validation errors.

## References

- **Specification**: `.kiro/specs/jofotara-odoo-integration/`
- **Requirements**: Requirements 2.1, 2.2, 2.3, 2.4, 2.5
- **Design**: Section 1 (Configuration Model) and Section 3 (API Client)
- **Related Tasks**: Task 2.1 (Configuration Model), Task 2.4 (Settings View), Task 3.1 (API Client)
