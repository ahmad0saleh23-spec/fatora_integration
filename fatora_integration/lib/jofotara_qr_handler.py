# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
JoFotara QR Code Handler

Processes and stores QR codes received from ISTD.
Validates Requirements: 4.1, 4.2, 4.5, 4.6
"""

import base64
import qrcode
import io
import logging
import re

_logger = logging.getLogger(__name__)


class JoFotaraQRHandler:
    """
    Handler for QR code processing.
    
    Responsibilities:
    - Decode base64 QR code images
    - Validate QR code format
    - Generate QR code images if needed
    - Prepare QR codes for storage and printing
    
    QR Code Format:
    Expected format: "ISTD|{tax_id}|{invoice_number}|{date}|{total}|{tax}"
    Example: "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
    """
    
    def process_qr_code(self, qr_data):
        """
        Process QR code from ISTD response.
        
        Args:
            qr_data (dict): {
                'image': str (base64),
                'text': str
            }
            
        Returns:
            dict: {
                'qr_code_binary': bytes,
                'qr_text': str,
                'valid': bool,
                'error': str (optional, if validation fails)
            }
        """
        try:
            if not qr_data:
                _logger.error("QR data is empty or None")
                return {
                    'qr_code_binary': None,
                    'qr_text': '',
                    'valid': False,
                    'error': 'QR data is empty'
                }
            
            qr_text = qr_data.get('text', '')
            qr_image_base64 = qr_data.get('image', '')
            
            # Validate QR text format
            if not self.validate_qr_format(qr_text):
                _logger.warning(f"Invalid QR code format: {qr_text}")
                return {
                    'qr_code_binary': None,
                    'qr_text': qr_text,
                    'valid': False,
                    'error': 'Invalid QR code format'
                }
            
            # Decode QR image if provided
            qr_code_binary = None
            if qr_image_base64:
                try:
                    qr_code_binary = self.decode_base64_image(qr_image_base64)
                except Exception as e:
                    _logger.warning(f"Failed to decode QR image, will generate new one: {e}")
                    # If decoding fails, generate QR image from text
                    qr_code_binary = self.generate_qr_image(qr_text)
            else:
                # No image provided, generate from text
                _logger.info("No QR image provided, generating from text")
                qr_code_binary = self.generate_qr_image(qr_text)
            
            _logger.info(f"Successfully processed QR code: {qr_text[:50]}...")
            return {
                'qr_code_binary': qr_code_binary,
                'qr_text': qr_text,
                'valid': True
            }
            
        except Exception as e:
            _logger.error(f"Error processing QR code: {e}", exc_info=True)
            return {
                'qr_code_binary': None,
                'qr_text': qr_data.get('text', '') if qr_data else '',
                'valid': False,
                'error': str(e)
            }
    
    def validate_qr_format(self, qr_text):
        """
        Validate QR code text format.
        
        Expected format: "ISTD|{tax_id}|{invoice_number}|{date}|{total}|{tax}"
        Example: "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
        
        Args:
            qr_text (str): QR code text content
            
        Returns:
            bool: True if format is valid
        """
        if not qr_text or not isinstance(qr_text, str):
            _logger.debug("QR text is empty or not a string")
            return False
        
        # Split by pipe delimiter
        parts = qr_text.split('|')
        
        # Must have exactly 6 parts
        if len(parts) != 6:
            _logger.debug(f"QR text has {len(parts)} parts, expected 6")
            return False
        
        # First part must be "ISTD"
        if parts[0] != 'ISTD':
            _logger.debug(f"QR text does not start with 'ISTD', got: {parts[0]}")
            return False
        
        # Second part (tax_id) should be numeric and non-empty
        if not parts[1] or not parts[1].strip():
            _logger.debug("Tax ID is empty")
            return False
        
        # Third part (invoice_number) should be non-empty
        if not parts[2] or not parts[2].strip():
            _logger.debug("Invoice number is empty")
            return False
        
        # Fourth part (date) should match date format YYYY-MM-DD
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, parts[3]):
            _logger.debug(f"Date format invalid: {parts[3]}")
            return False
        
        # Fifth and sixth parts (total and tax) should be numeric (with optional decimal)
        amount_pattern = r'^\d+(\.\d{1,2})?$'
        if not re.match(amount_pattern, parts[4]):
            _logger.debug(f"Total amount format invalid: {parts[4]}")
            return False
        
        if not re.match(amount_pattern, parts[5]):
            _logger.debug(f"Tax amount format invalid: {parts[5]}")
            return False
        
        _logger.debug(f"QR format validation passed for: {qr_text}")
        return True
    
    def decode_base64_image(self, base64_str):
        """
        Decode base64 QR code image.
        
        Args:
            base64_str (str): Base64 encoded image
            
        Returns:
            bytes: Decoded image data
            
        Raises:
            ValueError: If base64 string is invalid
        """
        if not base64_str or not isinstance(base64_str, str):
            raise ValueError("Base64 string is empty or invalid")
        
        try:
            # Remove any whitespace and newlines
            base64_str = base64_str.strip()
            
            # Remove data URI prefix if present (e.g., "data:image/png;base64,")
            if ',' in base64_str and base64_str.startswith('data:'):
                base64_str = base64_str.split(',', 1)[1]
            
            # Decode base64 string
            image_data = base64.b64decode(base64_str)
            
            if not image_data:
                raise ValueError("Decoded image data is empty")
            
            _logger.debug(f"Successfully decoded base64 image ({len(image_data)} bytes)")
            return image_data
            
        except Exception as e:
            _logger.error(f"Failed to decode base64 image: {e}")
            raise ValueError(f"Invalid base64 image data: {e}")
    
    def generate_qr_image(self, qr_text):
        """
        Generate QR code image from text.
        
        Args:
            qr_text (str): QR code text content
            
        Returns:
            bytes: QR code image data (PNG format)
            
        Raises:
            ValueError: If qr_text is empty or invalid
        """
        if not qr_text or not isinstance(qr_text, str):
            raise ValueError("QR text is empty or invalid")
        
        try:
            # Create QR code instance
            qr = qrcode.QRCode(
                version=1,  # Controls size (1 is smallest, auto-adjusts if needed)
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,  # Size of each box in pixels
                border=4,  # Border size in boxes (minimum is 4)
            )
            
            # Add data to QR code
            qr.add_data(qr_text)
            qr.make(fit=True)
            
            # Create image
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to bytes
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='PNG')
            img_bytes = img_buffer.getvalue()
            
            _logger.info(f"Generated QR code image ({len(img_bytes)} bytes) for text: {qr_text[:50]}...")
            return img_bytes
            
        except Exception as e:
            _logger.error(f"Failed to generate QR code image: {e}", exc_info=True)
            raise ValueError(f"Failed to generate QR code: {e}")
