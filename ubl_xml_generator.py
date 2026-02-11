# UBL 2.1 XML Generation Method for account_move.py
# This code should replace the _prepare_jofotara_payload method and add _generate_ubl_xml method

def _prepare_jofotara_payload(self):
    """
    Format invoice data as XML according to ISTD specification.
    
    This method prepares the invoice data in UBL 2.1 XML format as required by 
    the official JoFatora API. The XML is then Base64 encoded and wrapped in JSON.
    
    According to official ISTD documentation:
    - Invoice must be in XML format following UBL 2.1 standard
    - XML must be Base64 encoded
    - Sent in JSON wrapper: {"invoice": "Base64EncodedXML"}
    
    Supports B2B, B2C, and B2G transaction types.
    
    Returns:
        dict: JSON payload with Base64-encoded XML invoice
        
    Validates Requirements: 3.2, 3.3, 3.5
    """
    self.ensure_one()
    
    # Generate UBL 2.1 XML
    xml_invoice = self._generate_ubl_xml()
    
    # Base64 encode the XML
    import base64
    xml_bytes = xml_invoice.encode('utf-8')
    base64_encoded = base64.b64encode(xml_bytes).decode('utf-8')
    
    # Wrap in JSON as per ISTD specification
    payload = {
        'invoice': base64_encoded
    }
    
    return payload

