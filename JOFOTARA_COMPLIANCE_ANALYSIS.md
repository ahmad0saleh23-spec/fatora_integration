# JoFotara Integration - Official Requirements Compliance Analysis

**Date:** February 9, 2026  
**Module:** fatora_integration  
**Official Requirements Source:** Jordan National E-Invoicing / ISTD Integration Guide

---

## Executive Summary

Your `fatora_integration` module has been analyzed against the official Jordan ISTD JoFotara requirements. The module demonstrates **strong compliance** with most requirements, but there are **critical gaps** in authentication and security that need to be addressed for production deployment.

**Overall Compliance:** ~75%

### Critical Findings

✅ **Strengths:**
- Complete invoice data mapping (Seller, Customer, Invoice, Lines)
- QR code handling and storage
- Error handling and retry mechanism
- Audit logging and compliance archival
- Batch submission support
- Multi-environment support (Sandbox/Production)

❌ **Critical Gaps:**
- **Authentication:** Uses Bearer Token only (missing Client ID/Secret OAuth flow)
- **Token Refresh:** No automatic token refresh mechanism
- **Digital Certificate:** No payload signing implementation
- **Branch Code:** No multi-branch support
- **POS Offline Queue:** No offline queueing mechanism

⚠️ **Partial Implementation:**
- Invoice types support (needs verification for all 4 types)
- Status field mapping (needs alignment with official statuses)

---

## Detailed Compliance Matrix

### 1️⃣ Odoo Modules Involved

| Requirement | Status | Implementation |
|------------|--------|----------------|
| Accounting / Invoicing | ✅ Complete | `account.move` extension implemented |
| Sales | ✅ Complete | Integrated via invoice workflow |
| POS | ⚠️ Partial | POS → Invoice flow works, but no offline queue |
| Contacts | ✅ Complete | `res.partner` used for customer data |
| Custom Integration Module | ✅ Complete | `fatora_integration` module created |

**Notes:**
- Module correctly integrates with Odoo accounting
- POS integration follows correct flow: POS Order → Invoice → JoFotara
- **Missing:** Offline queue for POS when internet is unavailable

---

### 2️⃣ Data Mapping (Odoo → JoFotara)

#### Seller (Company)
| Field | Required | Status | Implementation |
|-------|----------|--------|----------------|
| Company name (EN/AR) | ✅ | ✅ Complete | `company_id.name` |
| VAT / Tax Number | ✅ | ✅ Complete | `company_tax_id` config parameter |
| Address | ✅ | ✅ Complete | `company_id.street` |
| City | ✅ | ✅ Complete | `company_id.city` |
| Country | ✅ | ✅ Complete | `company_id.country_id.code` |
| **Branch code** | ⚠️ | ❌ Missing | **Not implemented** |

**Gap:** Multi-branch support not implemented. If your company has multiple branches, you'll need to add a branch code field.

#### Customer
| Field | Required | Status | Implementation |
|-------|----------|--------|----------------|
| Name | ✅ | ✅ Complete | `partner_id.name` |
| Tax number (B2B) | ✅ B2B only | ✅ Complete | `partner_id.vat` |
| Type (B2B/B2C/B2G) | ✅ | ✅ Complete | `_get_jofotara_invoice_type()` |
| Address | ✅ B2B/B2G | ✅ Complete | `partner_id.street` |
| City | ✅ B2B/B2G | ✅ Complete | `partner_id.city` |
| Country | ✅ | ✅ Complete | `partner_id.country_id.code` |

**Status:** ✅ Fully compliant

#### Invoice
| Field | Required | Status | Implementation |
|-------|----------|--------|----------------|
| Invoice number | ✅ | ✅ Complete | `name` |
| Invoice date & time | ✅ | ✅ Complete | `invoice_date` |
| Invoice type | ✅ | ⚠️ Partial | See invoice types section below |
| Currency | ✅ | ✅ Complete | `currency_id.name` |
| Totals | ✅ | ✅ Complete | `amount_total`, `amount_untaxed` |
| VAT totals | ✅ | ✅ Complete | `amount_tax` |

