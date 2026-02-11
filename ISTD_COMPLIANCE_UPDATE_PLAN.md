# ISTD Official Compliance Update Plan

## Source
Official ISTD Technical Documentation (Arabic): الدليل التقني للربط مع نظام الفوترة الوطني

## Critical Changes Required

### 1. Authentication - REMOVE OAuth Implementation
**Current (INCORRECT):**
- Full OAuth 2.0 implementation with token generation/refresh
- Bearer Token authentication
- `jofotara_access_token`, `jofotara_token_expiry`, `jofotara_auth_mode` fields
- Complex token management logic (~300 lines)

**Official Requirement:**
- Simple Client-Id and Secret-Key headers
- No token generation, no OAuth flow
- Headers: `Client-Id: [User Number]` and `Secret-Key: [Secret Key]`
- Credentials obtained from "ربط الاجهزة" (Device Linking) screen in JoFotara portal

**Changes:**
- Remove OAuth fields and methods from `res_config_settings.py`
- Remove OAuth UI elements from `res_config_settings_views.xml`
- Simplify API client to use Client-Id/Secret-Key headers only
- Keep `jofotara_client_id` and `jofotara_client_secret` fields (rename labels)
- Remove `jofotara_api_token` (Bearer Token field)

### 2. Invoice Format - ADD XML/UBL 2.1 Generation
**Current (INCORRECT):**
- JSON format invoice submission
- Direct JSON payload to API

**Official Requirement:**
- XML in UBL 2.1 format
- XML must be Base64 encoded
- Sent in JSON wrapper: `{"invoice": "Base64EncodedXML"}`

**Changes:**
- Create `_generate_ubl_xml()` method in `account_move.py`
- Implement UBL 2.1 XML structure
- Add Base64 encoding
- Update `_prepare_jofotara_payload()` to generate XML instead of JSON

### 3. API Endpoint - UPDATE to Official URL
**Current:**
- Test: `https://api-test.jofotara.gov.jo/v1`
- Production: `https://api.jofotara.gov.jo/v1`

**Official:**
- Production: `https://backend.jofotara.gov.jo/core/invoices/`
- Test: (not specified in documentation - assume similar pattern)

**Changes:**
- Update default endpoints in `res_config_settings.py`
- Update endpoint constants

### 4. Invoice Types and Payment Methods (CONFIRMED)
**From Official Documentation:**
- Invoice types: 388 (new), 381 (return)
- Payment methods in name attribute:
  - "011" (cash)
  - "021" (credit)
  - "012" (sales cash)
  - "022" (sales credit)
  - "013" (special tax cash)
  - "023" (special tax credit)

## Implementation Order

1. **Phase 1: Remove OAuth** (~30 min)
   - Remove OAuth fields from `res_config_settings.py`
   - Remove OAuth methods (generate_access_token, refresh_access_token_if_needed, get_valid_access_token, action_generate_token)
   - Remove OAuth UI from `res_config_settings_views.xml`
   - Update field labels to match official documentation

2. **Phase 2: Simplify API Client** (~15 min)
   - Update `jofotara_api_client.py` to use Client-Id/Secret-Key headers
   - Remove OAuth logic from `_build_headers()`
   - Update `__init__()` parameters

3. **Phase 3: Add XML/UBL 2.1 Generation** (~45 min)
   - Create `_generate_ubl_xml()` method
   - Implement UBL 2.1 XML structure
   - Add Base64 encoding
   - Update `_prepare_jofotara_payload()`

4. **Phase 4: Update Endpoints** (~10 min)
   - Update endpoint constants
   - Update default values

5. **Phase 5: Update Documentation** (~20 min)
   - Update README.md
   - Update __manifest__.py
   - Update compliance documents

6. **Phase 6: Update Invoice Submission** (~15 min)
   - Update `submit_to_jofotara()` to use new authentication
   - Remove OAuth token retrieval logic

## Files to Modify

1. `fatora_integration/models/res_config_settings.py` - Remove OAuth, simplify auth
2. `fatora_integration/views/res_config_settings_views.xml` - Remove OAuth UI
3. `fatora_integration/lib/jofotara_api_client.py` - Simplify to Client-Id/Secret-Key
4. `fatora_integration/models/account_move.py` - Add XML generation, update submission
5. `fatora_integration/README.md` - Update documentation
6. `fatora_integration/__manifest__.py` - Update description
7. `ISTD_OFFICIAL_COMPLIANCE_VERIFICATION.md` - Update compliance status

## Estimated Total Time
~2.5 hours

## Testing Required
- Test connection with Client-Id/Secret-Key
- Validate XML generation against UBL 2.1 standard
- Test Base64 encoding/decoding
- Verify API submission with new format
