# Apply Real ISTD Endpoint Fix

## What Was Changed

✅ **Updated UI placeholder**: Changed from `http://localhost:5000/core/invoices` to `https://backend.jofotara.gov.jo/core/invoices`

✅ **Updated default endpoints**: Changed from localhost to official ISTD endpoints:
- Test: `https://backend-test.jofotara.gov.jo/core/invoices`
- Production: `https://backend.jofotara.gov.jo/core/invoices`

✅ **Updated help text**: Now shows "Official ISTD API endpoint"

## Steps to Apply Changes

### Step 1: Update Database Endpoint

Run this SQL:
```sql
UPDATE ir_config_parameter 
SET value = 'https://backend-test.jofotara.gov.jo/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';
```

Or use the SQL file:
```cmd
psql -U odoo -d areeb -f switch_to_real_istd.sql
```

### Step 2: Upgrade Module

Run this to reload the XML views:
```cmd
python upgrade_module.py
```

Enter your Odoo password when prompted.

### Step 3: Restart Odoo

```cmd
net stop odoo
net start odoo
```

### Step 4: Clear Browser Cache

1. Press **Ctrl + Shift + Delete**
2. Clear cached files
3. Close and reopen browser

### Step 5: Verify in Odoo

1. Go to **Settings → General Settings**
2. Scroll to **JoFotara E-Invoicing Integration**
3. Check the **API Endpoint** field
4. Placeholder should now show: `https://backend.jofotara.gov.jo/core/invoices`
5. Help text should say: "Official ISTD API endpoint"

## Configure with Real Credentials

Now enter your **real credentials** from JoFotara portal:

```
Enable JoFotara Integration: ✓
Client ID: [Your real Client ID from portal]
Secret Key: [Your real Secret Key from portal]
API Endpoint: https://backend-test.jofotara.gov.jo/core/invoices
Company Tax ID: [Your real Tax ID]
Environment: Test
```

Click **Save** and **Test Connection**.

## Files Changed

- `fatora_integration/views/res_config_settings_views.xml` - Updated UI text and placeholder
- `fatora_integration/models/res_config_settings.py` - Updated default endpoints
- `switch_to_real_istd.sql` - SQL to update database

## Quick Commands

```cmd
# 1. Update database
psql -U odoo -d areeb -f switch_to_real_istd.sql

# 2. Upgrade module
python upgrade_module.py

# 3. Restart Odoo
net stop odoo
net start odoo
```

Done! The UI will now show the real ISTD endpoint instead of localhost.
