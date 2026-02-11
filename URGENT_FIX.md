# URGENT FIX - Odoo Crashed

## Problem
The account_move.py file has syntax errors:
1. Missing indentation in `_generate_ubl_xml()` method
2. Corrupted newline characters

## Quick Fix Steps

### Option 1: Restore from Git (if available)
```bash
cd fatora_integration
git checkout models/account_move.py
```

### Option 2: Manual Fix
The file `fatora_integration/models/account_move.py` needs to be fixed.

**The problem is at line 283** - the method definition is missing proper indentation.

Change this:
```python
    def _generate_ubl_xml(self):
    """
```

To this:
```python
    def _generate_ubl_xml(self):
        """
```

**Also fix lines 526-527** - corrupted newline characters:
```python
lines = [line for line in pretty_xml.split('\n') if line.strip()]
final_xml = '\n'.join(lines)
```

### Option 3: Use the Clean UBL Generator File
Copy the clean version from `ubl_xml_generator.py` and manually integrate it.

## Immediate Action
1. Stop Odoo service
2. Fix the syntax errors in account_move.py
3. Restart Odoo service

## Prevention
Don't use automated Python scripts to modify Python files - they can corrupt the code.
Use manual editing or proper code manipulation tools instead.
