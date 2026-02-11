# Task 10.1 Implementation: _prepare_jofotara_payload() Method

## Overview

This document describes the implementation of the `_prepare_jofotara_payload()` method in the `account.move` model extension. This method formats invoice data as JSON according to the ISTD (Income and Sales Tax Department) specification for submission to the JoFotara e-invoicing platform.

## Implementation Details

### Main Method: `_prepare_jofotara_payload()`

**Location:** `fatora_integration/models/account_move.py`

**Purpose:** Format invoice data as JSON according to ISTD specification

**Returns:** `dict` - Formatted invoice payload ready for submission to JoFotara API

**Validates Requirements:** 3.2, 3.3, 3.5

### Payload Structure

The method generates a JSON payload with the following structure:

```json
{
  "header": {
    "invoice_number": "INV/2025/0001",
    "invoice_date": "2025-01-15",
    "invoice_type": "B2B|B2C|B2G",
    "currency": "JOD",
    "supplier": {
      "tax_id": "1234567890",
      "name": "Company Name",
      "address": "Street Address",
      "city": "Amman",
      "country": "JO"
    },
    "customer": {
      "name": "Customer Name",
      "tax_id": "0987654321",
      "address": "Customer Address",
      "city": "Amman",
      "country": "JO"
    }
  },
  "lines": [
    {
      "line_number": 1,
      "description": "Product/Service Description",
      "quantity": 10.0,
      "unit_price": 100.0,
      "discount": 0.0,
      "tax_rate": 16.0,
      "tax_amount": 160.0,
      "line_total": 1160.0
    }
  ],
  "summary": {
    "subtotal": 1000.0,
    "total_tax": 160.0,
    "total_discount": 0.0,
    "total_amount": 1160.0
  }
}
```

### Supporting Methods

#### 1. `_get_jofotara_invoice_type()`

**Purpose:** Determine the invoice type (B2B, B2C, or B2G) based on the partner

**Logic:**
- **B2G (Business-to-Government):** Partner is a company AND has a tag containing "government"
- **B2B (Business-to-Business):** Partner is a company (but not government)
- **B2C (Business-to-Consumer):** Partner is an individual (not a company)

**Returns:** `str` - 'B2B', 'B2C', or 'B2G'

**Validates Requirements:** 3.5

#### 2. `_prepare_customer_info(invoice_type)`

**Purpose:** Prepare customer information based on invoice type

**Parameters:**
- `invoice_type` (str): 'B2B', 'B2C', or 'B2G'

**Logic:**
- **For B2B and B2G:** Include full customer details (name, tax ID, address, city, country)
- **For B2C:** Include minimal information (name only, empty tax ID and address)

**Returns:** `dict` - Customer information formatted for JoFotara API

**Validates Requirements:** 3.2, 3.3

#### 3. `_prepare_invoice_lines()`

**Purpose:** Prepare invoice line items for JoFotara submission

**Logic:**
- Filters out display-type lines (section headers, notes)
- Calculates tax rate and amount from line taxes
- Calculates discount amount if applicable
- Assigns sequential line numbers

**Returns:** `list` - List of formatted invoice lines

**Validates Requirements:** 3.2, 3.3

## Transaction Type Support

### B2B (Business-to-Business)

**Characteristics:**
- Partner is a company (`is_company = True`)
- Full customer details required
- Tax ID must be provided
- Complete address information

**Example Customer Info:**
```python
{
    'name': 'B2B Customer Ltd',
    'tax_id': '0987654321',
    'address': '456 Business Ave',
    'city': 'Amman',
    'country': 'JO'
}
```

### B2C (Business-to-Consumer)

**Characteristics:**
- Partner is an individual (`is_company = False`)
- Minimal customer details required
- Tax ID not required
- Address not required

**Example Customer Info:**
```python
{
    'name': 'John Doe',
    'tax_id': '',
    'address': '',
    'city': '',
    'country': 'JO'
}
```

### B2G (Business-to-Government)

**Characteristics:**
- Partner is a company with "government" tag
- Full customer details required (same as B2B)
- Tax ID must be provided
- Complete address information

**Example Customer Info:**
```python
{
    'name': 'Ministry of Finance',
    'tax_id': '1111111111',
    'address': '789 Government St',
    'city': 'Amman',
    'country': 'JO'
}
```

## Tax Calculation

The method handles tax calculation for each invoice line:

1. **Tax Rate:** Extracted from the first tax applied to the line
2. **Tax Amount:** Calculated as `price_total - price_subtotal`
3. **Line Total:** Includes both subtotal and tax amount

**Note:** The current implementation assumes a single tax per line. For multiple taxes, the logic would need to be extended.

## Discount Calculation

Discounts are calculated using the formula:

```python
discount = price_unit * quantity * discount_percent / 100.0
```

**Example:**
- Unit Price: 100 JOD
- Quantity: 10
- Discount: 10%
- Discount Amount: 100 * 10 * 10 / 100 = 100 JOD

## Data Sources

