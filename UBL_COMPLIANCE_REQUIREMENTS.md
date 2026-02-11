# UBL 2.1 Compliance Requirements for JoFotara Module

## Current Status: ❌ INCOMPLETE

Your module generates basic UBL 2.1 XML but lacks full ISTD compliance features.

## Missing Features

### 1. XSD Schema Validation

**What's needed:**
- Download official Jordan e-invoice XSD schema from ISTD
- Store XSD file in module: `fatora_integration/data/jordan_einvoice.xsd`
- Implement XML validation against XSD before submission

**Implementation:**
```python
# In jofotara_validator.py

import lxml.etree as ET

class JoFotaraValidator:
    
    def validate_xml_against_xsd(self, xml_string):
        """
        Validate UBL 2.1 XML against official Jordan e-invoice XSD schema.
        
        Args:
            xml_string (str): UBL 2.1 XML invoice
            
        Returns:
            dict: {
                'valid': bool,
                'errors': list of str (XSD validation errors)
            }
        """
        try:
            # Load XSD schema
            xsd_path = get_module_resource('fatora_integration', 'data', 'jordan_einvoice.xsd')
            with open(xsd_path, 'rb') as xsd_file:
                xsd_doc = ET.parse(xsd_file)
                xsd_schema = ET.XMLSchema(xsd_doc)
            
            # Parse XML
            xml_doc = ET.fromstring(xml_string.encode('utf-8'))
            
            # Validate
            is_valid = xsd_schema.validate(xml_doc)
            
            if not is_valid:
                errors = [str(error) for error in xsd_schema.error_log]
                return {'valid': False, 'errors': errors}
            
            return {'valid': True, 'errors': []}
            
        except Exception as e:
            return {'valid': False, 'errors': [f'XSD validation error: {str(e)}']}
```

### 2. Pre-Submission Validation

**What's needed:**
- Call XSD validation BEFORE submitting to ISTD
- Reject invoices that fail XSD validation
- Display specific XSD errors to user

**Implementation:**
```python
# In account_move.py - submit_to_jofotara() method

def submit_to_jofotara(self):
    """Submit invoice to JoFotara API"""
    self.ensure_one()
    
    try:
        # Step 1: Generate UBL XML
        xml_invoice = self._generate_ubl_xml()
        
        # Step 2: Validate XML against XSD (NEW!)
        validator = JoFotaraValidator()
        xsd_result = validator.validate_xml_against_xsd(xml_invoice)
        
        if not xsd_result['valid']:
            # Reject invoice - XSD validation failed
            error_msg = "Invoice XML does not comply with Jordan e-invoice XSD:\\n"
            error_msg += "\\n".join(xsd_result['errors'])
            
            self.write({
                'jofotara_status': 'failed',
                'jofotara_error_message': error_msg
            })
            
            self.message_post(
                body=f"XSD Validation Failed:\\n{error_msg}",
                subject="JoFotara XSD Validation Error"
            )
            
            raise ValidationError(error_msg)
        
        # Step 3: Proceed with submission (existing code)
        payload = self._prepare_jofotara_payload()
        # ... rest of submission code
        
    except Exception as e:
        _logger.error(f"JoFotara submission error: {str(e)}")
        raise
```

### 3. Complete ISTD Element Implementation

**What's needed:**
- Implement ALL 15 missing ISTD-required elements in `_generate_ubl_xml()`
- See Task 10.1.1 in your spec for the complete list

**Missing elements:**
1. ProfileID
2. UUID
3. Note
4. TaxCurrencyCode
5. AdditionalDocumentReference (ICV)
6. InvoiceTypeCode name attribute
7. SellerSupplierParty
8. Customer PartyIdentification with schemeID
9. Customer PostalZone
10. Customer CountrySubentityCode
11. Customer Telephone
12. AllowanceCharge sections
13. xmlns:ext namespace
14. Supplier PartyLegalEntity
15. Line Item AllowanceCharge

### 4. XSD File Acquisition

**Where to get it:**
- Contact ISTD support: support@jofotara.gov.jo
- Check JoFotara portal documentation section
- Request from your ISTD account manager
- Check official ISTD documentation (Arabic PDF in `docs/official_istd/`)

**File location:**
```
fatora_integration/
  data/
    jordan_einvoice.xsd  <-- Place XSD file here
```

### 5. Error Logging Enhancement

**What's needed:**
- Log XSD validation errors separately
- Include XSD error details in audit log
- Track which specific XSD rules failed

**Implementation:**
```python
# In jofotara_audit_log.py

class JoFotaraAuditLog(models.Model):
    _name = 'jofotara.audit.log'
    
    # Add new field
    xsd_validation_errors = fields.Text(
        string='XSD Validation Errors',
        help='Errors from XSD schema validation'
    )
    
    validation_type = fields.Selection([
        ('field_validation', 'Field Validation'),
        ('xsd_validation', 'XSD Validation'),
        ('istd_validation', 'ISTD API Validation')
    ], string='Validation Type')
```

## Implementation Priority

### Phase 1: XSD Validation (High Priority)
1. Obtain official Jordan e-invoice XSD from ISTD
2. Add XSD file to module
3. Implement `validate_xml_against_xsd()` method
4. Integrate XSD validation into submission flow
5. Test with sample invoices

### Phase 2: Complete ISTD Elements (High Priority)
1. Implement all 15 missing ISTD elements (Task 10.1.1)
2. Test XML generation with real ISTD API
3. Fix any ISTD rejection errors

### Phase 3: Enhanced Error Handling (Medium Priority)
1. Add XSD error logging
2. Improve error messages for users
3. Add XSD validation to connection test

## Testing Checklist

- [ ] XSD file loads correctly
- [ ] Valid UBL 2.1 XML passes XSD validation
- [ ] Invalid XML is rejected with specific errors
- [ ] XSD errors are logged in audit log
- [ ] Users see clear error messages
- [ ] Invoice submission blocked for XSD failures
- [ ] All 15 ISTD elements present in XML
- [ ] Real ISTD API accepts the XML

## Dependencies

**Python packages needed:**
```python
# requirements.txt
lxml>=4.9.0  # For XSD validation
```

**Odoo manifest update:**
```python
# __manifest__.py
{
    'external_dependencies': {
        'python': ['lxml'],
    },
}
```

## Summary

Your module has:
- ✅ Basic UBL 2.1 XML generation
- ✅ Field validation (required fields, tax rates, totals)
- ✅ Error logging
- ❌ XSD schema validation
- ❌ Complete ISTD element implementation
- ❌ Pre-submission XML compliance checking

**Next steps:**
1. Get Jordan e-invoice XSD from ISTD
2. Implement XSD validation
3. Complete Task 10.1.1 (add 15 missing elements)
4. Test with real ISTD API
