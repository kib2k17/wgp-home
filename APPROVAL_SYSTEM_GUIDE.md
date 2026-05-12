# Approval System - How It Works

## 📋 Overview

The Approval System allows **SWO (Social Welfare Officers)** and **Compliance Officers** to request approval from **Super Users/Administrators** for specific actions (like archiving beneficiaries). The system tracks these requests and provides a workflow for reviewing and processing them.

---

## 🔄 Complete Workflow

### **Step 1: Notification Creation** 
*When SWO or Compliance Officers need approval*

```python
# Example: Creating an ApprovalNotification (typically done in SWO/Compliance views)
from beneficiaries.models import ApprovalNotification
from accounts.models import User

# SWO creates a notification
ApprovalNotification.objects.create(
    approval_type='SWO',
    beneficiary=beneficiary_instance,
    notification_details='Beneficiary has moved out of area. Requesting archive approval.',
    requested_by=request.user,  # The SWO officer
    status='PENDING'
)

# Compliance creates a notification
ApprovalNotification.objects.create(
    approval_type='COMPLIANCE',
    beneficiary=beneficiary_instance,
    notification_details='Beneficiary has been absent for 3 consecutive sessions.',
    requested_by=request.user,  # The Compliance officer
    status='PENDING'
)
```

**What happens:**
- A new `ApprovalNotification` record is created in the database
- Status is automatically set to `'PENDING'`
- `requested_at` timestamp is automatically recorded
- The notification is linked to the specific beneficiary

---

### **Step 2: Dashboard Display**
*Super User sees pending approvals*

When a Super User logs in and views the **Admin Dashboard** (`/administrator/dashboard/`):

1. **Dashboard queries the database:**
   ```python
   pending_swo_approvals = ApprovalNotification.objects.filter(
       approval_type='SWO',
       status='PENDING'
   ).count()
   
   pending_compliance_approvals = ApprovalNotification.objects.filter(
       approval_type='COMPLIANCE',
       status='PENDING'
   ).count()
   ```

2. **Cards display the counts:**
   - **Yellow card** shows SWO pending count
   - **Red card** shows Compliance pending count
   - Numbers update in real-time

3. **Clicking "Review Approvals"** takes you to `/administrator/approve-notifications/`

---

### **Step 3: Review Page**
*Super User reviews all pending notifications*

**URL:** `/administrator/approve-notifications/`

**What happens:**
1. System fetches all pending notifications:
   ```python
   swo_notifications = ApprovalNotification.objects.filter(
       approval_type='SWO',
       status='PENDING'
   ).order_by('-requested_at')
   
   compliance_notifications = ApprovalNotification.objects.filter(
       approval_type='COMPLIANCE',
       status='PENDING'
   ).order_by('-requested_at')
   ```

2. **Filter tabs** allow viewing:
   - **SWO Approvals only** (`?type=swo`)
   - **Compliance Approvals only** (`?type=compliance`)
   - **All Approvals** (`?type=all` or default)

3. **Each notification card shows:**
   - Beneficiary name and ID
   - Barangay
   - Notification details
   - Who requested it and when
   - "Review" button

---

### **Step 4: Process Approval**
*Super User approves or rejects*

**URL:** `/administrator/approve-notifications/<notification_id>/`

**When Super User clicks "Review":**

1. **View displays:**
   - Full beneficiary information
   - Complete notification details
   - Request information (who, when)
   - Approve/Reject form with notes field

2. **Super User makes decision:**

   **Option A: APPROVE**
   ```python
   # When "Approve" button is clicked:
   notification.status = 'APPROVED'
   notification.approved_by = request.user  # The Super User
   notification.approved_at = timezone.now()
   notification.approval_notes = notes_from_form
   notification.save()
   
   # Beneficiary is automatically archived:
   beneficiary.is_archived = True
   beneficiary.archived_at = timezone.now()
   beneficiary.archived_by = request.user
   beneficiary.archive_reason = ArchiveReason.SWO_APPROVED  # or COMPLIANCE_APPROVED
   beneficiary.status = 'ARCHIVED'
   beneficiary.save()
   ```

   **Option B: REJECT**
   ```python
   # When "Reject" button is clicked:
   notification.status = 'REJECTED'
   notification.approved_by = request.user
   notification.approved_at = timezone.now()
   notification.approval_notes = notes_from_form
   notification.save()
   # Beneficiary remains unchanged
   ```