### Company Information (Supplier)

- **Tax ID:** Retrieved from system parameter `fatora_integration.company_tax_id`
- **Name:** `self.company_id.name`
- **Address:** `self.company_id.street`
- **City:** `self.company_id.city`
- **Country:** `self.company_id.country_id.code` (defaults to 'JO')

### Customer Information

- **Name:** `self.partner_id.name`
- **Tax ID:** `self.partner_id.vat` (for B2B/B2G only)
- **Address:** `self.partner_id.street` (for B2B/B2G only)
- **City:** `self.partner_id.city` (for B2B/B2G only)
- **Country:** `self.partner_id.country_id.code` (defaults to 'JO')

### Invoice Lines

- **Description:** `line.name` or `line.product_id.name`
- **Quantity:** `line.quantity`
- **Unit Price:** `line.price_unit`
- **Discount:** Calculated from `line.discount`
- **Tax Rate:** `line.tax_ids[0].amount`
- **Tax Amount:** `line.price_total - line.price_subtotal`
- **Line Total:** `line.price_total`

### Summary Totals

- **Subtotal:** `self.amount_untaxed`
- **Total Tax:** `self.amount_tax`
- **Total Amount:** `self.amount_total`
- **Total Discount:** Currently set to 0.0 (can be enhanced if needed)

## Testing

### Standalone Tests

A standalone test script was created to verify the implementation:

**Location:** `fatora_integration/tests/test_prepare_payload_standalone.py`

**Test Coverage:**
- ✓ B2B invoice payload structure
- ✓ B2C invoice payload structure
- ✓ B2G invoice payload structure
- ✓ Multiple invoice lines
- ✓ Discount calculation
- ✓ JSON serialization

**Run Tests:**
```bash
python fatora_integration/tests/test_prepare_payload_standalone.py
```

### Odoo Unit Tests

Unit tests were added to the existing test file:

**Location:** `fatora_integration/tests/test_account_move_extension.py`

**Test Class:** `TestPrepareJoFotaraPayload`

**Test Methods:**
- `test_prepare_payload_b2b_invoice()` - Verify B2B payload structure
- `test_prepare_payload_b2c_invoice()` - Verify B2C payload structure
- `test_prepare_payload_b2g_invoice()` - Verify B2G payload structure
- `test_prepare_payload_multiple_lines()` - Verify multiple lines handling
- `test_prepare_payload_with_discount()` - Verify discount calculation
- `test_prepare_payload_no_tax()` - Verify tax-free lines
- `test_prepare_payload_json_serializable()` - Verify JSON serialization

## Usage Example

```python
# Create an invoice
invoice = self.env['account.move'].create({
    'move_type': 'out_invoice',
    'partner_id': partner.id,
    'invoice_line_ids': [(0, 0, {
        'product_id': product.id,
        'quantity': 10,
        'price_unit': 100.0,
        'tax_ids': [(6, 0, [tax_16.id])],
    })],
})

# Post the invoice
invoice.action_post()

# Prepare payload for JoFotara submission
payload = invoice._prepare_jofotara_payload()

# The payload is now ready to be sent to the JoFotara API
import json
json_payload = json.dumps(payload)
```

## Integration with JoFotara API

This method is designed to be called by the `submit_to_jofotara()` method (Task 10.4), which will:

1. Validate the invoice using `JoFotaraValidator`
2. Call `_prepare_jofotara_payload()` to format the data
3. Submit the payload to the JoFotara API using `JoFotaraAPIClient`
4. Process the response and update the invoice status

## Future Enhancements

1. **Multiple Taxes:** Extend to handle multiple taxes per line
2. **Total Discount:** Calculate actual total discount from line discounts
3. **Custom Fields:** Support custom fields for additional ISTD requirements
4. **Validation:** Add pre-submission validation of payload structure
5. **Localization:** Support for different date formats and currencies

## Compliance

This implementation complies with:

- **ISTD Specification:** JSON format for e-invoice submission
- **Jordan Tax Law:** Support for 0%, 4%, 10%, 16% VAT rates
- **Transaction Types:** B2B, B2C, and B2G as required by ISTD
- **Data Privacy:** No sensitive data is logged or exposed

## References

- **Requirements:** Section 3 (Automatic Invoice Submission)
- **Design Document:** Section "Invoice Payload Format (JSON)"
- **ISTD Specification:** JoFotara API Documentation (external)

## Completion Status

✅ **Task 10.1 Complete**

- [x] Implemented `_prepare_jofotara_payload()` method
- [x] Implemented `_get_jofotara_invoice_type()` helper method
- [x] Implemented `_prepare_customer_info()` helper method
- [x] Implemented `_prepare_invoice_lines()` helper method
- [x] Added support for B2B, B2C, and B2G transaction types
- [x] Created standalone tests
- [x] Created Odoo unit tests
- [x] Verified JSON serialization
- [x] Documented implementation

**Date Completed:** 2025-02-09

**Validates Requirements:** 3.2, 3.3, 3.5
