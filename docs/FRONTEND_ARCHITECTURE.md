# Frontend Architecture - CivicFix / GrievanceIQ

## Architecture Directory Structure

```
client/
├── src/
│   ├── assets/              # Images, static media
│   ├── components/
│   │   ├── complaints/      # ActivityTimeline.jsx
│   │   ├── dashboard/       # Sidebar.jsx, DashboardNavbar.jsx
│   │   └── ProtectedRoute.jsx
│   ├── context/
│   │   └── AuthContext.jsx  # JWT state & role context
│   ├── data/
│   │   └── citizenDashboard.js
│   ├── layouts/
│   │   ├── AdminLayout.jsx  # Admin portal wrapper & mobile drawer
│   │   └── DashboardLayout.jsx # Citizen portal wrapper
│   ├── pages/
│   │   ├── admin/           # AdminDashboard.jsx, AdminComplaints.jsx, AdminComplaintDetails.jsx, OfficerPerformanceDashboard.jsx, etc.
│   │   ├── citizen/         # CitizenDashboard.jsx, CreateComplaint.jsx, ComplaintDetails.jsx, MyComplaints.jsx, etc.
│   │   ├── officer/         # OfficerDashboard.jsx, OfficerComplaintDetails.jsx
│   │   ├── Home.jsx
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   └── Unauthorized.jsx
│   ├── services/            # Axios API clients (api.js, admin.js, complaints.js, officer.js)
│   ├── App.jsx              # React Router definitions
│   └── main.jsx
├── package.json
└── vite.config.js
```

## Key Architectural Principles
- **Routing & Protection**: React Router v6 paired with `ProtectedRoute` enforcing role restrictions (`citizen`, `officer`, `admin`).
- **State Management**: React Context (`AuthContext`) combined with local component state and Axios interceptors for automatic Bearer token injection.
- **Styling**: Tailwind CSS v4 with custom utility tokens matching the CivicFix design system.
- **Visualizations**: Recharts for administrative and officer performance analytics.
