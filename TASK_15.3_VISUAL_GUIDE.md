# Task 15.3 Visual Guide: Batch Action to Invoice List View

## Overview

This visual guide illustrates how the batch submission action works in the invoice list view, showing the user journey from selection to completion.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Invoice List View                            │
│  ┌────────────────────────────────────────────────────────┐    │
│  │ ☑ INV/2025/0001  │ Customer A │ $1,000 │ Not Submitted │    │
│  │ ☑ INV/2025/0002  │ Customer B │ $2,500 │ Not Submitted │    │
│  │ ☑ INV/2025/0003  │ Customer C │ $1,800 │ Not Submitted │    │
│  │ ☐ INV/2025/0004  │ Customer D │ $3,200 │ Validated     │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                   │
│  [Action ▼]  ← User clicks here                                 │
│    ├─ Archive                                                    │
│    ├─ Delete                                                     │
│    └─ Submit to JoFotara  ← User selects this                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Server Action   │
                    │ Validation      │
                    └─────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
            len(records) > 100?         │
                    │                   │
                   YES                 NO
                    │                   │
                    ▼                   ▼
        ┌───────────────────┐   ┌──────────────────┐
        │ Error Notification│   │ Launch Wizard    │
        │ "Batch Size Limit │   │ with selected    │
        │  Exceeded"        │   │ invoices         │
        └───────────────────┘   └──────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Batch Submission       │
                            │ Wizard Opens           │
                            └────────────────────────┘
```

## User Journey Flow

### Step 1: Invoice Selection

```
┌─────────────────────────────────────────────────────────────┐
│ Invoices                                          [+ Create] │
├─────────────────────────────────────────────────────────────┤
│ Filters: ☐ Draft  ☐ Posted  ☐ Not Submitted  ☐ Validated  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ☑ INV/2025/0001  │ Customer A │ $1,000 │ Not Submitted    │
│  ☑ INV/2025/0002  │ Customer B │ $2,500 │ Not Submitted    │
│  ☑ INV/2025/0003  │ Customer C │ $1,800 │ Not Submitted    │
│  ☐ INV/2025/0004  │ Customer D │ $3,200 │ Validated        │
│  ☑ INV/2025/0005  │ Customer E │ $950   │ Failed           │
│                                                               │
│  Selected: 4 invoices                                        │
└─────────────────────────────────────────────────────────────┘
```

**User Action**: Selects invoices using checkboxes

### Step 2: Action Menu

```
┌─────────────────────────────────────────────────────────────┐
│  [Action ▼]  [Print ▼]  [Send & Print ▼]                   │
│    │                                                          │
│    ├─ Archive                                                │
│    ├─ Delete                                                 │
│    ├─ Duplicate                                              │
│    ├─ Export                                                 │
│    └─ Submit to JoFotara  ← Click here                      │
└─────────────────────────────────────────────────────────────┘
```

**User Action**: Clicks "Action" dropdown and selects "Submit to JoFotara"

### Step 3A: Batch Size Validation (> 100 invoices)

```
┌─────────────────────────────────────────────────────────────┐
│  ⚠️  Batch Size Limit Exceeded                         [×]  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  You can only submit up to 100 invoices at once.            │
│  You selected 150 invoices.                                 │
│  Please reduce your selection.                               │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

**System Response**: Shows error notification (sticky, red)

**User Action**: Reduces selection and tries again

### Step 3B: Wizard Opens (≤ 100 invoices)

```
┌─────────────────────────────────────────────────────────────┐
│ Submit to JoFotara                                     [×]  │
├─────────────────────────────────────────────────────────────┤
│ [Start Submission]                                           │
│                                                               │
│ Status: ● Draft  ○ In Progress  ○ Done                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│ Invoices:                                                    │
│  INV/2025/0001, INV/2025/0002, INV/2025/0003, INV/2025/0005│
│                                                               │
│ Total Invoices: 4                                            │
│                                                               │
│ ℹ️ Batch Submission Information:                            │
│  • Selected invoices will be submitted sequentially          │
│  • Maximum batch size: 100 invoices                          │
│  • Individual failures will not stop the batch process       │
│  • You will see a detailed summary after completion          │
│                                                               │
├─────────────────────────────────────────────────────────────┤
│                                    [Cancel]                  │
└─────────────────────────────────────────────────────────────┘
```

**User Action**: Reviews selection and clicks "Start Submission"

### Step 4: Processing (In Progress)

