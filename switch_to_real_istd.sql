-- Switch from localhost to real ISTD endpoint
-- Run this to connect to the official Jordan government e-invoicing system

UPDATE ir_config_parameter 
SET value = 'https://backend-test.jofotara.gov.jo/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

-- Verify the change
SELECT key, value 
FROM ir_config_parameter 
WHERE key = 'fatora_integration.api_endpoint';