def _generate_ubl_xml(self):
    """
    Generate UBL 2.1 XML invoice according to ISTD specification.
    
    This method creates a complete UBL 2.1 XML invoice with all required
    elements including supplier/customer information, line items, taxes,
    and totals.
    
    Returns:
        str: UBL 2.1 XML invoice as string
        
    Validates Requirements: 3.2, 3.3, 3.5
    """
    self.ensure_one()
    
    from xml.etree.ElementTree import Element, SubElement, tostring
    from xml.dom import minidom
    
    # Get configuration
    company_tax_id = self.env['ir.config_parameter'].sudo().get_param(
        'fatora_integration.company_tax_id', ''
    )
    branch_code = self.env['ir.config_parameter'].sudo().get_param(
        'fatora_integration.branch_code', ''
    )
    
    # Determine invoice type code (388 = new invoice, 381 = credit note/return)
    invoice_type_code = '381' if self.move_type == 'out_refund' else '388'
    
    # Create root element with UBL 2.1 namespace
    invoice = Element('Invoice')
    invoice.set('xmlns', 'urn:oasis:names:specification:ubl:schema:xsd:Invoice-2')
    invoice.set('xmlns:cac', 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2')
    invoice.set('xmlns:cbc', 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2')
    
    # UBL Version
    ubl_version = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}UBLVersionID')
    ubl_version.text = '2.1'
    
    # Invoice ID
    invoice_id = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
    invoice_id.text = self.name or ''
    
    # Issue Date
    issue_date = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}IssueDate')
    issue_date.text = self.invoice_date.isoformat() if self.invoice_date else ''
    
    # Invoice Type Code (388 = new, 381 = return)
    type_code = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}InvoiceTypeCode')
    type_code.text = invoice_type_code
    
    # Document Currency Code
    currency_code = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}DocumentCurrencyCode')
    currency_code.text = self.currency_id.name or 'JOD'
    
    # Accounting Supplier Party (Seller)
    supplier_party = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}AccountingSupplierParty')
    supplier_party_elem = SubElement(supplier_party, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Party')
    
    # Supplier Party Name
    supplier_party_name = SubElement(supplier_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PartyName')
    supplier_name = SubElement(supplier_party_name, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Name')
    supplier_name.text = self.company_id.name or ''
    
    # Supplier Postal Address
    if self.company_id.street or self.company_id.city:
        supplier_address = SubElement(supplier_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PostalAddress')
        if self.company_id.street:
            street_name = SubElement(supplier_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}StreetName')
            street_name.text = self.company_id.street
        if self.company_id.city:
            city_name = SubElement(supplier_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CityName')
            city_name.text = self.company_id.city
        if self.company_id.country_id:
            country = SubElement(supplier_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Country')
            country_code_elem = SubElement(country, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}IdentificationCode')
            country_code_elem.text = self.company_id.country_id.code or 'JO'
    
    # Supplier Party Tax Scheme
    if company_tax_id:
        supplier_tax_scheme = SubElement(supplier_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PartyTaxScheme')
        supplier_company_id = SubElement(supplier_tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CompanyID')
        supplier_company_id.text = company_tax_id
        tax_scheme = SubElement(supplier_tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxScheme')
        tax_scheme_id = SubElement(tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
        tax_scheme_id.text = 'VAT'
    
    # Accounting Customer Party (Buyer)
    customer_party = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}AccountingCustomerParty')
    customer_party_elem = SubElement(customer_party, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Party')
    
    # Customer Party Name
    customer_party_name = SubElement(customer_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PartyName')
    customer_name = SubElement(customer_party_name, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Name')
    customer_name.text = self.partner_id.name or 'Cash Customer'
    
    # Customer Postal Address
    if self.partner_id.street or self.partner_id.city:
        customer_address = SubElement(customer_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PostalAddress')
        if self.partner_id.street:
            street_name = SubElement(customer_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}StreetName')
            street_name.text = self.partner_id.street
        if self.partner_id.city:
            city_name = SubElement(customer_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CityName')
            city_name.text = self.partner_id.city
        if self.partner_id.country_id:
            country = SubElement(customer_address, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Country')
            country_code_elem = SubElement(country, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}IdentificationCode')
            country_code_elem.text = self.partner_id.country_id.code or 'JO'
    
    # Customer Party Tax Scheme (if VAT number exists)
    if self.partner_id.vat:
        customer_tax_scheme = SubElement(customer_party_elem, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PartyTaxScheme')
        customer_company_id = SubElement(customer_tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CompanyID')
        customer_company_id.text = self.partner_id.vat
        tax_scheme = SubElement(customer_tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxScheme')
        tax_scheme_id = SubElement(tax_scheme, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
        tax_scheme_id.text = 'VAT'
    
    # Payment Means (based on payment method)
    payment_means = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}PaymentMeans')
    payment_means_code = SubElement(payment_means, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}PaymentMeansCode')
    # Default to cash (011) - can be enhanced based on payment terms
    payment_means_code.text = '011'
    payment_means_code.set('name', '011')  # ISTD requires name attribute with payment code
    
    # Tax Total
    if self.amount_tax > 0:
        tax_total = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxTotal')
        tax_amount = SubElement(tax_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxAmount')
        tax_amount.set('currencyID', self.currency_id.name or 'JOD')
        tax_amount.text = f'{self.amount_tax:.2f}'
        
        # Tax Subtotal (aggregate by tax rate)
        tax_rates = {}
        for line in self.invoice_line_ids.filtered(lambda l: not l.display_type):
            for tax in line.tax_ids:
                rate = float(tax.amount)
                if rate not in tax_rates:
                    tax_rates[rate] = {'taxable': 0.0, 'tax': 0.0}
                tax_rates[rate]['taxable'] += float(line.price_subtotal)
                tax_rates[rate]['tax'] += float(line.price_total - line.price_subtotal)
        
        for rate, amounts in tax_rates.items():
            tax_subtotal = SubElement(tax_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxSubtotal')
            taxable_amount = SubElement(tax_subtotal, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxableAmount')
            taxable_amount.set('currencyID', self.currency_id.name or 'JOD')
            taxable_amount.text = f'{amounts["taxable"]:.2f}'
            
            tax_amount_sub = SubElement(tax_subtotal, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxAmount')
            tax_amount_sub.set('currencyID', self.currency_id.name or 'JOD')
            tax_amount_sub.text = f'{amounts["tax"]:.2f}'
            
            tax_category = SubElement(tax_subtotal, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxCategory')
            tax_category_id = SubElement(tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
            tax_category_id.text = 'S'  # Standard rate
            
            percent = SubElement(tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Percent')
            percent.text = f'{rate:.2f}'
            
            tax_scheme_cat = SubElement(tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxScheme')
            tax_scheme_id_cat = SubElement(tax_scheme_cat, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
            tax_scheme_id_cat.text = 'VAT'
    
    # Legal Monetary Total
    monetary_total = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}LegalMonetaryTotal')
    
    line_extension_amount = SubElement(monetary_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}LineExtensionAmount')
    line_extension_amount.set('currencyID', self.currency_id.name or 'JOD')
    line_extension_amount.text = f'{self.amount_untaxed:.2f}'
    
    tax_exclusive_amount = SubElement(monetary_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxExclusiveAmount')
    tax_exclusive_amount.set('currencyID', self.currency_id.name or 'JOD')
    tax_exclusive_amount.text = f'{self.amount_untaxed:.2f}'
    
    tax_inclusive_amount = SubElement(monetary_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxInclusiveAmount')
    tax_inclusive_amount.set('currencyID', self.currency_id.name or 'JOD')
    tax_inclusive_amount.text = f'{self.amount_total:.2f}'
    
    payable_amount = SubElement(monetary_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}PayableAmount')
    payable_amount.set('currencyID', self.currency_id.name or 'JOD')
    payable_amount.text = f'{self.amount_total:.2f}'
    
    # Invoice Lines
    line_number = 1
    for line in self.invoice_line_ids.filtered(lambda l: not l.display_type):
        invoice_line = SubElement(invoice, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}InvoiceLine')
        
        # Line ID
        line_id = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
        line_id.text = str(line_number)
        
        # Invoiced Quantity
        invoiced_quantity = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}InvoicedQuantity')
        invoiced_quantity.set('unitCode', 'EA')  # Each (unit)
        invoiced_quantity.text = f'{line.quantity:.2f}'
        
        # Line Extension Amount
        line_ext_amount = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}LineExtensionAmount')
        line_ext_amount.set('currencyID', self.currency_id.name or 'JOD')
        line_ext_amount.text = f'{line.price_subtotal:.2f}'
        
        # Tax Total for line
        if line.tax_ids:
            line_tax_total = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxTotal')
            line_tax_amount = SubElement(line_tax_total, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}TaxAmount')
            line_tax_amount.set('currencyID', self.currency_id.name or 'JOD')
            line_tax_amount.text = f'{(line.price_total - line.price_subtotal):.2f}'
        
        # Item
        item = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Item')
        description = SubElement(item, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Description')
        description.text = line.name or line.product_id.name or 'Product/Service'
        
        # Item Name
        item_name = SubElement(item, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Name')
        item_name.text = line.product_id.name or 'Product'
        
        # Classified Tax Category for Item
        if line.tax_ids:
            tax = line.tax_ids[0]
            classified_tax_category = SubElement(item, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}ClassifiedTaxCategory')
            tax_cat_id = SubElement(classified_tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
            tax_cat_id.text = 'S'
            tax_percent = SubElement(classified_tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}Percent')
            tax_percent.text = f'{float(tax.amount):.2f}'
            tax_scheme_item = SubElement(classified_tax_category, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}TaxScheme')
            tax_scheme_id_item = SubElement(tax_scheme_item, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')
            tax_scheme_id_item.text = 'VAT'
        
        # Price
        price = SubElement(invoice_line, '{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}Price')
        price_amount = SubElement(price, '{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}PriceAmount')
        price_amount.set('currencyID', self.currency_id.name or 'JOD')
        price_amount.text = f'{line.price_unit:.2f}'
        
        line_number += 1
    
    # Convert to string with proper formatting
    rough_string = tostring(invoice, encoding='utf-8')
    reparsed = minidom.parseString(rough_string)
    pretty_xml = reparsed.toprettyxml(indent='  ', encoding='utf-8').decode('utf-8')
    
    # Remove extra blank lines
    lines = [line for line in pretty_xml.split('\n') if line.strip()]
    final_xml = '\n'.join(lines)
    
    return final_xml
