# Script to run batch submission wizard view tests
Set-Location "C:\Program Files\Odoo 19.0.20260129\server"

python odoo-bin -c odoo.conf `
    --test-enable `
    --test-tags=jofotara `
    -d areeb `
    --stop-after-init `
    -u fatora_integration `
    --log-level=test 2>&1 | Select-String -Pattern "test_batch_submission_wizard_view|TestBatchSubmissionWizardView|FAIL|ERROR|passed"
