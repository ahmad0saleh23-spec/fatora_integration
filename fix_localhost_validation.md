# Fix Localhost HTTP Validation

## Problem

Odoo is rejecting `http://localhost:8080/core/invoices` with error:
```
Validation Error: API Endpoint must use HTTPS protocol for security.
```

## Solution

I've fixed the validation code to properly handle localhost with port numbers.

### What Was Fixed

**File**: `fatora_integration/models/res_config_settings.py`

**Change**: Updated the hostname extraction to handle port numbers correctly:

```python
# Before (was checking netloc which includes port)
if not (parsed.netloc.startswith('localhost') or ...

# After (extracts hostname without port)
hostname = parsed.hostname or parsed.netloc.split(':')[0]
if not (hostname == 'localhost' or ...
```

Now it correctly recognizes:
- ✅ `http://localhost:8080/core/invoices`
- ✅ `http://localhost:5000/core/invoices`
- ✅ `http://127.0.0.1:8080/core/invoices`
- ✅ `http://192.168.1.100:8080/core/invoices`

## Steps to Apply Fix

### 1. Restart Odoo

```cmd
net stop odoo
net start odoo
```

### 2. Clear Browser Cache

- Press **Ctrl + Shift + Delete**
- Clear cached files
- Close and reopen browser

### 3. Try Again

1. Go to **Settings → General Settings → JoFotara Integration**
2. Enter:
   - Client ID: `test_client_123`
   - Secret Key: `test_secret_456`
   - API Endpoint: `http://localhost:8080/core/invoices`
   - Company Tax ID: `1234567890`
3. Click **Save**
4. Click **Test Connection**

Should now work! ✅

## Alternative: Use 127.0.0.1 Instead

If still having issues, try using the IP address instead:

```
API Endpoint: http://127.0.0.1:8080/core/invoices
```

This should definitely work as it's explicitly checked in the validation.

## Verify the Fix

Run this Python test to verify the validation logic:

```python
from urllib.parse import urlparse

endpoint = "http://localhost:8080/core/invoices"
parsed = urlparse(endpoint)
hostname = parsed.hostname or parsed.netloc.split(':')[0]

print(f"Endpoint: {endpoint}")
print(f"Hostname: {hostname}")
print(f"Is localhost: {hostname == 'localhost'}")
```

Expected output:
```
Endpoint: http://localhost:8080/core/invoices
Hostname: localhost
Is localhost: True
```

## If Still Not Working

If you're still getting the error after restarting Odoo:

### Option 1: Check Odoo Logs

Look for validation errors in Odoo logs:
```
C:\Program Files\Odoo 19.0.20260129\server\odoo.log
```

### Option 2: Temporarily Disable Validation

Edit `res_config_settings.py` and comment out the HTTP validation:

```python
def _validate_endpoint(self, endpoint):
    if not endpoint:
        raise ValidationError(_('API Endpoint cannot be empty.'))
    
    # Temporarily allow all HTTP/HTTPS for testing
    if not (endpoint.startswith('https://') or endpoint.startswith('http://')):
        raise ValidationError(_('API Endpoint must start with http:// or https://'))
    
    # Comment out the rest of validation for now
    return
```

Then restart Odoo and try again.

### Option 3: Use HTTPS with Self-Signed Certificate

If you want to use HTTPS for localhost:

1. Generate self-signed certificate
2. Configure Flask to use HTTPS
3. Use `https://localhost:8080/core/invoices`

But this is overkill for testing - HTTP should work fine.

## Summary

The fix has been applied. Just restart Odoo and it should work!

```cmd
net stop odoo
net start odoo
```

Then try: `http://localhost:8080/core/invoices`
