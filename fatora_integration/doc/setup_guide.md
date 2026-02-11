# JoFotara E-Invoicing Setup Guide

## Prerequisites

Before installing the JoFotara integration module, ensure you have:

1. **Odoo Installation**: Odoo 16.0 or later
2. **Python Version**: Python 3.8 or later
3. **JoFotara Credentials**:
   - API Bearer Token (obtained from ISTD)
   - Company Tax ID (registered with ISTD)
4. **Network Access**: Internet connectivity to reach JoFotara API endpoints

## Installation Steps

### Step 1: Install Python Dependencies

Navigate to the module directory and install required Python packages:

```bash
cd /path/to/odoo/addons/fatora_integration
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install requests qrcode Pillow cryptography
```

### Step 2: Install the Module

1. Copy the `fatora_integration` directory to your Odoo addons path
2. Restart the Odoo server
3. Update the Apps list:
   - Go to **Apps** menu
   - Click **Update Apps List**
   - Confirm the update
4. Search for "JoFotara" in the Apps menu
5. Click **Install**

### Step 3: Configure JoFotara Settings

After installation, configure the integration:

1. Navigate to **Settings → General Settings**
2. Scroll to **JoFotara Government Integration** section
3. Fill in the required fields:

   **API Bearer Token**:
   - Enter the token provided by ISTD
   - This will be encrypted before storage
   - Keep this token confidential

   **Company Tax ID**:
   - Enter your company's tax identification number
   - Must match the ID registered with ISTD

   **Environment**:
   - Select **Test** for testing and development
   - Select **Production** for live submissions
   - Start with Test environment

   **API Endpoint**:
   - Auto-populated based on environment selection
   - Test: `https://test-api.jofotara.gov.jo/v1`
   - Production: `https://api.jofotara.gov.jo/v1`

4. Click **Save**

### Step 4: Test the Connection

Before enabling the integration:

1. Click the **Test Connection** button
2. Wait for the connection test to complete
3. Verify you see a success message
4. If the test fails:
   - Check your Bearer Token is correct
   - Verify your internet connection
   - Ensure the API endpoint is accessible
   - Contact ISTD support if issues persist

### Step 5: Enable the Integration

Once the connection test succeeds:

1. Check the **Enable JoFotara Integration** checkbox
2. Click **Save**
3. The integration is now active

## Verification

To verify the installation is working:

1. Create a test invoice:
   - Go to **Accounting → Customers → Invoices**
   - Click **Create**
   - Fill in invoice details
   - Ensure all required fields are complete

2. Validate the invoice:
   - Click **Confirm**
   - The module should automatically submit to JoFotara
   - Check the **JoFotara Status** field

3. Check the audit log:
   - Go to **Accounting → Configuration → JoFotara → Audit Logs**
   - Verify the submission was logged

## User Permissions

Assign appropriate permissions to users:

### JoFotara User
- Can view JoFotara status on invoices
- Can retry failed submissions
- Cannot modify configuration

To assign:
1. Go to **Settings → Users & Companies → Users**
2. Select a user
3. In **Access Rights** tab, enable **JoFotara User**

### JoFotara Administrator
- Full access to configuration
- Can view and manage audit logs
- Can switch environments

To assign:
1. Go to **Settings → Users & Companies → Users**
2. Select a user
3. In **Access Rights** tab, enable **JoFotara Administrator**

## Multi-Company Setup

If using multi-company:

1. Each company needs its own Tax ID configured
2. Switch to each company and configure separately:
   - Go to company switcher (top right)
   - Select company
   - Configure JoFotara settings for that company
3. Audit logs are filtered by company automatically

## Environment Switching

### From Test to Production

When ready to go live:

1. Go to **Settings → JoFotara Government Integration**
2. Change **Environment** from **Test** to **Production**
3. Confirm the environment switch warning
4. Update the **API Bearer Token** if different for production
5. Click **Test Connection** to verify production credentials
6. Click **Save**

**Important**: Test invoices cannot be submitted to production environment.

### From Production to Test

To switch back to test mode:

1. Change **Environment** to **Test**
2. Confirm the switch
3. Update credentials if needed
4. Test connection
5. Save

## Troubleshooting

### Module Not Appearing in Apps List

**Solution**:
- Ensure module is in correct addons path
- Check Odoo server logs for errors
- Verify `__manifest__.py` is valid
- Restart Odoo server
- Update Apps list

### Python Dependencies Missing

**Error**: `ModuleNotFoundError: No module named 'requests'`

**Solution**:
```bash
pip install -r requirements.txt
```

### Connection Test Fails

**Error**: "Connection timeout"

**Solution**:
- Check internet connectivity
- Verify firewall allows HTTPS traffic
- Test API endpoint in browser
- Contact network administrator

### Authentication Failed

**Error**: "Invalid Bearer Token"

**Solution**:
- Verify token is copied correctly (no extra spaces)
- Check token hasn't expired
- Confirm token is for correct environment (test/production)
- Request new token from ISTD if needed

## Next Steps

After successful setup:

1. Read the [User Guide](user_guide.md) for daily operations
2. Review [Troubleshooting Guide](troubleshooting.md) for common issues
3. Check [API Documentation](api_documentation.md) for technical details
4. Test with sample invoices in Test environment
5. Train users on the new workflow

## Support

For assistance:

- **Technical Issues**: Contact your Odoo implementation partner
- **API Issues**: Contact ISTD JoFotara support
- **Module Documentation**: See `doc/` directory

## Compliance Note

This integration helps comply with Jordan's e-invoicing mandate effective **April 1, 2025**. Ensure your integration is tested and operational before this date to avoid compliance issues.