#### Invoice Lines
| Field | Required | Status | Implementation |
|-------|----------|--------|----------------|
| Product name | ✅ | ✅ Complete | `line.name` or `product_id.name` |
| Quantity | ✅ | ✅ Complete | `line.quantity` |
| Unit price | ✅ | ✅ Complete | `line.price_unit` |
| VAT rate | ✅ | ✅ Complete | `tax_ids[0].amount` |
| VAT amount | ✅ | ✅ Complete | Calculated from `price_total - price_subtotal` |
| Line total | ✅ | ✅ Complete | `line.price_total` |

**Status:** ✅ Fully compliant

---

### 3️⃣ Integration Flow (Accounting Invoices)

| Step | Required | Status | Implementation |
|------|----------|--------|----------------|
| User posts invoice in Odoo | ✅ | ✅ Complete | Standard Odoo workflow |
| Odoo triggers post() override | ✅ | ✅ Complete | `action_post()` override |
| Invoice JSON is built | ✅ | ✅ Complete | `_prepare_jofotara_payload()` |
| Invoice sent to JoFotara API | ✅ | ✅ Complete | `JoFotaraAPIClient.submit_invoice()` |
| API response received (UUID, Status, QR) | ✅ | ✅ Complete | Response handling in `submit_to_jofotara()` |
| UUID & status saved on invoice | ✅ | ✅ Complete | `jofotara_istd_reference`, `jofotara_status` |
| Invoice PDF updated with QR code | ✅ | ✅ Complete | `jofotara_qr_code` field |
| Rejected invoices marked | ✅ | ✅ Complete | Status set to 'failed' with error message |

**Status:** ✅ Fully compliant

---

### 4️⃣ POS Integration Flow

| Step | Required | Status | Implementation |
|------|----------|--------|----------------|
| POS order paid | ✅ | ✅ Complete | Standard Odoo POS |
| POS order → creates accounting invoice | ✅ | ✅ Complete | Standard Odoo flow |
| Integration runs automatically | ✅ | ✅ Complete | `action_post()` triggers submission |
| Simplified invoice sent to JoFotara | ✅ | ✅ Complete | Invoice type detection |
| UUID returned | ✅ | ✅ Complete | Stored in `jofotara_istd_reference` |
| QR printed on POS receipt | ✅ | ⚠️ Needs verification | QR stored, but receipt template needs checking |
| **Offline POS: Orders queued** | ✅ | ❌ Missing | **No offline queue mechanism** |
| **Sent when internet restored** | ✅ | ❌ Missing | **No automatic retry on reconnection** |

**Critical Gap:** Offline POS support not implemented. If POS loses internet connection, orders will fail submission and require manual retry.

---

### 5️⃣ Invoice Types in Odoo

| JoFotara Type | Odoo Object | Status | Implementation |
|---------------|-------------|--------|----------------|
| Tax Invoice | `account.move` (out_invoice) | ✅ Complete | Supported |
| Simplified | `pos.order` → `account.move` | ⚠️ Needs verification | Type detection exists but needs testing |
| Credit Note | `account.move` (out_refund) | ✅ Complete | Supported |
| Debit Note | `account.move` (out_invoice) | ⚠️ Unclear | May need explicit handling |

**Recommendation:** Verify that all 4 invoice types are correctly identified and submitted with the proper type indicator to JoFotara API.

---

### 6️⃣ Authentication & Security

| Requirement | Status | Implementation | Official Requirement |
|------------|--------|----------------|---------------------|
| Store Client ID / Client Secret | ❌ Missing | Only Bearer Token stored | **Required by ISTD** |
| Generate access token | ❌ Missing | No OAuth flow | **Required by ISTD** |
| Refresh token automatically | ❌ Missing | No token refresh | **Required by ISTD** |
| Use HTTPS | ✅ Complete | Enforced in `_validate_endpoint_format()` | ✅ |
| Sign payload with digital certificate | ❌ Missing | No payload signing | **Optional but recommended** |
| Store credentials securely | ⚠️ Partial | `ir.config_parameter` used, but no encryption visible | Needs improvement |

**CRITICAL ISSUE:** Your module uses a Bearer Token directly, but the official ISTD requirements specify:
- **Client ID** and **Client Secret** should be stored
- **Access tokens** should be generated using OAuth flow
- **Tokens should be refreshed automatically** when they expire

**Current Implementation:**
```python
# fatora_integration/models/res_config_settings.py
jofotara_api_token = fields.Char(
    string='API Bearer Token',
    config_parameter='fatora_integration.api_token'
)
```

