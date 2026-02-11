-- Update endpoint to localhost mock server for testing
UPDATE ir_config_parameter 
SET value = 'http://localhost:8080/core/invoices'
WHERE key = 'fatora_integration.api_endpoint';

-- Verify the change
SELECT key, value 
FROM ir_config_parameter 
WHERE key = 'fatora_integration.api_endpoint';
