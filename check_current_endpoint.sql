-- Check what endpoint is currently configured in Odoo database
SELECT key, value 
FROM ir_config_parameter 
WHERE key LIKE 'fatora_integration%'
ORDER BY key;
