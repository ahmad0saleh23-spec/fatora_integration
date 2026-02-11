#!/usr/bin/env python3
"""
Simple Mock Server for Testing JoFotara Connection Button

This mock server simulates the ISTD JoFotara API for testing purposes.
It validates Client-Id and Secret-Key headers and returns appropriate responses.

Usage:
    python test_connection_mock_server.py

Then in Odoo:
    1. Go to Settings → General Settings → JoFotara Integration
    2. Enable integration
    3. Enter:
       - Client ID: test_client_123
       - Secret Key: test_secret_456
       - API Endpoint: http://localhost:8080/core/invoices
       - Company Tax ID: 1234567890
    4. Click "Test Connection"
    5. Should see: ✅ "Successfully connected to JoFotara API"
"""

from flask import Flask, request, jsonify
import base64
from datetime import datetime

app = Flask(__name__)

# Valid test credentials
VALID_CLIENT_ID = "test_client_123"
VALID_SECRET_KEY = "test_secret_456"

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def log_request(method, path, status, message):
    """Log request with colors"""
    color = GREEN if status == 200 else RED if status >= 400 else YELLOW
    timestamp = datetime.now().strftime('%H:%M:%S')
    print(f"{BLUE}[{timestamp}]{RESET} {method:6} {path:40} {color}{status}{RESET} - {message}")


def validate_auth():
    """Validate Client-Id and Secret-Key headers"""
    client_id = request.headers.get('Client-Id')
    secret_key = request.headers.get('Secret-Key')
    
    if not client_id or not secret_key:
        return False, "Missing Client-Id or Secret-Key header"
    
    if client_id != VALID_CLIENT_ID:
        return False, f"Invalid Client-Id: {client_id}"
    
    if secret_key != VALID_SECRET_KEY:
        return False, f"Invalid Secret-Key"
    
    return True, "Authentication successful"


@app.route('/core/invoices/auth/test', methods=['GET', 'POST'])
def auth_test():
    """Authentication test endpoint"""
    is_valid, message = validate_auth()
    
    if is_valid:
        log_request(request.method, '/core/invoices/auth/test', 200, '✅ Auth successful')
        return jsonify({
            'status': 'Valid',
            'message': 'Authentication successful',
            'timestamp': datetime.now().isoformat(),
            'client_id': request.headers.get('Client-Id')
        }), 200
    else:
        log_request(request.method, '/core/invoices/auth/test', 401, f'❌ {message}')
        return jsonify({
            'status': 'Invalid',
            'error': {
                'code': 'AUTH_FAILED',
                'message': message
            }
        }), 401


@app.route('/core/invoices/', methods=['POST'])
def submit_invoice():
    """Invoice submission endpoint"""
    is_valid, message = validate_auth()
    
    if not is_valid:
        log_request('POST', '/core/invoices/', 401, f'❌ {message}')
        return jsonify({
            'status': 'Invalid',
            'error': {
                'code': 'AUTH_FAILED',
                'message': message
            }
        }), 401
    
    # Check if invoice data is present
    data = request.get_json()
    if not data or 'invoice' not in data:
        log_request('POST', '/core/invoices/', 400, '❌ Missing invoice data')
        return jsonify({
            'status': 'Invalid',
            'error': {
                'code': 'MISSING_INVOICE',
                'message': 'Invoice data is required'
            }
        }), 400
    
    # Decode Base64 XML (just to validate it's valid Base64)
    try:
        xml_data = base64.b64decode(data['invoice'])
        log_request('POST', '/core/invoices/', 200, f'✅ Invoice submitted ({len(xml_data)} bytes)')
    except Exception as e:
        log_request('POST', '/core/invoices/', 400, f'❌ Invalid Base64: {str(e)}')
        return jsonify({
            'status': 'Invalid',
            'error': {
                'code': 'INVALID_BASE64',
                'message': f'Invalid Base64 encoding: {str(e)}'
            }
        }), 400
    
    # Return success with mock QR code
    return jsonify({
        'uuid': 'MOCK-UUID-12345',
        'status': 'Valid',
        'qrCode': 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==',
        'reference': 'MOCK-REF-67890',
        'submissionDate': datetime.now().isoformat()
    }), 200


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    log_request('GET', '/health', 200, '✅ Server healthy')
    return jsonify({
        'status': 'healthy',
        'server': 'JoFotara Mock Server',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/', methods=['GET'])
def root():
    """Root endpoint with server info"""
    return jsonify({
        'server': 'JoFotara Mock Server',
        'version': '1.0',
        'endpoints': {
            'auth_test': '/core/invoices/auth/test',
            'submit_invoice': '/core/invoices/',
            'health': '/health'
        },
        'test_credentials': {
            'client_id': VALID_CLIENT_ID,
            'secret_key': VALID_SECRET_KEY
        }
    }), 200


if __name__ == '__main__':
    print("\n" + "="*80)
    print(f"{GREEN}JoFotara Mock Server - Test Connection Button{RESET}")
    print("="*80)
    print(f"\n{BLUE}Server starting on:{RESET} http://localhost:8080")
    print(f"\n{YELLOW}Test Credentials:{RESET}")
    print(f"  Client ID:  {GREEN}{VALID_CLIENT_ID}{RESET}")
    print(f"  Secret Key: {GREEN}{VALID_SECRET_KEY}{RESET}")
    print(f"\n{YELLOW}Endpoints:{RESET}")
    print(f"  Auth Test:  {BLUE}GET/POST http://localhost:8080/core/invoices/auth/test{RESET}")
    print(f"  Submit:     {BLUE}POST http://localhost:8080/core/invoices/{RESET}")
    print(f"  Health:     {BLUE}GET http://localhost:8080/health{RESET}")
    print(f"\n{YELLOW}Odoo Configuration:{RESET}")
    print(f"  1. Go to: Settings → General Settings → JoFotara Integration")
    print(f"  2. Enable integration")
    print(f"  3. Enter:")
    print(f"     - Client ID: {GREEN}{VALID_CLIENT_ID}{RESET}")
    print(f"     - Secret Key: {GREEN}{VALID_SECRET_KEY}{RESET}")
    print(f"     - API Endpoint: {GREEN}http://localhost:8080/core/invoices{RESET}")
    print(f"     - Company Tax ID: {GREEN}1234567890{RESET}")
    print(f"  4. Click {GREEN}Test Connection{RESET}")
    print(f"  5. Should see: {GREEN}✅ Successfully connected to JoFotara API{RESET}")
    print("\n" + "="*80)
    print(f"{YELLOW}Press Ctrl+C to stop the server{RESET}")
    print("="*80 + "\n")
    
    app.run(host='0.0.0.0', port=8080, debug=False)
