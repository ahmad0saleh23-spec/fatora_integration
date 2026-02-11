-- Update to use REAL ISTD JoFotara API endpoint
-- This will connect to the official Jordan government e-invoicing system

-- Update API endpoint to official ISTD test endpoint
UPDATE ir_config_parameter 
SET value = 'https://backend-test.jofotara.gov.jo/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

-- Clear test credentials (you need to use your REAL credentials from JoFotara portal)
UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_id';

UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.client_secret';

-- Clear test company tax ID (you need to use your REAL tax ID)
UPDATE ir_config_parameter 
SET value = ''
WHERE key = 'fatora_integration.company_tax_id';

-- Set environment to test
UPDATE ir_config_parameter 
SET value = 'test'
WHERE key = 'fatora_integration.environment';

-- Verify the changes
SELECT key, value 
FROM ir_config_parameter 
WHERE key LIKE 'fatora_integration%'
ORDER BY key;
