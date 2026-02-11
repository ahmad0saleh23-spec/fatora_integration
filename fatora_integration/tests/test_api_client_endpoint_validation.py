#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone test for API client endpoint validation.
This test verifies that the API client validates endpoints on initialization.

Tests for Task 11.1: Update API client to use environment-based endpoints
Validates Requirements: 9.1, 9.2
"""

import sys
import os

# Add the module path to sys.path
module_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, module_path)

# Import the API client
from lib.jofotara_api_client import JoFotaraAPIClient


def test_api_client_valid_https_endpoint():
    """Test that API client accepts valid HTTPS endpoints."""
    print("Testing API client with valid HTTPS endpoint...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://api-test.jofotara.gov.jo/v1',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("✅ PASS: API client accepts valid HTTPS endpoint")
        return True
    except Exception as e:
        print(f"❌ FAIL: API client rejected valid HTTPS endpoint: {e}")
        return False


def test_api_client_valid_http_endpoint_for_testing():
    """Test that API client accepts HTTP endpoints for testing."""
    print("Testing API client with HTTP endpoint (for testing)...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='http://localhost:8888',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("✅ PASS: API client accepts HTTP endpoint for testing")
        return True
    except Exception as e:
        print(f"❌ FAIL: API client rejected HTTP endpoint: {e}")
        return False


def test_api_client_rejects_empty_endpoint():
    """Test that API client rejects empty endpoint."""
    print("Testing API client with empty endpoint...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("❌ FAIL: API client should reject empty endpoint")
        return False
    except ValueError as e:
        if 'empty' in str(e).lower():
            print("✅ PASS: API client rejects empty endpoint")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected exception: {e}")
        return False


def test_api_client_rejects_invalid_protocol():
    """Test that API client rejects endpoints with invalid protocol."""
    print("Testing API client with invalid protocol (ftp)...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='ftp://api.jofotara.gov.jo/v1',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("❌ FAIL: API client should reject FTP protocol")
        return False
    except ValueError as e:
        if 'https' in str(e).lower() or 'http' in str(e).lower():
            print("✅ PASS: API client rejects invalid protocol")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected exception: {e}")
        return False


def test_api_client_rejects_endpoint_with_query_params():
    """Test that API client rejects endpoints with query parameters."""
    print("Testing API client with query parameters...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://api.jofotara.gov.jo/v1?key=value',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("❌ FAIL: API client should reject endpoint with query parameters")
        return False
    except ValueError as e:
        if 'query' in str(e).lower():
            print("✅ PASS: API client rejects endpoint with query parameters")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected exception: {e}")
        return False


def test_api_client_rejects_endpoint_with_fragment():
    """Test that API client rejects endpoints with fragments."""
    print("Testing API client with fragment...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://api.jofotara.gov.jo/v1#section',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("❌ FAIL: API client should reject endpoint with fragment")
        return False
    except ValueError as e:
        if 'fragment' in str(e).lower():
            print("✅ PASS: API client rejects endpoint with fragment")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected exception: {e}")
        return False


def test_api_client_rejects_too_short_endpoint():
    """Test that API client rejects endpoints that are too short."""
    print("Testing API client with too short endpoint...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        print("❌ FAIL: API client should reject too short endpoint")
        return False
    except ValueError as e:
        if 'short' in str(e).lower() or 'domain' in str(e).lower():
            print("✅ PASS: API client rejects too short endpoint")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected exception: {e}")
        return False


def test_api_client_production_endpoint():
    """Test that API client accepts production endpoint."""
    print("Testing API client with production endpoint...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://api.jofotara.gov.jo/v1',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        
        # Verify the endpoint is stored correctly
        if client.api_endpoint == 'https://api.jofotara.gov.jo/v1':
            print("✅ PASS: API client accepts and stores production endpoint")
            return True
        else:
            print(f"❌ FAIL: Endpoint not stored correctly: {client.api_endpoint}")
            return False
    except Exception as e:
        print(f"❌ FAIL: API client rejected production endpoint: {e}")
        return False


def test_api_client_test_endpoint():
    """Test that API client accepts test endpoint."""
    print("Testing API client with test endpoint...")
    
    try:
        client = JoFotaraAPIClient(
            api_endpoint='https://api-test.jofotara.gov.jo/v1',
            bearer_token='test_token_12345',
            company_tax_id='1234567890'
        )
        
        # Verify the endpoint is stored correctly
        if client.api_endpoint == 'https://api-test.jofotara.gov.jo/v1':
            print("✅ PASS: API client accepts and stores test endpoint")
            return True
        else:
            print(f"❌ FAIL: Endpoint not stored correctly: {client.api_endpoint}")
            return False
    except Exception as e:
        print(f"❌ FAIL: API client rejected test endpoint: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("Testing API Client Endpoint Validation (Task 11.1)")
    print("Validates Requirements: 9.1, 9.2")
    print("=" * 70)
    print()
    
    tests = [
        test_api_client_valid_https_endpoint,
        test_api_client_valid_http_endpoint_for_testing,
        test_api_client_rejects_empty_endpoint,
        test_api_client_rejects_invalid_protocol,
        test_api_client_rejects_endpoint_with_query_params,
        test_api_client_rejects_endpoint_with_fragment,
        test_api_client_rejects_too_short_endpoint,
        test_api_client_production_endpoint,
        test_api_client_test_endpoint,
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"❌ FAIL: Test raised unexpected exception: {e}")
            results.append(False)
        print()
    
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("✅ All tests passed!")
        print()
        print("Task 11.1 Implementation Summary:")
        print("- ✅ API client validates endpoint format on initialization")
        print("- ✅ Rejects empty endpoints")
        print("- ✅ Rejects invalid protocols (requires HTTP/HTTPS)")
        print("- ✅ Rejects endpoints with query parameters or fragments")
        print("- ✅ Accepts both test and production endpoints")
        print("- ✅ Validates Requirements 9.1 and 9.2")
        return 0
    else:
        print(f"❌ {total - passed} test(s) failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
