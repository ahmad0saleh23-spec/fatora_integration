#!/usr/bin/env python3
"""
Script to update account_move.py with UBL 2.1 XML generation.
This replaces the old JSON payload generation with XML/Base64 encoding.
"""

import re

# Read the current account_move.py file
with open('fatora_integration/models/account_move.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the new _prepare_jofotara_payload method
new_prepare_payload = '''    def _prepare_jofotara_payload(self):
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
        
        return payload'''

# Find and replace the _prepare_jofotara_payload method
# Pattern matches from method definition to the return statement
pattern = r'    def _prepare_jofotara_payload\(self\):.*?return payload'
content = re.sub(pattern, new_prepare_payload, content, flags=re.DOTALL)

print("Updated _prepare_jofotara_payload method")

# Now we need to add the _generate_ubl_xml method after _prepare_jofotara_payload
# and before _get_jofotara_invoice_type

# Read the XML generator code
with open('ubl_xml_generator.py', 'r', encoding='utf-8') as f:
    xml_gen_content = f.read()

# Extract just the _generate_ubl_xml method
xml_gen_method = xml_gen_content.split('def _generate_ubl_xml(self):')[1]
xml_gen_method = 'def _generate_ubl_xml(self):' + xml_gen_method

# Find where to insert (after _prepare_jofotara_payload and before _get_jofotara_invoice_type)
insert_pattern = r'(return payload\n    \n    def _get_jofotara_invoice_type)'
replacement = f'return payload\n    \n    {xml_gen_method}\n    \n    def _get_jofotara_invoice_type'
content = re.sub(insert_pattern, replacement, content)

print("Added _generate_ubl_xml method")

# Write the updated content back
with open('fatora_integration/models/account_move.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully updated account_move.py with UBL 2.1 XML generation!")
