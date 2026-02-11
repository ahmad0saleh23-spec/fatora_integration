# ⚠️ RESTART ODOO TO APPLY CHANGES

## The Problem

You're still getting: `Validation Error: API Endpoint must use HTTPS protocol for security.`

**Why?** Odoo is running the **old cached Python code**. The file has been updated, but Odoo hasn't reloaded it yet.

## The Solution: Restart Odoo

### Method 1: Restart Odoo Service (Windows)

Open Command Prompt **as Administrator** and run:

```cmd
REM Stop Odoo
net stop odoo-server-19.0

REM Wait a few seconds
timeout /t 5

REM Start Odoo
net start odoo-server-19.0
```

### Method 2: Restart from Services

1. Press `Win + R`
2. Type `services.msc` and press Enter
3. Find "Odoo Server 19.0" in the list
4. Right-click → **Restart**

### Method 3: Upgrade Module (No Restart Needed)

If you can't restart Odoo:

1. Open Odoo in browser
2. Go to **Apps** menu
3. Remove the "Apps" filter (click the X)
4. Search for "fatora" or "JoFotara"
5. Click on the module
6. Click **Upgrade** button
7. Wait for upgrade to complete

This reloads the Python code without restarting Odoo.

### Method 4: Database Direct Update (Bypass Validation)

If nothing else works, update the database directly:

1. Connect to your PostgreSQL database
2. Run this SQL:

```sql
UPDATE ir_config_parameter 
SET value = 'http://localhost:5000/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

UPDATE ir_config_parameter 
SET value = 'test_client_id_12345'
WHERE key = 'fatora_integration.client_id';

UPDATE ir_config_parameter 
SET value = 'test_secret_key_67890'
WHERE key = 'fatora_integration.client_secret';

UPDATE ir_config_parameter 
SET value = '1234567890'
WHERE key = 'fatora_integration.company_tax_id';

UPDATE ir_config_parameter 
SET value = 'True'
WHERE key = 'fatora_integration.enabled';
```

This bypasses the validation completely.

## After Restart

1. Go to **Settings → Accounting → JoFotara Integration**
2. Try entering: `http://localhost:5000/core/invoices`
3. Click **Save**

It should now accept the HTTP localhost URL! ✅

## Verify the Fix

The updated code now allows:
- ✅ `http://localhost:5000/...`
- ✅ `http://127.0.0.1:5000/...`
- ✅ `http://192.168.x.x:5000/...`
- ✅ `https://backend.jofotara.gov.jo/...`

But blocks:
- ❌ `http://backend.jofotara.gov.jo/...` (security)

## Still Not Working?

If you still get the error after restarting:

1. **Check the file location**: Make sure you updated the file in the correct location:
   ```
   C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\models\res_config_settings.py
   ```

2. **Check file permissions**: Make sure the file is not read-only

3. **Clear Python cache**: Delete `__pycache__` folders:
   ```cmd
   cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\models"
   rmdir /s /q __pycache__
   ```

4. **Use Method 4**: Update database directly to bypass validation

## Quick Test

After restarting, test with this Python script:

```python
import xmlrpc.client

url = 'http://localhost:8069'
db = 'areeb'
username = 'ahmad0saleh23@gmail.com'
password = 'your_password'

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Try to update the endpoint
models.execute_kw(db, uid, password, 'ir.config_parameter', 'set_param', 
    ['fatora_integration.api_endpoint', 'http://localhost:5000/core/invoices'])

print("✅ Endpoint updated successfully!")
```

---

**Bottom line**: The code is fixed, but Odoo needs to reload it. Restart Odoo or upgrade the module!
