# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
JoFotara Invoice Validator

Validates invoice data before submission to ISTD.
To be implemented in Task 5.
"""

import logging

_logger = logging.getLogger(__name__)


class JoFotaraValidator:
    """
    Validator for invoice data before JoFotara submission.
    
    Validates:
    - Required fields presence
    - Tax rates compliance (Jordan: 0%, 4%, 10%, 16%)
    - Invoice totals accuracy
    - Partner information completeness
    """
    
    # Valid Jordan VAT rates
    VALID_TAX_RATES = [0.0, 4.0, 10.0, 16.0]
    
    def validate_invoice(self, invoice):
        """
        Validate invoice data for JoFotara submission.
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            dict: {
                'valid': bool,
                'errors': list of str (validation error messages)
            }
        """
        errors = []
        
        # Check required fields
        missing_fields = self._check_required_fields(invoice)
        if missing_fields:
            errors.extend([f"Missing required field: {field}" for field in missing_fields])
        
        # Validate tax rates
        tax_errors = self._validate_tax_rates(invoice)
        if tax_errors:
            errors.extend(tax_errors)
        
        # Validate totals
        total_errors = self._validate_totals(invoice)
        if total_errors:
            errors.extend(total_errors)
        
        # Validate partner information
        partner_errors = self._validate_partner_info(invoice)
        if partner_errors:
            errors.extend(partner_errors)
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def _check_required_fields(self, invoice):
        """
        Check all required fields are present.
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            list: Missing field names
        """
        missing_fields = []
        
        # Required fields for ISTD submission
        required_fields = {
            'name': 'Invoice number',
            'invoice_date': 'Invoice date',
            'partner_id': 'Customer',
            'invoice_line_ids': 'Invoice lines',
            'amount_total': 'Total amount',
            'amount_tax': 'Tax amount'
        }
        
        for field, display_name in required_fields.items():
            value = getattr(invoice, field, None)
            
            # Check if field exists and has a value
            if value is None:
                missing_fields.append(display_name)
            elif hasattr(value, '__len__') and len(value) == 0:
                missing_fields.append(display_name)
            elif isinstance(value, str) and not value.strip():
                missing_fields.append(display_name)
        
        return missing_fields
    
    def _validate_tax_rates(self, invoice):
        """
        Validate tax rates are ISTD-compliant.
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            list: Invalid tax rate errors
        """
        errors = []
        
        # Check if invoice has lines
        if not invoice.invoice_line_ids:
            return errors
        
        # Check each line's tax rates
        for line_num, line in enumerate(invoice.invoice_line_ids, start=1):
            if not line.tax_ids:
                # Lines without taxes are allowed (0% tax rate)
                continue
            
            for tax in line.tax_ids:
                # Get the tax amount (percentage)
                tax_amount = abs(tax.amount)
                
                # Check if tax rate is valid for Jordan
                if tax_amount not in self.VALID_TAX_RATES:
                    errors.append(
                        f"Invalid tax rate {tax_amount}% on line {line_num}. "
                        f"Valid rates for Jordan: {', '.join(str(r) + '%' for r in self.VALID_TAX_RATES)}"
                    )
        
        return errors
    
    def _validate_totals(self, invoice):
        """
        Verify invoice totals are correctly calculated.
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            list: Calculation errors
        """
        errors = []
        
        # Check if invoice has lines
        if not invoice.invoice_line_ids:
            return errors
        
        # Calculate expected totals from lines
        calculated_subtotal = 0.0
        calculated_tax = 0.0
        
        for line in invoice.invoice_line_ids:
            # Line subtotal (before tax)
            line_subtotal = line.price_subtotal
            calculated_subtotal += line_subtotal
            
            # Line tax amount
            line_tax = line.price_total - line.price_subtotal
            calculated_tax += line_tax
        
        # Calculate expected total
        calculated_total = calculated_subtotal + calculated_tax
        
        # Compare with invoice totals (allow small rounding differences)
        tolerance = 0.01
        
        # Check subtotal (amount_untaxed)
        if hasattr(invoice, 'amount_untaxed'):
            if abs(invoice.amount_untaxed - calculated_subtotal) > tolerance:
                errors.append(
                    f"Invoice subtotal mismatch: expected {calculated_subtotal:.2f}, "
                    f"but invoice shows {invoice.amount_untaxed:.2f}"
                )
        
        # Check tax amount
        if abs(invoice.amount_tax - calculated_tax) > tolerance:
            errors.append(
                f"Invoice tax amount mismatch: expected {calculated_tax:.2f}, "
                f"but invoice shows {invoice.amount_tax:.2f}"
            )
        
        # Check total amount
        if abs(invoice.amount_total - calculated_total) > tolerance:
            errors.append(
                f"Invoice total mismatch: expected {calculated_total:.2f}, "
                f"but invoice shows {invoice.amount_total:.2f}"
            )
        
        return errors
    
    def _validate_partner_info(self, invoice):
        """
        Check partner data completeness for B2B transactions.
        
        Args:
            invoice (account.move): Invoice record
            
        Returns:
            list: Partner information errors
        """
        errors = []
        
        # Check if partner exists
        if not invoice.partner_id:
            return errors  # Already caught by required fields check
        
        partner = invoice.partner_id
        
        # Check partner name
        if not partner.name:
            errors.append("Customer name is required")
        elif isinstance(partner.name, str) and not partner.name.strip():
            errors.append("Customer name is required")
        
        # For B2B transactions, check additional requirements
        # B2B is identified by partner having a VAT/Tax ID
        if partner.vat:
            # B2B transaction - require more detailed information
            
            # Check address
            if not partner.street:
                errors.append("Customer address is required for B2B transactions")
            elif isinstance(partner.street, str) and not partner.street.strip():
                errors.append("Customer address is required for B2B transactions")
            
            # Check city
            if not partner.city:
                errors.append("Customer city is required for B2B transactions")
            elif isinstance(partner.city, str) and not partner.city.strip():
                errors.append("Customer city is required for B2B transactions")
            
            # Check country
            if not partner.country_id:
                errors.append("Customer country is required for B2B transactions")
        
        return errors
