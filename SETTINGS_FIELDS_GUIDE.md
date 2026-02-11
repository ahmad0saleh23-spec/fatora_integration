# JoFotara Settings - Complete Field Guide

**Updated:** February 9, 2026  
**Module Location:** `C:\Program Files\Odoo 19.0.20260129\server\custom_addons\fatora_integration`

---

## 📋 All Available Fields in Settings

When you go to **Settings → Accounting → JoFotara E-Invoicing Integration**, you will now see these sections:

---

### 1. Master Control

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Enable JoFatora Integration** | Checkbox | No | Master toggle to enable/disable the entire integration |

---

### 2. Environment Configuration

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Environment** | Radio (Test/Production) | Yes | Select Test for sandbox or Production for live |
| **API Endpoint** | Text | Auto-filled | Base URL for JoFotara API (auto-filled based on environment) |

**Default Values:**
- Test: `https://api-test.jofotara.gov.jo/v1`
- Production: `https://api.jofotara.gov.jo/v1`

---

### 3. Company Information

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Company Tax ID** | Text | Yes | Your company's tax identification number registered with ISTD |
| **Branch Code** | Text | No | Branch code for multi-branch companies (leave empty if single branch) |
| **Company Registration Number** | Text | No | Company registration number with ISTD (optional) |

**Examples:**
- Company Tax ID: `1234567890`
- Branch Code: `BR001`, `AMMAN-01`, `AQABA-02`
- Registration Number: `REG123456`

---

### 4. Authentication Configuration

#### Authentication Mode Selection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Authentication Mode** | Radio (OAuth/Bearer) | Yes | Select OAuth for production or Bearer Token for testing |

---

#### 4A. OAuth Mode (Recommended for Production)

When you select **OAuth (Client ID/Secret)**, these fields appear:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Client ID** | Text | Yes (OAuth) | Client ID provided by ISTD for OAuth authentication |
| **Client Secret** | Password | Yes (OAuth) | Client Secret provided by ISTD (stored encrypted) |
| **Access Token** | Text (readonly) | Auto-generated | OAuth access token (generated and refreshed automatically) |
| **Token Expiry** | DateTime (readonly) | Auto-generated | When the current access token expires |
| **Generate Access Token** | Button | - | Manually generate OAuth access token |

**How OAuth Works:**
1. Enter your Client ID and Secret (provided by ISTD)
2. Click "Generate Access Token" button
3. Token is generated and stored automatically
4. Token refreshes automatically before expiry
5. No manual token management needed

