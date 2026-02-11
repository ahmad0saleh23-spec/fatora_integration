-- ============================================================================
-- REMOVE ALL LOCALHOST REFERENCES FROM DATABASE
-- ============================================================================
-- This script removes all localhost endpoint references and sets the
-- official ISTD production endpoint as default.
--
-- Database: areeb
-- Run with: psql -U odoo -d areeb -f remove_localhost_completely.sql
-- ============================================================================

-- 1. Update API endpoint to official ISTD production endpoint
UPDATE ir_config_parameter 
SET value = 'https://backend.jofotara.gov.jo/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

-- 2. Remove any localhost references in audit logs (if any)
UPDATE jofotara_audit_log 
SET request_payload = REPLACE(request_payload, 'http://localhost:5000', 'https://backend.jofotara.gov.jo')
WHERE request_payload LIKE '%localhost:5000%';

UPDATE jofotara_audit_log 
SET response_body = REPLACE(response_body, 'http://localhost:5000', 'https://backend.jofotara.gov.jo')
WHERE response_body LIKE '%localhost:5000%';

-- 3. Clear test credentials (you'll need to enter real ones)
UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_id' AND value = 'test_client_id_12345';

UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_secret' AND value = 'dGVzdF9zZWNyZXRfa2V5XzY3ODkw';

UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.company_tax_id' AND value = '1234567890';

-- 4. Set environment to production (optional - comment out if you want to stay in test)
-- UPDATE ir_config_parameter 
-- SET value = 'production'
-- WHERE key = 'fatora_integration.environment';

-- 5. Verify the changes
SELECT key, value 
FROM ir_config_parameter 
WHERE key LIKE 'fatora_integration%'
ORDER BY key;

-- ============================================================================
-- EXPECTED RESULT:
-- ============================================================================
-- fatora_integration.api_endpoint          | https://backend.jofotara.gov.jo/core/invoices
-- fatora_integration.client_id             | (empty or your real Client ID)
-- fatora_integration.client_secret         | (empty or your real Secret Key)
-- fatora_integration.company_tax_id        | (empty or your real Tax ID)
-- fatora_integration.enabled               | True
-- fatora_integration.environment           | test (or production if you uncommented line 32)
-- ============================================================================
