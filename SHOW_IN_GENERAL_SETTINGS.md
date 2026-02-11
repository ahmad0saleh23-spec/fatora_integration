# How to Show JoFotara Settings in General Settings

## Current Status

The JoFotara settings are **already configured** to appear in **Settings → General Settings** (not under Accounting). However, you need to upgrade the module for the changes to take effect.

## Steps to Make Settings Visible

### Step 1: Upgrade the Module

**Option A: Using Python Script (Recommended)**

Run this command:
```cmd
python upgrade_module.py
```

**Option B: Using Odoo UI**

1. Go to **Apps** (top menu)
2. Remove the "Apps" filter (click the X on the search filter)
3. Search for "fatora" or "JoFotara"
4. Click the **Upgrade** button on the module

### Step 2: Restart Odoo Service

After upgrading, restart Odoo:

1. Open **Services** (Windows key + R, type `services.msc`)
2. Find **Odoo** service
3. Right-click → **Restart**

Or use command line:
```cmd
net stop odoo
net start odoo
```

### Step 3: Clear Browser Cache

1. Press **Ctrl + Shift + Delete**
2. Select "Cached images and files"
3. Click "Clear data"
4. Close and reopen your browser

### Step 4: Access Settings

1. Go to **Settings** (top menu)
2. Scroll down to find **JoFotara E-Invoicing Integration** section
3. You should see all the configuration fields:
   - Enable JoFotara Integration (checkbox)
   - Client ID
   - Secret Key
   - API Endpoint
   - Company Tax ID
   - Connection Status
   - Test Connection button

## Where Settings Appear

The settings will appear in the **General Settings** page as a separate section called:

**"JoFotara E-Invoicing Integration"**

It will be at the bottom of the settings page, after all other app settings.

## Configuration for Mock Server

Once visible, configure these values:

```
Enable JoFotara Integration: ✓ (checked)
Client ID: test_client_id_12345
Secret Key: test_secret_key_67890
API Endpoint: http://localhost:5000/core/invoices
Company Tax ID: 1234567890
```

Then click **Save** and **Test Connection**.

## Troubleshooting

### Settings Still Not Visible

If settings don't appear after upgrading:

1. **Check module is installed**:
   - Go to Apps
   - Search "fatora"
   - Should show "Installed"

2. **Check view is active**:
   - Go to Settings → Technical → User Interface → Views
   - Search for "jofotara"
   - Should see: `res.config.settings.view.form.inherit.jofotara`

3. **Force view reload**:
   - Add `?debug=1` to your Odoo URL
   - Go to Settings
   - Press Ctrl + F5 (hard refresh)

### Settings Appear But Can't Save

If you get validation errors:
1. Make sure all required fields are filled
2. Make sure API endpoint starts with `http://` or `https://`
3. Check Odoo logs for detailed error messages

## Quick Test

After configuration:

1. Start mock server: `python mock_jofotara_api.py`
2. Go to Settings → General Settings → JoFotara E-Invoicing Integration
3. Click **Test Connection**
4. Should see: ✅ "Successfully connected to JoFotara API"

## Files Involved

- **View Definition**: `fatora_integration/views/res_config_settings_views.xml`
- **Model**: `fatora_integration/models/res_config_settings.py`
- **Upgrade Script**: `upgrade_module.py`

The view is already configured correctly - you just need to upgrade the module!
