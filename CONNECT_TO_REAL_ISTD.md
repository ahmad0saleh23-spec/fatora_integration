# Connect to Real ISTD JoFotara API

## Overview

This guide will help you connect Odoo to the **official ISTD JoFotara e-invoicing system** (Jordan government).

## Step 1: Update Database to Use Real Endpoint

Run this SQL to switch from localhost to the real ISTD API:

```sql
-- Update to official ISTD test endpoint
UPDATE ir_config_parameter 
SET value = 'https://backend-test.jofotara.gov.jo/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

-- Clear test credentials
UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_id';

UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_secret';

UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.company_tax_id';
```

Or run the SQL file:
```cmd
psql -U odoo -d areeb -f use_real_istd_endpoint.sql
```

## Step 2: Get Your Real Credentials from JoFotara Portal

You need to obtain your **real credentials** from the JoFotara portal:

1. **Go to JoFotara Portal**: https://jofotara.gov.jo
2. **Login** with your company account
3. **Navigate to**: Device Linking (ربط الاجهزة) screen
4. **Copy these values**:
   - **Client ID** (رقم المستخدم) - User Number
   - **Secret Key** (المفتاح السري) - Secret Key
5. **Also get**:
   - Your company's **Tax ID** (الرقم الضريبي)

## Step 3: Configure Odoo with Real Credentials

1. **Restart Odoo** (to clear cache):
   ```cmd
   net stop odoo
   net start odoo
   ```

2. **Open Odoo** in your browser

3. **Go to**: Settings → General Settings → JoFotara E-Invoicing Integration

4. **Enter your REAL credentials**:
   ```
   Enable JoFotara Integration: ✓ (checked)
   Client ID: [Your real Client ID from portal]
   Secret Key: [Your real Secret Key from portal]
   API Endpoint: https://backend-test.jofotara.gov.jo/core/invoices
   Company Tax ID: [Your real Tax ID]
   Environment: Test
   ```

5. **Click Save**

6. **Click Test Connection**

## Step 4: Test Connection

If credentials are correct, you should see:
✅ "Successfully connected to JoFotara API"

If you get an error:
- ❌ **"Invalid credentials"** → Check your Client ID and Secret Key
- ❌ **"Connection refused"** → Check your internet connection
- ❌ **"SSL error"** → Check your firewall/proxy settings

## Step 5: Test Invoice Submission

1. **Create a test invoice** in Odoo
2. **Add line items** with 16% tax
3. **Validate the invoice**
4. **Check the invoice** for:
   - JoFotara Status should update
   - Check the chatter for submission messages
   - Look for QR code on the invoice

## Important Notes

### Test vs Production Endpoints

**Test Endpoint** (for testing):
```
https://backend-test.jofotara.gov.jo/core/invoices
```

**Production Endpoint** (for live invoices):
```
https://backend.jofotara.gov.jo/core/invoices
```

⚠️ **Start with TEST endpoint!** Only switch to production when you're ready to submit real invoices.

### UBL 2.1 XML Requirements

The current implementation may be **incomplete** for ISTD requirements. You may get errors like:

- ❌ "Missing required element: ProfileID"
- ❌ "Missing required element: UUID"
- ❌ "Missing required element: TaxCurrencyCode"
- ❌ "InvoiceTypeCode missing 'name' attribute"

**If you get these errors**, you need to implement **Task 10.1.1** from the spec to add all 15 missing ISTD UBL 2.1 XML elements.

### Authentication Method

ISTD uses **header-based authentication**:
- **Client-Id** header (not Bearer token)
- **Secret-Key** header

The API client is already configured for this method.

### Invoice Format

ISTD requires:
- **UBL 2.1 XML** format (not JSON)
- **Base64 encoded** XML in JSON wrapper
- All **15 required ISTD elements** must be present

## Troubleshooting

### "Connection refused" or "Name resolution error"

**Problem**: Can't reach ISTD server

**Solutions**:
1. Check your internet connection
2. Check if ISTD server is up (try accessing https://jofotara.gov.jo in browser)
3. Check firewall/proxy settings
4. Try from a different network

### "Invalid credentials" or "Authentication failed"

**Problem**: Wrong Client ID or Secret Key

**Solutions**:
1. Double-check credentials from JoFotara portal
2. Make sure you copied them correctly (no extra spaces)
3. Verify your account is active in the portal
4. Contact ISTD support if credentials don't work

### "Invalid UBL XML" or "Missing required element"

**Problem**: XML is incomplete or incorrect

**Solutions**:
1. This is expected - current implementation is incomplete
2. You need to implement Task 10.1.1 to add missing ISTD elements
3. See the spec: `.kiro/specs/jofotara-odoo-integration/tasks.md`
4. Implement all 15 required ISTD UBL 2.1 XML elements

## Next Steps

1. ✅ Connect to real ISTD API (this guide)
2. ✅ Test connection with real credentials
3. ⏳ Implement Task 10.1.1 (add missing UBL 2.1 XML elements)
4. ⏳ Test invoice submission
5. ⏳ Switch to production endpoint when ready

## Files Updated

- **Deleted**: `mock_jofotara_api.py` (no longer needed)
- **Deleted**: `test_mock_api.py` (no longer needed)
- **Created**: `use_real_istd_endpoint.sql` (SQL to switch to real endpoint)
- **Created**: `CONNECT_TO_REAL_ISTD.md` (this guide)

## Support

If you need help:
1. Check ISTD official documentation (Arabic PDF in `docs/official_istd/`)
2. Contact ISTD support: support@jofotara.gov.jo
3. Check the spec for implementation details

---

**You're now ready to connect to the real ISTD JoFotara API!** 🚀
