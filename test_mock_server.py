#!/usr/bin/env python3
"""
Test script to verify the mock server is working correctly
"""

import requests
import sys

# Mock server URL
BASE_URL = "http://localhost:8080"

# Test credentials
VALID_CLIENT_ID = "test_client_123"
VALID_SECRET_KEY = "test_secret_456"
INVALID_CLIENT_ID = "wrong_client"
INVALID_SECRET_KEY = "wrong_secret"

def test_health():
    """Test health endpoint"""
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("   ✅ Health check passed")
            return True
        else:
            print(f"   ❌ Health check failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health check failed: {str(e)}")
        return False

def test_valid_auth():
    """Test authentication with valid credentials"""
    print("\n2. Testing valid authentication...")
    headers = {
        'Client-Id': VALID_CLIENT_ID,
        'Secret-Key': VALID_SECRET_KEY
    }
    try:
        response = requests.get(f"{BASE_URL}/core/invoices/auth/test", headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Authentication successful")
            print(f"   Response: {data.get('message')}")
            return True
        else:
            print(f"   ❌ Authentication failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Authentication failed: {str(e)}")
        return False

def test_invalid_auth():
    """Test authentication with invalid credentials"""
    print("\n3. Testing invalid authentication...")
    headers = {
        'Client-Id': INVALID_CLIENT_ID,
        'Secret-Key': INVALID_SECRET_KEY
    }
    try:
        response = requests.get(f"{BASE_URL}/core/invoices/auth/test", headers=headers, timeout=5)
        if response.status_code == 401:
            print("   ✅ Invalid credentials correctly rejected")
            return True
        else:
            print(f"   ❌ Expected HTTP 401, got {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Test failed: {str(e)}")
        return False

def test_missing_headers():
    """Test authentication with missing headers"""
    print("\n4. Testing missing authentication headers...")
    try:
        response = requests.get(f"{BASE_URL}/core/invoices/auth/test", timeout=5)
        if response.status_code == 401:
            print("   ✅ Missing headers correctly rejected")
            return True
        else:
            print(f"   ❌ Expected HTTP 401, got {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Test failed: {str(e)}")
        return False

def main():
    print("="*80)
    print("JoFotara Mock Server Test Suite")
    print("="*80)
    
    # Check if server is running
    print("\nChecking if mock server is running...")
    try:
        response = requests.get(BASE_URL, timeout=2)
        print(f"✅ Mock server is running on {BASE_URL}")
    except:
        print(f"❌ Mock server is NOT running on {BASE_URL}")
        print("\nPlease start the mock server first:")
        print("  python test_connection_mock_server.py")
        sys.exit(1)
    
    # Run tests
    results = []
    results.append(("Health Check", test_health()))
    results.append(("Valid Authentication", test_valid_auth()))
    results.append(("Invalid Authentication", test_invalid_auth()))
    results.append(("Missing Headers", test_missing_headers()))
    
    # Summary
    print("\n" + "="*80)
    print("Test Summary")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! Mock server is working correctly.")
        print("\nYou can now test in Odoo:")
        print("  1. Go to Settings → General Settings → JoFotara Integration")
        print("  2. Enable integration")
        print("  3. Enter:")
        print(f"     - Client ID: {VALID_CLIENT_ID}")
        print(f"     - Secret Key: {VALID_SECRET_KEY}")
        print(f"     - API Endpoint: http://localhost:8080/core/invoices")
        print(f"     - Company Tax ID: 1234567890")
        print("  4. Click 'Test Connection'")
        print("  5. Should see: ✅ Successfully connected to JoFotara API")
    else:
        print("\n❌ Some tests failed. Please check the mock server.")
    
    print("="*80 + "\n")

if __name__ == '__main__':
    main()
