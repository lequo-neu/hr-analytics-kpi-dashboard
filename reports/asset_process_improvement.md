# Process Improvement Report: Asset Collection Workflow

## Current State

Asset return is managed through a manual, disconnected process:

1. Termination event created in HRIS
2. HR manually emails employee with return instructions (T+0)
3. IT creates asset return ticket manually (T+1 to T+3)
4. No automated follow-up or escalation path
5. IT closes ticket after physical inspection

## Pain Points Identified

- No systematic trigger from HRIS to IT when termination is created
- Return deadline tracking is manual and inconsistently applied
- No automated escalation for non-compliant returns beyond 7 days
- Asset records are not always created at time of assignment — missing records found in data
- No financial impact visibility on unreturned assets

## Data Findings

| Metric | Value |
|---|---|
| Overall return rate | Varies by department, several below 90% target |
| Most common delay bucket | 8–30 days (systemic gap) |
| 90+ day delays | Present in all departments |
| Missing asset records | ~5% of terminated employees |

## Recommendations

### 1. Automated Return Reminders (High Impact)
Implement automated email + ticketing reminder triggered from HRIS at:
- T-7 days before expected return (advance notice)
- T+0 (return due date confirmation)
- T+3 days after due date (first escalation)

### 2. Escalation Protocol (High Impact)
Escalate to department manager and HR Business Partner after 30-day delay.
Create mandatory asset audit checklist as part of offboarding workflow.

### 3. Financial Recovery Tracking (Medium Impact)
Integrate asset value tracking into HRIS. Surface unreturned asset value in monthly HR Operations report. Block final paycheck processing confirmation until return is verified.

### 4. System Integration (High Impact)
Connect asset management system directly to Workday offboarding workflow.
Termination event should automatically trigger asset return task creation in IT ticketing system, eliminating manual handoff delay.

## SOP: Asset Return Process (Future State)

1. Termination initiated in Workday
2. Workday automatically triggers IT ticket for asset return (T-7)
3. Automated email sent to employee with return instructions and deadline
4. Return confirmation logged in asset management system
5. IT ticket auto-closes upon confirmation; if not confirmed by T+3, escalation ticket opened to manager
6. Monthly report generated on compliance rate and outstanding returns
7. Finance notified of any unreturned assets after T+30 for recovery action
