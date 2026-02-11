# JoFotara Spec Updated for ISTD Compliance

## Summary

I've updated the JoFotara Odoo Integration spec to include ALL missing ISTD-required UBL 2.1 XML elements based on the official ISTD documentation you provided.

## Files Updated

### 1. `.kiro/specs/jofotara-odoo-integration/design.md`

**Added comprehensive UBL 2.1 XML Generation Requirements section** with all 15 missing ISTD-required elements:

1. ✅ **ProfileID**: `reporting:1.0` - Required by ISTD
2. ✅ **UUID**: Unique non-repeating identifier (uuid.uuid4())
3. ✅ **Note**: Invoice notes/description
4. ✅ **TaxCurrencyCode**: `JOD`
5. ✅ **AdditionalDocumentReference**: ICV (invoice counter)
6. ✅ **InvoiceTypeCode name attribute**: Payment method code (011, 021, 012, 022, 013, 023)
7. ✅ **SellerSupplierParty**: Income source sequence (تسلسل مصدر الدخل)
8. ✅ **Customer PartyIdentification**: schemeID (NIN/PN/TN)
9. ✅ **Customer PostalZone**: Postal code
10. ✅ **Customer CountrySubentityCode**: City code (JO-AM, JO-AZ, JO-AQ, JO-IR, etc.)
11. ✅ **Customer Telephone**: Phone number
12. ✅ **AllowanceCharge**: Discount section (must be included even if zero)
13. ✅ **xmlns:ext namespace**: In root element
14. ✅ **Supplier PartyLegalEntity**: Use RegistrationName instead of PartyName
15. ✅ **Line Item AllowanceCharge**: Discount for each invoice line

Each element includes:
- XML structure example
- Description of what it contains
- Whether it's required or optional
- Valid values (where applicable)

### 2. `.kiro/specs/jofotara-odoo-integration/tasks.md`

**Updated Task 10.1** to reflect that the current implementation is INCOMPLETE:

- Marked task 10.1 as "NEEDS UPDATE FOR ISTD COMPLIANCE"
- Added critical warning that current implementation is missing required elements
- Added new sub-task **10.1.1** with detailed checklist of all 15 missing elements to implement

## What This Means

The spec now accurately reflects the **official ISTD requirements** from the Arabic documentation you provided. The design document serves as the authoritative reference for implementing the complete UBL 2.1 XML generation.

## Next Steps

You have two options:

### Option 1: Execute Task 10.1.1 Now
I can immediately implement all 15 missing ISTD elements in the `_generate_ubl_xml()` method in `fatora_integration/models/account_move.py`.

**Command**: "Execute task 10.1.1" or "Implement the missing ISTD elements"

### Option 2: Review the Spec First
Review the updated design document to ensure all requirements are captured correctly before implementation.

**Command**: "Show me the UBL requirements section" or "Let me review first"

## Configuration Fields Needed

To implement these elements, you'll need to add configuration fields for:

1. **Income Source Sequence** (تسلسل مصدر الدخل) - from "ربط الاجهزة" screen
2. **Invoice Counter** (ICV) - auto-incrementing counter
3. **Payment Method** - default payment code (011, 021, etc.)
4. **City Code Mapping** - map Odoo cities to ISTD city codes (JO-AM, JO-AZ, etc.)
5. **Customer ID Type** - schemeID (NIN/PN/TN) per customer

These can be added to `res.config.settings` and `res.partner` models.

## Compliance Status

| Element | Current Status | After Update |
|---------|---------------|--------------|
| Authentication (Client-Id/Secret-Key) | ✅ Complete | ✅ Complete |
| API Endpoint | ✅ Complete | ✅ Complete |
| Invoice Format (UBL 2.1 XML) | ⚠️ Partial | 🎯 Will be Complete |
| Base64 Encoding | ✅ Complete | ✅ Complete |
| JSON Wrapper | ✅ Complete | ✅ Complete |

**Ready to proceed with implementation?**
