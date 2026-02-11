# How to Clear Odoo Cache

## Quick Method (Easiest)

### 1. Run the Cache Clear Script

Right-click `clear_odoo_cache.cmd` → **Run as Administrator**

This will:
- Stop Odoo
- Delete all Python cache files
- Restart Odoo
- Tell you what to do next

### 2. Clear Browser Cache

Press `Ctrl + Shift + Delete`, select "All time", clear cache

### 3. Hard Refresh

Go to Odoo and press `Ctrl + F5`

---

## Manual Methods

### Method 1: Clear Browser Cache Only

**Chrome / Edge:**
1. `Ctrl + Shift + Delete`
2. Select "All time"
3. Check "Cached images and files"
4. Click "Clear data"
5. Go to Odoo, press `Ctrl + F5`

**Firefox:**
1. `Ctrl + Shift + Delete`
2. Select "Everything"
3. Check "Cache"
4. Click "Clear Now"
5. Go to Odoo, press `Ctrl + F5`

---

### Method 2: Clear Odoo Assets Cache

**Through Odoo UI:**
1. Go to **Settings**
2. Scroll to bottom, click "Activate the developer mode"
3. Go to **Settings → Technical → Database Structure → Views**
4. Click **⚙️ Action** → **Clear Assets Cache**
5. Refresh browser (`Ctrl + F5`)

**Through URL:**
- Visit: `http://localhost:8069/web/webclient/locale/en_US`
- This forces asset regeneration
- Then go back to normal Odoo URL

---

### Method 3: Delete Python Cache Files

Open Command Prompt **as Administrator**:

```cmd
cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration"

REM Delete __pycache__ folders
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

REM Delete .pyc files
del /s /q *.pyc
```

Then restart Odoo:
```cmd
net stop odoo-server-19.0
net start odoo-server-19.0
```

---

### Method 4: Clear Database View Cache

Run this SQL in PostgreSQL:

```sql
-- Clear JoFotara views
DELETE FROM ir_ui_view 
WHERE name LIKE '%jofotara%';

-- Clear assets
DELETE FROM ir_attachment 
WHERE name LIKE 'web.assets%';

-- Clear QWeb cache
TRUNCATE TABLE ir_qweb;
```

Then restart Odoo.

---

### Method 5: Nuclear Option (Complete Reset)

**Warning**: This clears EVERYTHING

```sql
-- Backup first!
-- Then run:

DELETE FROM ir_ui_view WHERE name LIKE '%jofotara%';
DELETE FROM ir_attachment WHERE name LIKE 'web.assets%';
TRUNCATE TABLE ir_qweb;
DELETE FROM ir_config_parameter WHERE key LIKE 'fatora_integration%';
```

Then:
1. Delete Python cache (Method 3)
2. Restart Odoo
3. Upgrade module
4. Reconfigure settings

---

## After Clearing Cache

### 1. Verify Files Were Updated

Check the actual file:

```cmd
cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\views"
type res_config_settings_views.xml | findstr "localhost"
```

Should show:
```xml
API endpoint for testing (default: http://localhost:5000/core/invoices)
```

### 2. Upgrade Module

Either:
- Run `python upgrade_module.py`
- Or go to Apps → Search "fatora" → Upgrade

### 3. Check in Odoo

1. Clear browser cache
2. Go to Settings → Accounting → JoFotara Integration
3. Look at API Endpoint field

Should see:
```
API Endpoint
API endpoint for testing (default: http://localhost:5000/core/invoices)
[http://localhost:5000/core/invoices]
```

---

## Troubleshooting

### Still seeing old text?

Try in this order:

1. ✅ **Clear browser cache** (Ctrl+Shift+Delete)
2. ✅ **Hard refresh** (Ctrl+F5)
3. ✅ **Try incognito mode** (Ctrl+Shift+N)
4. ✅ **Clear Python cache** (Method 3)
5. ✅ **Restart Odoo**
6. ✅ **Upgrade module** (`python upgrade_module.py`)
7. ✅ **Clear database cache** (Method 4)
8. ✅ **Check file was actually updated** (verify command above)

### File not updated?

Make sure you're editing the correct file:
```
C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration\views\res_config_settings_views.xml
```

Not some other location!

---

## Summary

| Cache Type | How to Clear | When to Use |
|------------|--------------|-------------|
| Browser Cache | Ctrl+Shift+Delete | Always first |
| Odoo Assets | Developer mode → Clear Assets | After browser cache |
| Python Cache | Delete __pycache__ | After code changes |
| Database Views | SQL DELETE | When views don't update |
| Complete Reset | All of the above | Last resort |

**Recommended Order:**
1. Clear browser cache
2. Hard refresh (Ctrl+F5)
3. If still not working → Run `clear_odoo_cache.cmd`
4. If still not working → Upgrade module
5. If still not working → Clear database cache

---

## Files Created

1. ✅ `clear_odoo_cache.cmd` - Automated cache clearing script
2. ✅ `CLEAR_CACHE_GUIDE.md` - This guide

**Easiest**: Right-click `clear_odoo_cache.cmd` → Run as Administrator! 🚀
