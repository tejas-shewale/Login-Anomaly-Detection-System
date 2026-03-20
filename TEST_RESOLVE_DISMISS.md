# Test Script for Resolve/Dismiss Alert Functionality

## Testing Steps:

### 1. Open Admin Dashboard
- Navigate to: http://localhost:8080/admin.html
- Login with: username=`admin`, password=`admin123`

### 2. Check Recent Anomaly Alerts Section
You should see a table with columns:
- ID
- User ID
- Timestamp
- Type
- Severity
- Score
- Action
- Status
- **Actions** (with buttons)

### 3. Test Resolve Button
1. Find any alert with Status = "Pending"
2. You should see two buttons:
   - **✓ Resolve** (green)
   - **✗ Dismiss** (red)
3. Click **✓ Resolve** button
4. Confirm the dialog
5. **Expected Result**:
   - Success message appears
   - Table refreshes automatically
   - Alert status changes to "Resolved"
   - Buttons disappear and show "No action needed"

### 4. Test Dismiss Button
1. Find another alert with Status = "Pending"
2. Click **✗ Dismiss** button
3. Enter an optional reason (e.g., "False positive - normal user behavior")
4. Click OK
5. **Expected Result**:
   - Success message appears
   - Table refreshes automatically
   - Alert status changes to "Resolved"
   - Buttons disappear

### 5. Verify Backend Changes
Check the database to confirm alerts were updated:

```python
import sqlite3
conn = sqlite3.connect('backend/login_anomaly_detection.db')
cursor = conn.cursor()

# Show resolved alerts
cursor.execute("""
    SELECT id, user_id, anomaly_type, is_resolved, resolved_by, notes 
    FROM anomaly_alerts 
    WHERE is_resolved = 1
    ORDER BY resolved_at DESC
    LIMIT 10
""")

print("Recently Resolved Alerts:")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, User: {row[1]}, Type: {row[2]}, By: {row[4]}, Notes: {row[5]}")

conn.close()
```

## Expected Console Output:

When you click Resolve/Dismiss, check browser console (F12):
- Should NOT see any errors
- Should see fetch requests to:
  - `http://localhost:5000/api/admin/resolve-alert/<id>`
  - `http://localhost:5000/api/admin/dismiss-alert/<id>`

## Common Issues & Solutions:

### Issue: Buttons don't appear
**Solution**: 
- Refresh the page (Ctrl+F5)
- Clear browser cache
- Check browser console for JavaScript errors

### Issue: "Unauthorized" error
**Solution**: 
- Logout and login again
- Check that you're logged in as `admin`

### Issue: No alerts shown
**Solution**: 
- Login as a regular user (john_doe/password123)
- This will create a medium-risk alert
- Then login as admin to see it

## Backend API Endpoints:

### Resolve Alert
```
POST http://localhost:5000/api/admin/resolve-alert/<alert_id>
Headers:
  Authorization: Bearer <token>
  Content-Type: application/json
Body:
  {
    "notes": "Manually resolved by admin"
  }
```

### Dismiss Alert
```
POST http://localhost:5000/api/admin/dismiss-alert/<alert_id>
Headers:
  Authorization: Bearer <token>
  Content-Type: application/json
Body:
  {
    "notes": "False positive - dismissed by admin. [reason]"
  }
```

## Success Criteria:

✅ Resolve button appears for pending alerts
✅ Dismiss button appears for pending alerts
✅ No buttons for resolved alerts
✅ Clicking Resolve marks alert as resolved
✅ Clicking Dismiss marks alert as resolved with false positive note
✅ Table auto-refreshes after action
✅ Success message displays
✅ Database records updated correctly
✅ No JavaScript errors in console
✅ Authorization token is sent correctly

## Files Modified:

1. **backend/app.py**
   - Added `resolve_alert()` endpoint
   - Added `dismiss_alert()` endpoint
   - Enhanced anomaly type detection
   - Auto-resolution on OTP verification

2. **frontend/admin.html**
   - Added "Actions" column to alerts table

3. **frontend/js/admin.js**
   - Added action buttons in loadAnomalies()
   - Added resolveAlert() function
   - Added dismissAlert() function
   - Fixed API endpoint URLs (API_BASE_URL)
   - Fixed authentication token function (getAuthToken)

## Testing in Production:

When deploying to production:
1. Update `API_BASE_URL` in config.js
2. Use real authentication tokens
3. Add proper CORS headers
4. Implement rate limiting for admin endpoints
5. Add audit logging for all alert resolution actions