**Required Implementation:**
```python
# What you need to add:
jofotara_client_id = fields.Char(
    string='Client ID',
    config_parameter='fatora_integration.client_id',
    required=True
)

jofotara_client_secret = fields.Char(
    string='Client Secret',
    config_parameter='fatora_integration.client_secret',
    required=True
)

jofotara_access_token = fields.Char(
    string='Access Token',
    readonly=True,
    config_parameter='fatora_integration.access_token'
)

jofotara_token_expiry = fields.Datetime(
    string='Token Expiry',
    readonly=True,
    config_parameter='fatora_integration.token_expiry'
)

def _refresh_access_token(self):
    """Generate new access token using Client ID/Secret"""
    # OAuth flow implementation needed
```

---

### 7️⃣ Error Handling in Odoo

| Requirement | Status | Implementation |
|------------|--------|----------------|
| Retry mechanism | ✅ Complete | 3 retries with exponential backoff |
| Clear error messages | ✅ Complete | Error messages displayed in UI and chatter |
| Manual resend button | ✅ Complete | `retry_jofotara_submission()` button |
| Status fields | ⚠️ Partial | See status mapping below |

#### Status Field Mapping

**Your Implementation:**
- `not_submitted`
- `submitting`
- `submitted`
- `validated`
- `failed`
- `disabled`

**Official ISTD Requirements:**
- Draft
- Sent
- Accepted
- Rejected

**Gap:** Your status values don't exactly match ISTD's official statuses. Consider mapping:
- `not_submitted` → Draft
- `submitting` / `submitted` → Sent
- `validated` → Accepted
- `failed` → Rejected

---

### 8️⃣ QR Code Handling

| Requirement | Status | Implementation |
|------------|--------|----------------|
| QR generated from JoFotara response | ✅ Complete | `JoFotaraQRHandler.process_qr_code()` |
| Stored on invoice | ✅ Complete | `jofotara_qr_code`, `jofotara_qr_text` |
| Printed on Invoice PDF | ✅ Complete | QR field available in report template |
| Printed on POS receipt | ⚠️ Needs verification | QR stored but POS receipt template needs checking |

**Status:** ✅ Mostly compliant (verify POS receipt printing)

---

### 9️⃣ Reporting & Audit

| Requirement | Status | Implementation |
|------------|--------|----------------|
| JoFotara UUID per invoice | ✅ Complete | `jofotara_istd_reference` |
| Daily sales reports | ⚠️ Partial | Can filter by date, but no dedicated report |
| VAT reports | ⚠️ Partial | Standard Odoo VAT reports available |
| Export for ISTD audits | ✅ Complete | Audit log model with complete history |
| Audit log retention (7 years) | ✅ Complete | Documented in requirements |

**Status:** ✅ Mostly compliant

---

### 🔟 Sandbox & Production

| Requirement | Status | Implementation |
|------------|--------|----------------|
| Sandbox environment | ✅ Complete | `jofotara_environment` = 'test' |
| Production environment | ✅ Complete | `jofotara_environment` = 'production' |
| Configurable per company/branch | ⚠️ Partial | Per company: Yes, Per branch: No |
| Environment switching | ✅ Complete | `jofotara_environment_switch` wizard |
| Test data protection | ✅ Complete | Environment-based endpoint selection |

**Status:** ✅ Mostly compliant (missing branch-level configuration)

---

## Missing Configuration Fields

Based on the official requirements, you should add these fields to `res.config.settings`:

### Critical (Required for Production)

```python
# Authentication (OAuth Flow)
jofotara_client_id = fields.Char(
    string='Client ID',
    config_parameter='fatora_integration.client_id',
    required=True,
    help="Client ID provided by ISTD for OAuth authentication"
)

jofotara_client_secret = fields.Char(
    string='Client Secret',
    config_parameter='fatora_integration.client_secret',
    required=True,
    help="Client Secret provided by ISTD for OAuth authentication"
)

jofotara_access_token = fields.Char(
    string='Access Token',
    readonly=True,
    config_parameter='fatora_integration.access_token',
    help="Auto-generated access token (refreshed automatically)"
)

jofotara_token_expiry = fields.Datetime(
    string='Token Expiry',
    readonly=True,
    config_parameter='fatora_integration.token_expiry',
    help="When the current access token expires"
)

# Multi-Branch Support
jofotara_branch_code = fields.Char(
    string='Branch Code',
    config_parameter='fatora_integration.branch_code',
    help="Branch code for multi-branch companies (if applicable)"
)

# Digital Certificate (Optional but Recommended)
jofotara_certificate_file = fields.Binary(
    string='Digital Certificate',
    attachment=True,
    help="Digital certificate for payload signing (optional)"
)

jofotara_certificate_password = fields.Char(
    string='Certificate Password',
    help="Password for digital certificate (if applicable)"
)
```

