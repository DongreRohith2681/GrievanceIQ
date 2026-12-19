# Complaint Lifecycle - CivicFix / GrievanceIQ

## Flowchart (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> Submitted: Citizen Files Grievance (AI Category Suggestion)
    
    Submitted --> Assigned: Admin Reviews & Assigns Officer
    Submitted --> UnderReview: Initial Screening
    Submitted --> InProgress: Direct Officer Action
    Submitted --> Rejected: Admin Rejects Invalid/Spam Report

    Assigned --> InProgress: Officer Starts Work
    UnderReview --> Assigned: Admin Assigns Officer
    UnderReview --> Rejected: Rejected During Review

    InProgress --> Resolved: Officer Completes & Adds Resolution Notes
    InProgress --> Rejected: Rejected During Work

    Resolved --> Closed: Admin Final Verification & Closure
    Resolved --> InProgress: Citizen Requests Reopen -> Admin Approves

    Closed --> [*]
    Rejected --> [*]
```

## Valid State Transitions
- **Submitted** $\rightarrow$ `Assigned`, `Under Review`, `In Progress`, `Rejected`
- **Assigned** $\rightarrow$ `In Progress`, `Rejected`
- **Under Review** $\rightarrow$ `Assigned`, `In Progress`, `Rejected`
- **In Progress** $\rightarrow$ `Resolved`, `Rejected`
- **Resolved** $\rightarrow$ `Closed`, `In Progress` (via Reopen approval)
- **Closed** $\rightarrow$ `In Progress` (via Reopen approval)
- **Rejected** $\rightarrow$ Terminal