---

### **Step 5: Results**

**After Approval:**
- ✅ Notification status changes to `APPROVED`
- ✅ Beneficiary is archived (if approved)
- ✅ Archive reason is set (`SWO_APPROVED` or `COMPLIANCE_APPROVED`)
- ✅ Dashboard counts decrease automatically
- ✅ Success message displayed

**After Rejection:**
- ❌ Notification status changes to `REJECTED`
- ❌ Beneficiary remains active (not archived)
- ✅ Dashboard counts decrease
- ✅ Success message displayed

---

## 📊 Data Model Relationships

```
ApprovalNotification
├── approval_type (SWO or COMPLIANCE)
├── beneficiary (ForeignKey → Beneficiary)
├── notification_details (Text)
├── status (PENDING, APPROVED, REJECTED)
├── requested_by (ForeignKey → User) - SWO/Compliance Officer
├── requested_at (DateTime)
├── approved_by (ForeignKey → User) - Super User
├── approved_at (DateTime)
└── approval_notes (Text)

Beneficiary
├── is_archived (Boolean)
├── archived_at (DateTime)
├── archived_by (ForeignKey → User)
└── archive_reason (TextChoice)
```

---

## 🎯 Key Features

### **1. Real-Time Counts**
- Dashboard cards show live counts of pending approvals
- Counts update immediately after processing

### **2. Filtering**
- View SWO, Compliance, or All approvals
- Easy navigation between different types

### **3. Audit Trail**
- Tracks who requested approval
- Tracks who approved/rejected
- Records timestamps for all actions
- Stores approval notes/comments

### **4. Automatic Archiving**
- When approved, beneficiary is automatically archived
- Archive reason is set based on approval type
- No manual archiving needed

### **5. Status Tracking**
- Clear status indicators (Pending, Approved, Rejected)
- Color-coded badges for easy identification

---

## 🔧 How to Create Notifications (For Developers)

### **In SWO Views:**
```python
from beneficiaries.models import ApprovalNotification, Beneficiary

def create_swo_notification(beneficiary_id, details, user):
    beneficiary = Beneficiary.objects.get(id=beneficiary_id)
    ApprovalNotification.objects.create(
        approval_type='SWO',
        beneficiary=beneficiary,
        notification_details=details,
        requested_by=user,
        status='PENDING'
    )
```

### **In Compliance Views:**
```python
from beneficiaries.models import ApprovalNotification, Beneficiary

def create_compliance_notification(beneficiary_id, details, user):
    beneficiary = Beneficiary.objects.get(id=beneficiary_id)
    ApprovalNotification.objects.create(
        approval_type='COMPLIANCE',
        beneficiary=beneficiary,
        notification_details=details,
        requested_by=user,
        status='PENDING'
    )
```

---

## 📍 URLs & Routes

| URL | View | Purpose |
|-----|------|---------|
| `/administrator/dashboard/` | `admin_dashboard` | Shows approval counts |
| `/administrator/approve-notifications/` | `approve_notifications` | Lists all pending approvals |
| `/administrator/approve-notifications/<id>/` | `process_approval` | Process individual approval |

---

## ✅ Summary

1. **SWO/Compliance** creates notification → Status: `PENDING`
2. **Dashboard** shows count → Super User sees notification
3. **Super User** reviews → Clicks "Review Approvals"
4. **Super User** processes → Approves or Rejects
5. **System** updates → Notification status changes, beneficiary archived (if approved)
6. **Dashboard** refreshes → Count decreases

The entire workflow is tracked, auditable, and automated! 🎉

