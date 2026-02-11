# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class AccountMove(models.Model):
    """
    Extension of account.move model to add JoFotara e-invoicing integration fields.
    
    This model adds fields to track the submission status, QR codes, and validation
    details for invoices submitted to Jordan's ISTD JoFotara platform.
    
    Validates Requirements: 3.7, 4.2, 4.3, 4.4, 4.6, 10.1, 10.2
    """
    _inherit = 'account.move'
    
    # JoFotara Status Field
    jofotara_status = fields.Selection(
        selection=[
            ('not_submitted', 'Not Submitted'),
            ('submitting', 'Submitting'),
            ('submitted', 'Submitted'),
            ('validated', 'Validated by ISTD'),
            ('failed', 'Submission Failed'),
            ('disabled', 'Integration Disabled')
        ],
        string='JoFotara Status',
        default='not_submitted',
        readonly=True,
        index=True,
        help="Current status of the invoice in the JoFotara e-invoicing system"
    )
    
    # QR Code Fields
    jofotara_qr_code = fields.Binary(
        string='ISTD QR Code',
        attachment=True,
        readonly=True,
        help="QR code image received from ISTD after invoice validation"
    )
    
    jofotara_qr_text = fields.Text(
        string='QR Code Text',
        readonly=True,
        help="Text representation of the QR code for verification purposes"
    )
    
    # Timestamp Fields
    jofotara_submission_date = fields.Datetime(
        string='Submitted to ISTD',
        readonly=True,
        help="Date and time when the invoice was submitted to JoFotara"
    )
    
    jofotara_validation_date = fields.Datetime(
        string='Validated by ISTD',
        readonly=True,
        help="Date and time when ISTD validated the invoice"
    )
    
    # Error Tracking
    jofotara_error_message = fields.Text(
        string='Error Message',
        readonly=True,
        help="Error details if the submission failed"
    )
    
    # ISTD Reference
    jofotara_istd_reference = fields.Char(
        string='ISTD Reference',
        readonly=True,
        index=True,
        help="Unique reference number assigned by ISTD for this invoice"
    )
    
    # Computed Field for Retry Button Visibility
    jofotara_can_retry = fields.Boolean(
        string='Can Retry Submission',
        compute='_compute_jofotara_can_retry',
        help="Indicates whether the retry submission button should be visible"
    )
    
    @api.depends('jofotara_status')
    def _compute_jofotara_can_retry(self):
        """
        Compute whether the retry button should be visible.
        
        The retry button is shown only when:
        - The invoice status is 'failed'
        - The invoice is posted (state == 'posted')
        
        Validates Requirements: 10.6
        """
        for move in self:
            move.jofotara_can_retry = (
                move.jofotara_status == 'failed' and 
                move.state == 'posted'
            )
    
    def write(self, vals):
        """
        Override write method to prevent modification of validated invoices.
        
        Once an invoice has been validated by ISTD (jofotara_status == 'validated'),
        it should not be modified to maintain compliance with Jordan tax law archival
        requirements. This ensures the integrity of validated invoices.
        
        Exceptions:
        - JoFotara-specific fields can still be updated (for internal tracking)
        - System/technical fields can be updated (write_date, write_uid, etc.)
        - Superuser can bypass this restriction if needed
        
        Args:
            vals (dict): Dictionary of field values to update
            
        Returns:
            Result from parent write() method
            
        Raises:
            UserError: If attempting to modify a validated invoice
            
        Validates Requirements: 11.2
        """
        from odoo.exceptions import UserError
        import logging
        _logger = logging.getLogger(__name__)
        
        # Define fields that are allowed to be updated even on validated invoices
        allowed_fields = {
            # JoFotara-specific fields (for internal tracking)
            'jofotara_status',
            'jofotara_qr_code',
            'jofotara_qr_text',
            'jofotara_submission_date',
            'jofotara_validation_date',
            'jofotara_error_message',
            'jofotara_istd_reference',
            'jofotara_can_retry',
            # System/technical fields
            'write_date',
            'write_uid',
            '__last_update',
            # Message/chatter fields
            'message_follower_ids',
            'message_ids',
            'activity_ids',
            'message_attachment_count',
        }
        
        # Check if any validated invoices are being modified
        for move in self:
            if move.jofotara_status == 'validated':
                # Check if any non-allowed fields are being updated
                modified_fields = set(vals.keys()) - allowed_fields
                
                if modified_fields:
                    # Allow superuser to bypass this restriction
                    if not self.env.su:
                        _logger.warning(
                            f"Attempt to modify validated invoice {move.name}. "
                            f"Fields: {', '.join(modified_fields)}"
                        )
                        raise UserError(
                            _("Cannot modify invoice %s because it has been validated by ISTD.\n\n"
                              "Validated invoices are archived for compliance with Jordan tax law "
                              "and cannot be modified.\n\n"
                              "If you need to make changes, please create a credit note or "
                              "contact your system administrator.") % move.name
                        )
                    else:
                        _logger.info(
                            f"Superuser modifying validated invoice {move.name}. "
                            f"Fields: {', '.join(modified_fields)}"
                        )
        
        # Call parent write method
        return super(AccountMove, self).write(vals)
    
    def action_post(self):
        """
        Override action_post() to trigger JoFotara submission after invoice validation.
        
        This method extends the standard invoice posting workflow to automatically
        submit invoices to JoFotara when they are validated/posted in Odoo.
        
        The workflow is:
        1. Call parent action_post() to perform standard Odoo validation
        2. Check if JoFotara integration is enabled
        3. If enabled, call submit_to_jofotara() for each posted invoice
        4. Handle any exceptions gracefully to avoid blocking invoice posting
        
        Returns:
            Result from parent action_post() method
            
        Validates Requirements: 3.1
        """
        import logging
        _logger = logging.getLogger(__name__)
        
        # Step 1: Call parent action_post() to perform standard validation
        result = super(AccountMove, self).action_post()
        
        # Step 2 & 3: Check if JoFotara integration is enabled and submit
        for move in self:
            # Only process customer invoices (out_invoice and out_refund)
            if move.move_type in ('out_invoice', 'out_refund'):
                try:
                    # Check if integration is enabled
                    jofotara_enabled = self.env['ir.config_parameter'].sudo().get_param(
                        'fatora_integration.enabled', 'False'
                    )
                    
                    if jofotara_enabled.lower() == 'true':
                        _logger.info(f"Triggering JoFotara submission for invoice {move.name}")
                        # Call submit_to_jofotara() if enabled
                        move.submit_to_jofotara()
                    else:
                        _logger.debug(f"JoFotara integration disabled, skipping submission for invoice {move.name}")
                        # Update status to disabled if integration is not enabled
                        move.write({'jofotara_status': 'disabled'})
                
                except Exception as e:
                    # Step 4: Handle any exceptions gracefully
                    # We don't want JoFotara submission failures to block invoice posting
                    error_message = f"JoFotara submission error for invoice {move.name}: {str(e)}"
                    _logger.error(error_message, exc_info=True)
                    
                    # Update invoice status to failed
                    try:
                        move.write({
                            'jofotara_status': 'failed',
                            'jofotara_error_message': error_message
                        })
                        
                        # Post error message to chatter
                        move.message_post(
                            body=f"JoFotara submission encountered an error: {str(e)}",
                            subject="JoFotara Submission Error"
                        )
                    except Exception as write_error:
                        _logger.error(f"Failed to update invoice status: {write_error}")
        
        return result
    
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
    
    def _get_jofotara_invoice_type(self):
        """
        Determine the invoice type (B2B, B2C, or B2G) based on the partner.
        
        Returns:
            str: 'B2B', 'B2C', or 'B2G'
            
        Validates Requirements: 3.5
        """
        self.ensure_one()
        
        # Check if partner is a government entity
        # In Odoo, this could be determined by a custom field or tag
        # For now, we'll use a simple heuristic based on partner type
        if self.partner_id.is_company:
            # Check if it's a government entity (could be determined by tags or custom field)
            # For this implementation, we'll check if partner has 'government' in tags
            if any('government' in tag.name.lower() for tag in self.partner_id.category_id):
                return 'B2G'
            else:
                return 'B2B'
        else:
            # Individual customer
            return 'B2C'
    
    def _prepare_customer_info(self, invoice_type):
        """
        Prepare customer information based on invoice type.
        
        For B2B and B2G transactions, full customer details including tax ID are required.
        For B2C transactions, minimal information is needed.
        
        Args:
            invoice_type (str): 'B2B', 'B2C', or 'B2G'
            
        Returns:
            dict: Customer information formatted for JoFotara API
            
        Validates Requirements: 3.2, 3.3
        """
        self.ensure_one()
        
        customer_info = {
            'name': self.partner_id.name or 'Cash Customer',
        }
        
        # For B2B and B2G, include full details
        if invoice_type in ('B2B', 'B2G'):
            customer_info.update({
                'tax_id': self.partner_id.vat or '',
                'address': self.partner_id.street or '',
                'city': self.partner_id.city or '',
                'country': self.partner_id.country_id.code or 'JO'
            })
        else:
            # For B2C, minimal information
            customer_info.update({
                'tax_id': '',
                'address': '',
                'city': '',
                'country': 'JO'
            })
        
        return customer_info
    
    def _prepare_invoice_lines(self):
        """
        Prepare invoice line items for JoFotara submission.
        
        Each line includes description, quantity, unit price, discount, tax rate,
        tax amount, and line total.
        
        Returns:
            list: List of formatted invoice lines
            
        Validates Requirements: 3.2, 3.3
        """
        self.ensure_one()
        
        lines = []
        line_number = 1
        
        for line in self.invoice_line_ids.filtered(lambda l: not l.display_type):
            # Calculate tax rate and amount
            tax_rate = 0.0
            tax_amount = 0.0
            
            if line.tax_ids:
                # Get the first tax (assuming single tax per line for simplicity)
                # In a more complex scenario, you might need to handle multiple taxes
                tax = line.tax_ids[0]
                tax_rate = float(tax.amount)
                tax_amount = float(line.price_total - line.price_subtotal)
            
            # Calculate discount amount if applicable
            discount = 0.0
            if line.discount:
                discount = float(line.price_unit * line.quantity * line.discount / 100.0)
            
            line_data = {
                'line_number': line_number,
                'description': line.name or line.product_id.name or 'Product/Service',
                'quantity': float(line.quantity),
                'unit_price': float(line.price_unit),
                'discount': discount,
                'tax_rate': tax_rate,
                'tax_amount': tax_amount,
                'line_total': float(line.price_total)
            }
            
            lines.append(line_data)
            line_number += 1
        
        return lines
    
    def _store_jofotara_attachments(self, payload, response):
        """
        Store JoFotara request/response data as attachments for compliance archival.
        
        This method creates attachments for:
        1. Request payload (JSON)
        2. API response (JSON)
        3. QR code image (if available)
        
        Attachments are linked to the invoice record and retained for audit purposes.
        
        Args:
            payload (dict): The request payload sent to JoFotara
            response (dict): The response received from JoFotara API
            
        Validates Requirements: 11.3, 11.5, 16.1, 16.2, 16.3, 16.4, 16.5
        """
        self.ensure_one()
        
        import json
        import base64
        from datetime import datetime
        import logging
        _logger = logging.getLogger(__name__)
        
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            
            # Store request payload as JSON attachment
            if payload:
                request_json = json.dumps(payload, indent=2, ensure_ascii=False)
                request_attachment = self.env['ir.attachment'].create({
                    'name': f'jofotara_request_{timestamp}.json',
                    'type': 'binary',
                    'datas': base64.b64encode(request_json.encode('utf-8')),
                    'res_model': 'account.move',
                    'res_id': self.id,
                    'mimetype': 'application/json',
                    'description': f'JoFotara API request for invoice {self.name}'
                })
                _logger.info(f"Stored request payload attachment for invoice {self.name}: {request_attachment.id}")
            
            # Store API response as JSON attachment
            if response:
                response_json = json.dumps(response, indent=2, ensure_ascii=False)
                response_attachment = self.env['ir.attachment'].create({
                    'name': f'jofotara_response_{timestamp}.json',
                    'type': 'binary',
                    'datas': base64.b64encode(response_json.encode('utf-8')),
                    'res_model': 'account.move',
                    'res_id': self.id,
                    'mimetype': 'application/json',
                    'description': f'JoFotara API response for invoice {self.name}'
                })
                _logger.info(f"Stored response attachment for invoice {self.name}: {response_attachment.id}")
            
            # Store QR code image as separate attachment (if available in response)
            if response and response.get('success') and response.get('qr_code'):
                try:
                    # QR code is already base64 encoded from the API
                    qr_code_data = response.get('qr_code')
                    
                    # If it's a string, encode it; if it's already bytes, use as-is
                    if isinstance(qr_code_data, str):
                        qr_code_binary = base64.b64decode(qr_code_data)
                        qr_code_base64 = qr_code_data
                    else:
                        qr_code_binary = qr_code_data
                        qr_code_base64 = base64.b64encode(qr_code_binary).decode('utf-8')
                    
                    qr_attachment = self.env['ir.attachment'].create({
                        'name': f'jofotara_qr_code_{timestamp}.png',
                        'type': 'binary',
                        'datas': qr_code_base64,
                        'res_model': 'account.move',
                        'res_id': self.id,
                        'mimetype': 'image/png',
                        'description': f'JoFotara QR code for invoice {self.name}'
                    })
                    _logger.info(f"Stored QR code attachment for invoice {self.name}: {qr_attachment.id}")
                except Exception as qr_error:
                    _logger.warning(f"Failed to store QR code attachment for invoice {self.name}: {qr_error}")
        
        except Exception as e:
            _logger.error(f"Failed to store JoFotara attachments for invoice {self.name}: {e}", exc_info=True)
            # Don't raise exception - attachment storage failure shouldn't block the submission
    
    def submit_to_jofotara(self):
        """
        Submit invoice to JoFotara API for validation.
        
        This method orchestrates the complete submission workflow:
        1. Check if integration is enabled
        2. Validate invoice using JoFotaraValidator
        3. Update status to "Submitting"
        4. Prepare payload using _prepare_jofotara_payload()
        5. Submit via JoFotaraAPIClient
        6. Process response using JoFotaraQRHandler
        7. Update invoice with QR code and status
        8. Log transaction using audit logger
        9. Handle errors and update status accordingly
        10. Store request/response as attachments for compliance
        
        Returns:
            dict: {'success': bool, 'message': str}
            
        Validates Requirements: 3.1, 3.7, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1, 11.3, 11.5
        """
        self.ensure_one()
        
        # Import helper classes
        from ..lib.jofotara_api_client import JoFotaraAPIClient
        from ..lib.jofotara_validator import JoFotaraValidator
        from ..lib.jofotara_qr_handler import JoFotaraQRHandler
        
        import logging
        _logger = logging.getLogger(__name__)
        
        try:
            # Step 1: Check if integration is enabled
            jofotara_enabled = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.enabled', 'False'
            )
            
            if jofotara_enabled.lower() != 'true':
                _logger.info(f"JoFotara integration is disabled for invoice {self.name}")
                self.write({
                    'jofotara_status': 'disabled'
                })
                return {
                    'success': False,
                    'message': 'JoFotara integration is disabled'
                }
            
            # Step 2: Validate invoice using JoFotaraValidator
            _logger.info(f"Validating invoice {self.name} for JoFotara submission")
            validator = JoFotaraValidator()
            validation_result = validator.validate_invoice(self)
            
            if not validation_result['valid']:
                error_message = '\n'.join(validation_result['errors'])
                _logger.warning(f"Invoice {self.name} validation failed: {error_message}")
                
                self.write({
                    'jofotara_status': 'failed',
                    'jofotara_error_message': f"Validation failed:\n{error_message}"
                })
                
                # Log validation failure
                self.env['jofotara.audit.log'].log_api_call(
                    invoice=self,
                    operation='submit_invoice',
                    request={'validation': 'failed'},
                    response=None,
                    success=False,
                    error=error_message
                )
                
                # Post message to chatter
                self.message_post(
                    body=f"JoFotara submission failed - Validation errors:\n{error_message}",
                    subject="JoFotara Validation Failed"
                )
                
                return {
                    'success': False,
                    'message': f"Validation failed: {error_message}"
                }
            
            # Step 3: Update status to "Submitting"
            self.write({
                'jofotara_status': 'submitting',
                'jofotara_submission_date': fields.Datetime.now()
            })
            
            # Post message to chatter
            self.message_post(
                body="Invoice submitted to JoFotara for validation",
                subject="JoFotara Submission"
            )
            
            # Step 4: Prepare payload using _prepare_jofotara_payload()
            _logger.info(f"Preparing payload for invoice {self.name}")
            payload = self._prepare_jofotara_payload()
            
            # Step 5: Submit via JoFotaraAPIClient
            # Get API configuration
            api_endpoint = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.api_endpoint', ''
            )
            company_tax_id = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.company_tax_id', ''
            )
            
            # Get authentication credentials (Client ID and Secret Key)
            client_id = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.client_id', ''
            )
            encrypted_secret = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.client_secret', ''
            )
            
            # Decrypt Secret Key
            client_secret = ''
            if encrypted_secret:
                settings = self.env['res.config.settings'].create({})
                client_secret = settings._decrypt_token(encrypted_secret)
            
            # Check configuration
            if not api_endpoint or not client_id or not client_secret or not company_tax_id:
                error_message = "JoFotara configuration incomplete. Please configure API endpoint, Client ID, Secret Key, and company tax ID."
                _logger.error(error_message)
                
                self.write({
                    'jofotara_status': 'failed',
                    'jofotara_error_message': error_message
                })
                
                # Log configuration error
                self.env['jofotara.audit.log'].log_api_call(
                    invoice=self,
                    operation='submit_invoice',
                    request={'configuration': 'incomplete'},
                    response=None,
                    success=False,
                    error=error_message
                )
                
                # Post message to chatter
                self.message_post(
                    body=f"JoFotara submission failed - {error_message}",
                    subject="JoFotara Configuration Error"
                )
                
                return {
                    'success': False,
                    'message': error_message
                }
            
            # Initialize API client
            _logger.info(f"Submitting invoice {self.name} to JoFotara API")
            api_client = JoFotaraAPIClient(
                api_endpoint=api_endpoint,
                client_id=client_id,
                client_secret=client_secret,
                company_tax_id=company_tax_id
            )
            
            # Submit invoice
            response = api_client.submit_invoice(payload)
            
            # Step 6: Process response
            if response.get('success'):
                # Step 7: Process QR code using JoFotaraQRHandler
                _logger.info(f"Processing QR code for invoice {self.name}")
                qr_handler = JoFotaraQRHandler()
                
                qr_data = {
                    'image': response.get('qr_code', ''),
                    'text': response.get('qr_text', '')
                }
                
                qr_result = qr_handler.process_qr_code(qr_data)
                
                if qr_result['valid']:
                    # Update invoice with QR code and status
                    self.write({
                        'jofotara_status': 'validated',
                        'jofotara_qr_code': qr_result['qr_code_binary'],
                        'jofotara_qr_text': qr_result['qr_text'],
                        'jofotara_validation_date': fields.Datetime.now(),
                        'jofotara_istd_reference': response.get('reference', ''),
                        'jofotara_error_message': False
                    })
                    
                    _logger.info(f"Invoice {self.name} successfully validated by ISTD")
                    
                    # Store request/response as attachments for compliance archival
                    self._store_jofotara_attachments(payload, response)
                    
                    # Post success message to chatter
                    self.message_post(
                        body=f"Invoice validated by ISTD - QR code received\nReference: {response.get('reference', '')}",
                        subject="JoFotara Validation Successful"
                    )
                    
                    # Step 8: Log successful transaction
                    self.env['jofotara.audit.log'].log_api_call(
                        invoice=self,
                        operation='submit_invoice',
                        request=payload,
                        response=response,
                        success=True
                    )
                    
                    return {
                        'success': True,
                        'message': f"Invoice successfully validated by ISTD. Reference: {response.get('reference', '')}"
                    }
                else:
                    # QR code validation failed
                    error_message = qr_result.get('error', 'Invalid QR code format')
                    _logger.warning(f"QR code validation failed for invoice {self.name}: {error_message}")
                    
                    self.write({
                        'jofotara_status': 'failed',
                        'jofotara_error_message': f"QR code validation failed: {error_message}"
                    })
                    
                    # Log QR validation failure
                    self.env['jofotara.audit.log'].log_api_call(
                        invoice=self,
                        operation='submit_invoice',
                        request=payload,
                        response=response,
                        success=False,
                        error=error_message
                    )
                    
                    # Post message to chatter
                    self.message_post(
                        body=f"JoFotara submission failed - QR code validation error: {error_message}",
                        subject="JoFotara QR Validation Failed"
                    )
                    
                    return {
                        'success': False,
                        'message': f"QR code validation failed: {error_message}"
                    }
            else:
                # Step 9: Handle errors and update status accordingly
                error_message = response.get('error', 'Unknown error occurred')
                _logger.error(f"Invoice {self.name} submission failed: {error_message}")
                
                self.write({
                    'jofotara_status': 'failed',
                    'jofotara_error_message': error_message
                })
                
                # Log failed submission
                self.env['jofotara.audit.log'].log_api_call(
                    invoice=self,
                    operation='submit_invoice',
                    request=payload,
                    response=response,
                    success=False,
                    error=error_message
                )
                
                # Post error message to chatter
                self.message_post(
                    body=f"JoFotara submission failed - {error_message}",
                    subject="JoFotara Submission Failed"
                )
                
                return {
                    'success': False,
                    'message': error_message
                }
        
        except Exception as e:
            # Handle unexpected exceptions
            error_message = f"Unexpected error during JoFotara submission: {str(e)}"
            _logger.error(error_message, exc_info=True)
            
            self.write({
                'jofotara_status': 'failed',
                'jofotara_error_message': error_message
            })
            
            # Log exception
            try:
                self.env['jofotara.audit.log'].log_api_call(
                    invoice=self,
                    operation='submit_invoice',
                    request={'error': 'exception'},
                    response=None,
                    success=False,
                    error=error_message
                )
            except Exception as log_error:
                _logger.error(f"Failed to log exception: {log_error}")
            
            # Post error message to chatter
            try:
                self.message_post(
                    body=f"JoFotara submission failed - {error_message}",
                    subject="JoFotara Submission Error"
                )
            except Exception as msg_error:
                _logger.error(f"Failed to post message: {msg_error}")
            
            return {
                'success': False,
                'message': error_message
            }
    
    def retry_jofotara_submission(self):
        """
        Retry failed JoFotara submission.
        
        This method allows users to manually retry invoice submissions that have failed.
        It resets the error state and calls submit_to_jofotara() again.
        
        The method:
        1. Resets the error message
        2. Resets the retry count (tracked in audit logs)
        3. Posts a retry message to the chatter
        4. Calls submit_to_jofotara() to attempt submission again
        
        This method is bound to the "Retry Submission" button in the invoice form view,
        which is visible only when jofotara_status is 'failed'.
        
        Returns:
            dict: Result from submit_to_jofotara()
            
        Validates Requirements: 6.5
        """
        self.ensure_one()
        
        import logging
        _logger = logging.getLogger(__name__)
        
        _logger.info(f"Retrying JoFotara submission for invoice {self.name}")
        
        # Get current retry count from audit logs
        retry_count = self.env['jofotara.audit.log'].search_count([
            ('invoice_id', '=', self.id),
            ('operation', '=', 'retry_submission')
        ])
        
        # Step 1 & 2: Reset error message and update status
        self.write({
            'jofotara_error_message': False,
            'jofotara_status': 'not_submitted'
        })
        
        # Step 3: Post retry message to chatter
        self.message_post(
            body=f"Retrying JoFotara submission (attempt {retry_count + 1})",
            subject="JoFotara Retry Submission"
        )
        
        # Log retry attempt
        self.env['jofotara.audit.log'].log_api_call(
            invoice=self,
            operation='retry_submission',
            request={'retry_count': retry_count + 1},
            response=None,
            success=None,  # Will be determined by submit_to_jofotara
            error=None
        )
        
        # Step 4: Call submit_to_jofotara() again
        result = self.submit_to_jofotara()
        
        _logger.info(f"Retry submission result for invoice {self.name}: {result.get('success')}")
        
        return result
    
    def action_batch_submit_jofotara(self):
        """
        Batch submit selected invoices to JoFotara.
        
        This method is called from the server action in the invoice list view.
        It allows users to select multiple invoices and submit them all at once.
        
        The method:
        1. Validates that invoices are selected
        2. Filters invoices to only include customer invoices (out_invoice, out_refund)
        3. Checks that the batch size doesn't exceed 100 invoices
        4. Submits each invoice sequentially
        5. Tracks success and failure counts
        6. Displays a summary message to the user
        
        Returns:
            dict: Action to display a notification message with the summary
            
        Validates Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6
        """
        import logging
        _logger = logging.getLogger(__name__)
        
        # Step 1: Validate that invoices are selected
        if not self:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('No Invoices Selected'),
                    'message': _('Please select at least one invoice to submit to JoFotara.'),
                    'type': 'warning',
                    'sticky': False,
                }
            }
        
        # Step 2: Filter invoices to only include customer invoices
        customer_invoices = self.filtered(
            lambda inv: inv.move_type in ('out_invoice', 'out_refund') and 
                       inv.state == 'posted'
        )
        
        if not customer_invoices:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('No Valid Invoices'),
                    'message': _('Please select posted customer invoices (out_invoice or out_refund) to submit to JoFotara.'),
                    'type': 'warning',
                    'sticky': False,
                }
            }
        
        # Step 3: Check batch size limit (max 100 invoices)
        if len(customer_invoices) > 100:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Batch Size Limit Exceeded'),
                    'message': _('You can only submit up to 100 invoices at once. You selected %d invoices. Please reduce your selection.') % len(customer_invoices),
                    'type': 'danger',
                    'sticky': True,
                }
            }
        
        _logger.info(f"Starting batch submission of {len(customer_invoices)} invoices to JoFotara")
        
        # Step 4 & 5: Submit each invoice sequentially and track results
        success_count = 0
        failed_count = 0
        skipped_count = 0
        
        for invoice in customer_invoices:
            try:
                # Skip invoices that are already validated
                if invoice.jofotara_status == 'validated':
                    _logger.info(f"Skipping invoice {invoice.name} - already validated")
                    skipped_count += 1
                    continue
                
                # Submit invoice
                _logger.info(f"Submitting invoice {invoice.name} to JoFotara")
                result = invoice.submit_to_jofotara()
                
                if result.get('success'):
                    success_count += 1
                    _logger.info(f"Invoice {invoice.name} submitted successfully")
                else:
                    failed_count += 1
                    _logger.warning(f"Invoice {invoice.name} submission failed: {result.get('message')}")
            
            except Exception as e:
                # Step 5: Continue processing remaining invoices if one fails
                failed_count += 1
                error_message = f"Error submitting invoice {invoice.name}: {str(e)}"
                _logger.error(error_message, exc_info=True)
                
                # Update invoice status
                try:
                    invoice.write({
                        'jofotara_status': 'failed',
                        'jofotara_error_message': error_message
                    })
                except Exception as write_error:
                    _logger.error(f"Failed to update invoice status: {write_error}")
        
        # Step 6: Display summary message
        _logger.info(f"Batch submission completed: {success_count} successful, {failed_count} failed, {skipped_count} skipped")
        
        # Build summary message
        summary_lines = []
        summary_lines.append(_('Batch submission completed:'))
        summary_lines.append(_('• Successfully submitted: %d') % success_count)
        summary_lines.append(_('• Failed: %d') % failed_count)
        if skipped_count > 0:
            summary_lines.append(_('• Skipped (already validated): %d') % skipped_count)
        summary_lines.append(_('• Total processed: %d') % len(customer_invoices))
        
        summary_message = '\n'.join(summary_lines)
        
        # Determine notification type based on results
        if failed_count == 0:
            notification_type = 'success'
            title = _('Batch Submission Successful')
        elif success_count == 0:
            notification_type = 'danger'
            title = _('Batch Submission Failed')
        else:
            notification_type = 'warning'
            title = _('Batch Submission Completed with Errors')
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': title,
                'message': summary_message,
                'type': notification_type,
                'sticky': True,
            }
        }
