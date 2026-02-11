@echo off
REM Clear Odoo Cache - Complete Script
REM Run this as Administrator

echo ================================================================================
echo Clearing Odoo Cache
echo ================================================================================

echo.
echo 1. Stopping Odoo service...
net stop odoo-server-19.0

echo.
echo 2. Deleting Python cache files...
cd "C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration"
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul

echo.
echo 3. Waiting 5 seconds...
timeout /t 5 /nobreak

echo.
echo 4. Starting Odoo service...
net start odoo-server-19.0

echo.
echo ================================================================================
echo Cache cleared! Now do the following:
echo ================================================================================
echo 1. Clear your browser cache (Ctrl+Shift+Delete)
echo 2. Go to Odoo and press Ctrl+F5 (hard refresh)
echo 3. Go to Settings - Accounting - JoFotara Integration
echo 4. You should see the updated text!
echo.
pause