```
┌─────────────────────────────────────────────────────────────┐
│ Submit to JoFotara                                     [×]  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│ Status: ○ Draft  ● In Progress  ○ Done                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│ ⚠️ Batch submission in progress...                          │
│    Please do not close this window until complete.          │
│                                                               │
│ Progress:                                                    │
│  ████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  50%     │
│  Processed: 2 / 4                                            │
│  Total: 4                                                    │
│                                                               │
│ Current Status:                                              │
│  Current Invoice: INV/2025/0003                             │
│  Successful: 1                                               │
│  Failed: 1                                                   │
│  Skipped: 0                                                  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

**System Action**: 
- Processes invoices sequentially
- Updates progress bar in real-time
- Shows current invoice being processed
- Updates success/failure counts

### Step 5: Completion (Done)

```
┌─────────────────────────────────────────────────────────────┐
│ Submit to JoFotara                                     [×]  │
├─────────────────────────────────────────────────────────────┤
│ [Close]                                                      │
│                                                               │
│ Status: ○ Draft  ○ In Progress  ● Done                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│ ⚠️ Batch submission completed with errors                   │
│    Some invoices failed to submit. Review error log below.  │
│                                                               │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ [Summary] [Error Log]                                   │ │
│ ├─────────────────────────────────────────────────────────┤ │
│ │                                                           │ │
│ │ Results:                                                  │ │
│ │  Total Invoices: 4                                        │ │
│ │  Successful: 2                                            │ │
│ │  Failed: 1                                                │ │
│ │  Skipped: 1                                               │ │
│ │  Progress: ████████████████████████████████████  100%    │ │
│ │                                                           │ │
│ │ Detailed Summary:                                         │ │
│ │ ═══════════════════════════════════════════════════════  │ │
│ │ Batch Submission Completed                                │ │
│ │ ══════════════════════════════════════════════════════   │ │
│ │                                                           │ │
│ │ Results:                                                  │ │
│ │   • Total invoices: 4                                     │ │
│ │   • Successfully submitted: 2                             │ │
│ │   • Failed: 1                                             │ │
│ │   • Skipped: 1                                            │ │
│ │                                                           │ │
│ │ Success Rate: 50.0%                                       │ │
│ │                                                           │ │
│ │ Errors:                                                   │ │
│ │   • Invoice INV/2025/0005: Validation failed - Missing   │ │
│ │     customer tax ID for B2B transaction                   │ │
│ │                                                           │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                               │
├─────────────────────────────────────────────────────────────┤
│                                              [Close]         │
└─────────────────────────────────────────────────────────────┘
```

**User Action**: Reviews summary and error log, then clicks "Close"

## Code Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ Server Action: action_invoice_batch_submit_jofotara         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Check batch size│
                    │ len(records)    │
                    └─────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                  > 100?               ≤ 100?
                    │                   │
                    ▼                   ▼
        ┌───────────────────┐   ┌──────────────────┐
        │ Return error      │   │ Return wizard    │
        │ notification      │   │ action           │
        │ action            │   │                  │
        └───────────────────┘   └──────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Wizard: default_get()  │
                            │ - Get active_ids       │
                            │ - Filter invoices      │
                            │ - Set defaults         │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ User clicks            │
                            │ "Start Submission"     │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Wizard: submit_batch() │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ _validate_batch()      │
                            │ - Check size           │
                            │ - Check config         │
                            │ - Check enabled        │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Loop through invoices  │
                            └────────────────────────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    │                    │                    │
                    ▼                    ▼                    ▼
        ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
        │ Invoice 1        │ │ Invoice 2        │ │ Invoice N        │
        │ submit_to_       │ │ submit_to_       │ │ submit_to_       │
        │ jofotara()       │ │ jofotara()       │ │ jofotara()       │
        └──────────────────┘ └──────────────────┘ └──────────────────┘
                    │                    │                    │
                    └────────────────────┼────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ _generate_summary()    │
                            │ - Format results       │
                            │ - Show errors          │
                            │ - Calculate rate       │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Update wizard state    │
                            │ to 'done'              │
                            └────────────────────────┘
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ Show summary to user   │
                            └────────────────────────┘
```

## Data Flow

### 1. Server Action → Wizard

```python
# Server Action Code
action = {
    'type': 'ir.actions.act_window',
    'name': 'Submit to JoFotara',
    'res_model': 'jofotara.batch.submit',
    'view_mode': 'form',
    'target': 'new',
    'context': {
        'default_invoice_ids': [(6, 0, records.ids)],  # [1, 2, 3, 5]
        'default_total_count': len(records),            # 4
    }
}
```

### 2. Wizard Initialization

