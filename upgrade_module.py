#!/usr/bin/env python3
"""
Upgrade JoFotara Module to Reload XML Views

This script upgrades the fatora_integration module to reload the updated XML views.
"""

import xmlrpc.client

# Odoo connection details
ODOO_URL = 'http://localhost:8069'
ODOO_DB = 'areeb'
ODOO_USERNAME = 'ahmad0saleh23@gmail.com'
ODOO_PASSWORD = input('Enter your Odoo password: ')

def upgrade_module():
    """Upgrade the fatora_integration module"""
    
    print("\n" + "="*80)
    print("Upgrading JoFotara Module")
    print("="*80)
    
    try:
        # Connect to Odoo
        print("\n1. Connecting to Odoo...")
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Authentication failed! Check your password.")
            return False
        
        print(f"✅ Connected as user ID: {uid}")
        
        # Get models proxy
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        
        # Find the module
        print("\n2. Finding fatora_integration module...")
        module_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'ir.module.module', 'search',
            [[['name', '=', 'fatora_integration']]]
        )
        
        if not module_ids:
            print("❌ Module 'fatora_integration' not found!")
            return False
        
        module_id = module_ids[0]
        print(f"✅ Found module ID: {module_id}")
        
        # Get module info
        module_info = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'ir.module.module', 'read',
            [module_id], {'fields': ['name', 'state']}
        )
        
        print(f"   Module: {module_info[0]['name']}")
        print(f"   State: {module_info[0]['state']}")
        
        # Upgrade the module
        print("\n3. Upgrading module...")
        print("   This will reload all Python code and XML views...")
        
        models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'ir.module.module', 'button_immediate_upgrade',
            [[module_id]]
        )
        
        print("✅ Module upgraded successfully!")
        
        print("\n" + "="*80)
        print("✅ SUCCESS! Module upgraded and views reloaded")
        print("="*80)
        print("\nNext steps:")
        print("1. Refresh your browser (Ctrl+F5)")
        print("2. Go to Settings → General Settings")
        print("3. Scroll down to 'JoFotara E-Invoicing Integration' section")
        print("4. Configure the settings and click 'Test Connection'")
        print("\n")
        return True
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("\n" + "="*80)
    print("JoFotara Module Upgrader")
    print("="*80)
    print("\nThis script will upgrade the fatora_integration module to reload")
    print("the updated XML views (removing ISTD endpoint references).")
    print(f"\nOdoo URL: {ODOO_URL}")
    print(f"Database: {ODOO_DB}")
    print(f"Username: {ODOO_USERNAME}")
    
    confirm = input("\nProceed with module upgrade? (yes/no): ")
    
    if confirm.lower() in ['yes', 'y']:
        success = upgrade_module()
        if success:
            print("\n✅ All done! Refresh your browser to see the changes.")
            print("   Settings will appear in: Settings → General Settings")
        else:
            print("\n❌ Upgrade failed. Try manually:")
            print("   1. Go to Odoo → Apps")
            print("   2. Remove 'Apps' filter")
            print("   3. Search 'fatora'")
            print("   4. Click 'Upgrade' button")
    else:
        print("\n❌ Cancelled.")
