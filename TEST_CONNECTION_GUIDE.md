# Test Connection Button - Quick Start Guide

## Overview

This guide helps you test the "Test Connection" button in Odoo using a mock server.

## Prerequisites

- Python 3.6+
- Flask library: `pip install flask`
- Requests library: `pip install requests`

## Step 1: Start the Mock Server

Open a command prompt and run:

```cmd
python test_connection_mock_server.py
```

You should see:

```
================================================================================
JoFotara Mock Server - Test Connection Button
================================================================================

Server starting on: http://localhost:8080

Test Credentials:
  Client ID:  test_client_123
  Secret Key: test_secret_456

Endpoints:
  Auth Test:  GET/POST http://localhost:8080/core/invoices/auth/test
  Submit:     POST http://localhost:8080/core/invoices/
  Health:     GET http://localhost:8080/health
```

**Keep this window open!** The server needs to stay running.

## Step 2: Verify Mock Server (Optional)

In another command prompt, run:

```cmd
python test_mock_server.py
```

This will test all endpoints and verify the mock server is working correctly.

Expected output:
```
✅ PASS - Health Check
✅ PASS - Valid Authentication
✅ PASS - Invalid Authentication
✅ PASS - Missing Headers

Total: 4/4 tests passed
```

## Step 3: Configure Odoo

1. **Open Odoo** in your browser

2. **Go to Settings** → **General Settings**

3. **Scroll down** to find **"JoFotara E-Invoicing Integration"** section

4. **Enable the integration** (check the box)

5. **Enter the test credentials**:
   ```
   Client ID:     test_client_123
   Secret Key:    test_secret_456
   API Endpoint:  http://localhost:8080/core/invoices
   Company Tax ID: 1234567890
   ```

6. **Click Save**

## Step 4: Test Connection

1. **Click the "Test Connection" button**

2. **Expected result**: 
   ```
   ✅ Connection Successful
   Successfully connected to JoFotara API
   ```

3. **Check the mock server terminal** - you should see:
   ```
   [10:30:45] GET    /core/invoices/auth/test              200 - ✅ Auth successful
   ```

## Troubleshooting

### ❌ "Connection refused"

**Problem**: Mock server is not running

**Solution**: 
1. Start the mock server: `python test_connection_mock_server.py`
2. Make sure it's running on port 8080
3. Check if another application is using port 8080

### ❌ "Invalid credentials"

**Problem**: Wrong Client ID or Secret Key

**Solution**: 
1. Use exactly these credentials:
   - Client ID: `test_client_123`
   - Secret Key: `test_secret_456`
2. Make sure there are no extra spaces
3. Copy-paste from this guide

### ❌ "API Endpoint must use HTTPS protocol"

**Problem**: Odoo is rejecting HTTP endpoint

**Solution**: 
1. Make sure you're using: `http://localhost:8080/core/invoices`
2. The code should allow HTTP for localhost
3. If still failing, restart Odoo service

### ❌ "Connection error: HTTPConnectionPool"

**Problem**: Odoo can't reach the mock server

**Solution**: 
1. Verify mock server is running
2. Check the endpoint URL is correct
3. Try: `http://127.0.0.1:8080/core/invoices` instead of localhost
4. Check Windows Firewall settings

## Test Scenarios

### ✅ Valid Credentials
```
Client ID:  test_client_123
Secret Key: test_secret_456
Result:     ✅ Connection Successful
```

### ❌ Invalid Client ID
```
Client ID:  wrong_client
Secret Key: test_secret_456
Result:     ❌ Connection Failed - Invalid Client-Id
```

### ❌ Invalid Secret Key
```
Client ID:  test_client_123
Secret Key: wrong_secret
Result:     ❌ Connection Failed - Invalid Secret-Key
```

### ❌ Missing Credentials
```
Client ID:  (empty)
Secret Key: (empty)
Result:     ❌ Validation Error - Client ID is required
```

## Mock Server Features

- ✅ Validates Client-Id and Secret-Key headers
- ✅ Returns proper HTTP status codes (200, 401, 400)
- ✅ Logs all requests with timestamps
- ✅ Supports both auth test and invoice submission
- ✅ Returns mock QR codes for invoice submissions
- ✅ Color-coded terminal output

## Files Created

1. **`test_connection_mock_server.py`** - Mock server (Flask)
2. **`test_mock_server.py`** - Test suite to verify mock server
3. **`TEST_CONNECTION_GUIDE.md`** - This guide

## Next Steps

After successfully testing the connection:

1. **Test invoice submission** (create and validate an invoice in Odoo)
2. **Switch to real ISTD endpoint** when ready for production
3. **Get real credentials** from JoFotara portal
4. **Update configuration** with real Client ID and Secret Key

## Real ISTD Configuration

When ready for production:

```
Client ID:     (your real Client ID from JoFotara portal)
Secret Key:    (your real Secret Key from JoFotara portal)
API Endpoint:  https://backend.jofotara.gov.jo/core/invoices
Company Tax ID: (your real Tax ID)
```

---

**Happy Testing!** 🎉

If you encounter any issues, check the mock server terminal for detailed logs.