**Example:**
- Client ID: `client_abc123xyz`
- Client Secret: `secret_def456uvw`
- Access Token: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` (auto-generated)
- Token Expiry: `2026-02-09 15:30:00` (auto-generated)

---

#### 4B. Bearer Token Mode (Legacy - Testing Only)

When you select **Direct Bearer Token (Legacy)**, this field appears:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **API Bearer Token** | Password | Yes (Bearer) | Direct Bearer token for API authentication (stored encrypted) |

**Example:**
- API Bearer Token: `Bearer_abc123xyz456def789`

---

### 5. Advanced Options

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Enable Payload Signing** | Checkbox | No | Sign invoice payloads with digital certificate (optional but recommended) |
| **Digital Certificate** | File Upload | No | Upload your digital certificate file (.pfx or .p12) - only visible if signing enabled |
| **Certificate Password** | Password | No | Password for the digital certificate - only visible if signing enabled |
| **Enable Offline Queue** | Checkbox | No | Queue invoices when offline and submit when connection restored (recommended for POS) |
| **Auto-Retry Interval** | Number | No | Automatically retry failed submissions every X minutes (0 to disable) |

**Default Values:**
- Enable Payload Signing: `False`
- Enable Offline Queue: `True`
- Auto-Retry Interval: `30` minutes

---

### 6. Connection Test

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Connection Status** | Text (readonly) | Display only | Current connection status to JoFatora API |
| **Test Connection** | Button | - | Test the connection with your current configuration |

**Connection Status Values:**
- `Disabled` - Integration is disabled
- `Not Configured` - Missing required fields
- `Not Configured (OAuth credentials missing)` - OAuth mode but no Client ID/Secret
- `Ready` - Configuration complete, ready to use
- `Ready (token not generated yet)` - OAuth configured but token not generated
- `Token Expired (will auto-refresh)` - Token expired but will refresh automatically
- `Connected` - Connection test successful
- `Error: [message]` - Connection test failed with error details

---

## 🎯 Quick Setup Guide

### For Production (OAuth Mode)

1. **Enable Integration:**
   - ✅ Check "Enable JoFatora Integration"

2. **Set Environment:**
   - Select: **Production**
   - API Endpoint: (auto-filled)

3. **Enter Company Info:**
   - Company Tax ID: `[Your Tax ID]`
   - Branch Code: `[Your Branch]` (if multi-branch)
   - Registration Number: `[Optional]`

4. **Configure OAuth:**
   - Authentication Mode: **OAuth (Client ID/Secret)**
   - Client ID: `[From ISTD]`
   - Client Secret: `[From ISTD]`
   - Click **"Generate Access Token"**
   - Verify Access Token and Expiry are filled

5. **Test Connection:**
   - Click **"Test Connection"**
   - Verify status shows "Connected"

6. **Save:**
   - Click **"Save"** button

---

### For Testing (Bearer Token Mode)

1. **Enable Integration:**
   - ✅ Check "Enable JoFatora Integration"

2. **Set Environment:**
   - Select: **Test**
   - API Endpoint: (auto-filled)

3. **Enter Company Info:**
   - Company Tax ID: `[Your Tax ID]`

4. **Configure Bearer Token:**
   - Authentication Mode: **Direct Bearer Token (Legacy)**
   - API Bearer Token: `[Your Token]`

5. **Test Connection:**
   - Click **"Test Connection"**
   - Verify status shows "Connected"

6. **Save:**
   - Click **"Save"** button

---

## 🔍 Field Visibility Rules

### Always Visible (when integration enabled):
- Environment
- API Endpoint
- Company Tax ID
- Branch Code
- Company Registration Number
- Authentication Mode
- Connection Status
- Test Connection button

### Visible Only in OAuth Mode:
- Client ID
- Client Secret
- Access Token (readonly)
- Token Expiry (readonly)
- Generate Access Token button

### Visible Only in Bearer Token Mode:
- API Bearer Token

### Visible Only When Signing Enabled:
- Digital Certificate
- Certificate Password

---

## 📊 Field Count Summary

**Total Fields Available:** 18 fields

**Breakdown:**
- Master Control: 1 field
- Environment: 2 fields
- Company Info: 3 fields
- Authentication (OAuth): 6 fields
- Authentication (Bearer): 1 field
- Advanced Options: 5 fields
- Connection Test: 2 fields (1 readonly + 1 button)

**Buttons:** 2 buttons
- Generate Access Token (OAuth mode only)
- Test Connection (always visible)

---

## 🎨 Visual Layout

```
┌─────────────────────────────────────────────────────────┐
│ JoFatora E-Invoicing Integration                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│ [✓] Enable JoFatora Integration                         │
│                                                          │
│ ┌─ Environment ─────────────────────────────────────┐  │
│ │ Environment:        ○ Test  ● Production          │  │
│ │ API Endpoint:       https://api.jofotara.gov.jo/v1│  │
│ └───────────────────────────────────────────────────┘  │
│                                                          │
│ ┌─ Company Information ─────────────────────────────┐  │
│ │ Company Tax ID:     [1234567890]                  │  │
│ │ Branch Code:        [BR001]                       │  │
│ │ Registration #:     [REG123456]                   │  │
│ └───────────────────────────────────────────────────┘  │
│                                                          │
│ ┌─ Authentication Configuration ────────────────────┐  │
│ │ Auth Mode:          ● OAuth  ○ Bearer Token       │  │
│ │                                                    │  │
│ │ ┌─ OAuth Configuration ──────────────────────┐   │  │
│ │ │ Client ID:        [your-client-id]         │   │  │
│ │ │ Client Secret:    [••••••••••••••]         │   │  │
│ │ │ Access Token:     [eyJhbG...] (readonly)   │   │  │
│ │ │ Token Expiry:     2026-02-09 15:30 (ro)    │   │  │
│ │ │ [Generate Access Token]                    │   │  │
│ │ └────────────────────────────────────────────┘   │  │
│ └───────────────────────────────────────────────────┘  │
│                                                          │
│ ┌─ Advanced Options ────────────────────────────────┐  │
│ │ [✓] Enable Payload Signing                        │  │
│ │ Certificate File:   [Upload]                      │  │
│ │ Cert Password:      [••••••••]                    │  │
│ │ [✓] Enable Offline Queue                          │  │
│ │ Auto-Retry:         [30] minutes                  │  │
│ └───────────────────────────────────────────────────┘  │
│                                                          │
│ ┌─ Connection Test ─────────────────────────────────┐  │
│ │ Connection Status:  Connected                     │  │
│ │ [Test Connection]                                 │  │
│ └───────────────────────────────────────────────────┘  │
│                                                          │
│                                    [Save]  [Discard]    │
└─────────────────────────────────────────────────────────┘
```

---

## ✅ What Changed

### Before (Old Version):
- Only 5 visible fields:
  - API Endpoint
  - Company Tax ID
  - API Bearer Token
  - Connection Status
  - Test Connection button

### After (New Version):
- **18 fields** organized in 6 sections:
  - Master control
  - Environment configuration
  - Company information (3 fields)
  - Authentication (OAuth: 6 fields, Bearer: 1 field)
  - Advanced options (5 fields)
  - Connection test

### Key Improvements:
1. ✅ OAuth authentication fully visible and functional
2. ✅ Branch code support for multi-branch companies
3. ✅ Company registration number field
4. ✅ Digital certificate upload for payload signing
5. ✅ Offline queue configuration
6. ✅ Auto-retry interval setting
7. ✅ Clear separation between OAuth and Bearer Token modes
8. ✅ Helpful descriptions for each field
9. ✅ Visual alerts for Test mode and Legacy mode
10. ✅ Generate Token button for OAuth

---

## 🚀 Next Steps

1. **Restart Odoo:**
   ```powershell
   Restart-Service odoo-server-19.0
   ```

2. **Upgrade Module:**
   - Apps → Remove "Apps" filter
   - Search "JoFotara"
   - Click "Upgrade"

3. **Configure Settings:**
   - Settings → Accounting
   - Scroll to "JoFotara E-Invoicing Integration"
   - Fill in all required fields
   - Click "Save"

4. **Test:**
   - Click "Test Connection"
   - Verify "Connected" status
   - Create and post a test invoice
   - Verify automatic submission

---

## 📞 Troubleshooting

### "OAuth Not Configured (OAuth credentials missing)"

**Solution:**
1. Make sure Authentication Mode is set to "OAuth"
2. Enter Client ID
3. Enter Client Secret
4. Click "Generate Access Token"
5. Save settings

### Fields Not Showing

**Solution:**
1. Make sure "Enable JoFatora Integration" is checked
2. Refresh the page (F5)
3. Clear browser cache
4. Restart Odoo service

### OAuth Section Not Visible

**Solution:**
1. Check that Authentication Mode is set to "OAuth (Client ID/Secret)"
2. The OAuth fields only show when OAuth mode is selected
3. If using Bearer Token mode, switch to OAuth mode to see OAuth fields

---

## 📝 Summary

Your boss now has **18 comprehensive fields** to configure the JoFotara integration, organized in clear sections with helpful descriptions. The OAuth configuration is fully visible and functional, with automatic token generation and refresh capabilities.

All fields are properly labeled, have placeholder text, and include helpful descriptions to guide configuration.
