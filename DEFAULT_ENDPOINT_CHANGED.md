# ✅ Default Endpoint Changed to Localhost

## What Changed

I've updated the default API endpoints in `fatora_integration/models/res_config_settings.py`:

### Before:
```python
JOFOTARA_TEST_ENDPOINT = 'https://backend-test.jofotara.gov.jo/core/invoices'
JOFOTARA_PRODUCTION_ENDPOINT = 'https://backend.jofotara.gov.jo/core/invoices'
```

### After:
```python
JOFOTARA_TEST_ENDPOINT = 'http://localhost:5000/core/invoices'
JOFOTARA_PRODUCTION_ENDPOINT = 'http://localhost:5000/core/invoices'
```

## Why This Helps

1. **No more automatic reversion** - Odoo won't automatically switch back to the real ISTD server
2. **Localhost by default** - Both test and production environments now default to your mock server
3. **Easier testing** - No need to manually change the endpoint every time

## What This Means

- When you select "Test" environment → Uses `http://localhost:5000/core/invoices`
- When you select "Production" environment → Uses `http://localhost:5000/core/invoices`
- You can still manually override by entering a different endpoint

## Next Steps

### 1. Restart Odoo (Important!)

The changes won't take effect until you restart:

```cmd
net stop odoo-server-19.0
net start odoo-server-19.0
```

Or upgrade the module:
- Go to **Apps**
- Search "fatora"
- Click **Upgrade**

### 2. Clear Current Configuration (Optional)

To force Odoo to use the new defaults:

```sql
DELETE FROM ir_config_parameter 
WHERE key = 'fatora_integration.api_endpoint';
```

Then restart Odoo. It will automatically use the new default.

### 3. Verify in Odoo

After restarting:
1. Go to **Settings → Accounting → JoFotara Integration**
2. Check the **API Endpoint** field
3. It should show: `http://localhost:5000/core/invoices`

### 4. Test Connection

1. Make sure mock server is running: `python mock_jofotara_api.py`
2. Click **Test Connection** in Odoo
3. Should see: ✅ Success!

## When You Want to Use Real ISTD Server

When you're ready to connect to the real ISTD server, just change the endpoint manually:

**For Test Environment:**
```
https://backend-test.jofotara.gov.jo/core/invoices
```

**For Production Environment:**
```
https://backend.jofotara.gov.jo/core/invoices
```

And update your credentials to the real ones from the "ربط الاجهزة" (Device Linking) screen.

## Summary

✅ **Default endpoints changed to localhost**
✅ **No more automatic reversion to ISTD servers**
✅ **Easier testing with mock server**
✅ **Can still manually override when needed**

**Action Required**: Restart Odoo or upgrade the module for changes to take effect!