```python
# Wizard: default_get()
active_ids = [1, 2, 3, 5]  # From context
invoices = env['account.move'].browse(active_ids)
filtered = invoices.filtered(lambda inv: 
    inv.move_type in ('out_invoice', 'out_refund') and 
    inv.state == 'posted'
)
# Result: [INV/2025/0001, INV/2025/0002, INV/2025/0003, INV/2025/0005]
```

### 3. Processing Loop

```python
# Wizard: submit_batch()
for invoice in self.invoice_ids:
    # Update current invoice
    self.current_invoice_id = invoice.id
    
    # Process invoice
    result = invoice.submit_to_jofotara()
    
    # Update counts
    if result['success']:
        self.success_count += 1
    else:
        self.failed_count += 1
    
    self.processed_count += 1
    
    # Commit to show progress
    self.env.cr.commit()
```

### 4. Summary Generation

```python
# Wizard: _generate_summary()
summary = f"""
Batch Submission Completed
==================================================

Results:
  • Total invoices: {self.total_count}
  • Successfully submitted: {self.success_count}
  • Failed: {self.failed_count}
  • Skipped: {self.skipped_count}

Success Rate: {(self.success_count / self.total_count) * 100:.1f}%

Errors:
  • Invoice INV/2025/0005: Validation failed
"""
```

## State Transitions

```
┌─────────┐
│  Draft  │  ← Initial state when wizard opens
└────┬────┘
     │ User clicks "Start Submission"
     ▼
┌─────────────┐
│ In Progress │  ← Processing invoices
└──────┬──────┘
       │ All invoices processed
       ▼
┌──────────┐
│   Done   │  ← Shows summary
└──────────┘
```

## Error Handling

### Scenario 1: Batch Size Exceeded

```
User selects 150 invoices
         │
         ▼
Server action checks: len(records) > 100
         │
         ▼
Returns error notification action
         │
         ▼
Odoo displays red notification
         │
         ▼
User reduces selection and tries again
```

### Scenario 2: Individual Invoice Failure

```
Processing invoice 3 of 4
         │
         ▼
submit_to_jofotara() fails
         │
         ▼
Wizard catches exception
         │
         ▼
Increments failed_count
         │
         ▼
Adds error to error_messages list
         │
         ▼
Continues with invoice 4
         │
         ▼
Shows summary with errors
```

## Key Implementation Details

### 1. Server Action Binding

```xml
<field name="binding_model_id" ref="account.model_account_move"/>
<field name="binding_view_types">list</field>
```

This makes the action appear in the "Action" dropdown when viewing the invoice list.

### 2. Context Passing

```python
'context': {
    'default_invoice_ids': [(6, 0, records.ids)],
    'default_total_count': len(records),
}
```

The `default_` prefix tells Odoo to use these values as defaults for the wizard fields.

### 3. Real-time Updates

```python
self.env.cr.commit()  # Commit after each invoice
```

This ensures the UI updates in real-time as invoices are processed.

### 4. Error Resilience

```python
try:
    result = invoice.submit_to_jofotara()
except Exception as e:
    # Log error but continue processing
    error_messages.append(str(e))
    self.failed_count += 1
    continue  # Process next invoice
```

Individual failures don't stop the batch.

## Comparison: Before vs. After

### Before (Task 8.3)

```
User selects invoices
         │
         ▼
Clicks "Submit to JoFotara"
         │
         ▼
Method processes all invoices
         │
         ▼
Shows simple notification:
"Successfully submitted: 3
 Failed: 1
 Total: 4"
         │
         ▼
Done (no details)
```

**Limitations:**
- ❌ No progress tracking
- ❌ No error details
- ❌ Can't cancel
- ❌ No review before submit

### After (Task 15.3)

```
User selects invoices
         │
         ▼
Clicks "Submit to JoFotara"
         │
         ▼
Wizard opens with invoice list
         │
         ▼
User reviews and clicks "Start"
         │
         ▼
Real-time progress bar
         │
         ▼
Shows current invoice
         │
         ▼
Updates counts live
         │
         ▼
Shows detailed summary
         │
         ▼
Error log tab available
         │
         ▼
User clicks "Close"
```

**Benefits:**
- ✅ Real-time progress tracking
- ✅ Detailed error log
- ✅ Can review before submit
- ✅ Shows current invoice
- ✅ Success rate calculation
- ✅ Better user experience

## Conclusion

Task 15.3 successfully integrates the batch submission wizard (from tasks 15.1 and 15.2) with the invoice list view, providing users with a comprehensive and user-friendly interface for submitting multiple invoices to JoFotara.

The implementation enforces the 100-invoice batch size limit at the server action level, preventing the wizard from even opening if the limit is exceeded, and provides clear error messages to guide users.

---

**Visual Guide Complete** ✅
