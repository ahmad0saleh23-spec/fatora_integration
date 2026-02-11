# ⚠️ UPGRADE MODULE TO SEE CHANGES

## Why You Still See the Old Text

The XML view file has been updated, but Odoo is still showing the **cached version** from the database. XML views are stored in the database and only reload when you upgrade the module.

## Solution: Upgrade the Module

### Method 1: Python Script (Easiest)

Run this script:

```bash
python upgrade_module.py
```

It will:
1. Connect to Odoo
2. Find the fatora_integration module
3. Upgrade it (reloads all XML views)
4. Confirm success

### Method 2: Odoo UI (Manual)

1. Open Odoo in your browser
2. Go to **Apps** menu (top menu bar)
3. Click the **X** to remove the "Apps" filter
4. In the search box, type: **fatora**
5. You'll see "JoFotara E-Invoicing Integration" module
6. Click on it
7. Click the **Upgrade** button
8. Wait for the upgrade to complete
9. Refresh your browser (Ctrl+F5)

### Method 3: Command Line (Odoo CLI)

Stop Odoo and run:

```bash
cd "C:\Program Files\Odoo 19.0.20260129\server"
python odoo-bin -c odoo.conf -d areeb -u fatora_integration --stop-after-init
```

Then start Odoo again.

### Method 4: Delete View from Database (Force Reload)

Run this SQL to force Odoo to reload the view:

```sql
DELETE FROM ir_ui_view 
WHERE name = 'res.config.settings.view.form.inherit.jofotara';
```

Then restart Odoo. It will recreate the view from the XML file.

## After Upgrading

1. **Refresh your browser** (Ctrl+F5 or Ctrl+Shift+R)
2. Go to **Settings → Accounting → JoFotara Integration**
3. Look at the **API Endpoint** field

### You Should See:

**Before (old cached version):**
```
API Endpoint
Official ISTD API endpoint (https://backend.jofotara.gov.jo/core/invoices/)
[https://backend.jofotara.gov.jo/core/invoices/]
```

**After (updated version):**
```
API Endpoint
API endpoint for testing (default: http://localhost:5000/core/invoices)
[http://localhost:5000/core/invoices]
```

## Verify the File Was Updated

Check the actual file to confirm it was updated:

```bash
cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\views"
type res_config_settings_views.xml | findstr "localhost"
```

You should see:
```xml
API endpoint for testing (default: http://localhost:5000/core/invoices)
<field name="jofotara_api_endpoint" placeholder="http://localhost:5000/core/invoices"/>
```

## Troubleshooting

### Still seeing old text after upgrade?

1. **Clear browser cache completely**:
   - Chrome: Ctrl+Shift+Delete → Clear all
   - Firefox: Ctrl+Shift+Delete → Clear all
   - Edge: Ctrl+Shift+Delete → Clear all

2. **Try incognito/private mode**:
   - Open Odoo in incognito window
   - Check if you see the new text

3. **Check if file was actually updated**:
   ```bash
   cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\views"
   type res_config_settings_views.xml
   ```
   Search for "localhost" - it should be there!

4. **Force view reload with SQL**:
   ```sql
   -- Delete the view
   DELETE FROM ir_ui_view 
   WHERE name = 'res.config.settings.view.form.inherit.jofotara';
   
   -- Restart Odoo to recreate it
   ```

### Module upgrade fails?

If the upgrade button doesn't work:

1. Check Odoo logs for errors
2. Try restarting Odoo first, then upgrade
3. Use Method 3 (command line upgrade)
4. Use Method 4 (delete view from database)

## Summary

| Action | Result |
|--------|--------|
| File updated | ✅ Done |
| Odoo database | ❌ Still has old cached view |
| **Solution** | **Upgrade module to reload views** |

**Bottom line**: The file is correct, but Odoo needs to reload it from the file into the database. Upgrade the module!

---

**Recommended**: Use Method 1 (Python script) - it's the easiest! 🚀