### Optional (Enhanced Features)

```python
# POS Offline Queue
jofotara_enable_offline_queue = fields.Boolean(
    string='Enable Offline Queue',
    config_parameter='fatora_integration.enable_offline_queue',
    default=True,
    help="Queue POS invoices when offline and submit when connection restored"
)

# Automatic Retry Schedule
jofotara_auto_retry_interval = fields.Integer(
    string='Auto-Retry Interval (minutes)',
    config_parameter='fatora_integration.auto_retry_interval',
    default=30,
    help="Automatically retry failed submissions every X minutes"
)

# Company Registration Info
jofotara_company_registration_number = fields.Char(
    string='Company Registration Number',
    config_parameter='fatora_integration.company_registration_number',
    help="Company registration number with ISTD"
)
```

---

## Recommended Actions

### Priority 1: Critical (Required for Production)

1. **Implement OAuth Authentication Flow**
   - Add Client ID and Client Secret fields
   - Implement token generation using OAuth
   - Implement automatic token refresh mechanism
   - Update API client to use OAuth tokens

2. **Add Branch Code Support**
   - Add branch code field to configuration
   - Include branch code in invoice payload
   - Support multi-branch companies

3. **Verify Invoice Type Handling**
   - Test all 4 invoice types (Tax Invoice, Simplified, Credit Note, Debit Note)
   - Ensure correct type indicators are sent to API
   - Add explicit debit note handling if needed

### Priority 2: Important (Recommended for Production)

4. **Implement POS Offline Queue**
   - Create queue table for failed submissions
   - Implement background job to retry queued invoices
   - Add automatic retry when connection restored

5. **Align Status Field Values**
   - Map your statuses to ISTD official statuses
   - Update UI labels to match ISTD terminology
   - Ensure status transitions follow ISTD workflow

6. **Add Digital Certificate Support (Optional)**
   - Add certificate upload field
   - Implement payload signing
   - Add certificate validation

### Priority 3: Nice to Have

7. **Enhanced Reporting**
   - Create dedicated daily sales report for ISTD
   - Add VAT summary report
   - Create audit export functionality

8. **Automatic Retry Scheduler**
   - Implement cron job for automatic retries
   - Add configurable retry interval
   - Send notifications for persistent failures

---

## Configuration Checklist for Production

Before deploying to production, ensure:

- [ ] Client ID and Client Secret obtained from ISTD
- [ ] OAuth token generation tested in sandbox
- [ ] Token refresh mechanism working
- [ ] Branch code configured (if multi-branch)
- [ ] All 4 invoice types tested
- [ ] POS integration tested (online and offline scenarios)
- [ ] QR codes printing correctly on invoices and receipts
- [ ] Error handling tested with various failure scenarios
- [ ] Audit logs configured for 7-year retention
- [ ] Production endpoint configured correctly
- [ ] Security review completed (encrypted credentials, HTTPS only)
- [ ] User training completed
- [ ] Backup and disaster recovery plan in place

---

## Conclusion

Your `fatora_integration` module demonstrates **strong foundational compliance** with Jordan ISTD requirements. The core invoice submission workflow, data mapping, QR code handling, and audit logging are well-implemented.

However, **critical authentication gaps** must be addressed before production deployment:
1. OAuth authentication flow (Client ID/Secret)
2. Automatic token refresh
3. Branch code support

Additionally, **POS offline queue** support is highly recommended for retail environments where internet connectivity may be unreliable.

**Estimated Effort to Reach Full Compliance:**
- OAuth implementation: 2-3 days
- Branch code support: 1 day
- POS offline queue: 2-3 days
- Testing and validation: 2-3 days
- **Total: 7-10 days**

Once these gaps are addressed, your module will be fully compliant with Jordan ISTD JoFotara requirements and ready for production deployment.
