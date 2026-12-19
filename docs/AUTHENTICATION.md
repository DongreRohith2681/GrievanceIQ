# Authentication & Authorization - CivicFix / GrievanceIQ

## Overview
CivicFix uses JSON Web Tokens (JWT) for stateless authentication combined with role-based access control (RBAC).

## Authentication Workflow
1. **Registration**: Citizens register via `POST /auth/register`. Passwords are securely hashed using bcrypt (`hash_password`).
2. **Login**: Users authenticate via `POST /auth/login`. Upon successful credential verification, FastAPI generates a JWT signed with an HMAC secret key.
3. **Token Structure**:
   - Payload subject (`sub`): User ID (integer)
   - Payload role (`role`): User role (`citizen`, `officer`, `admin`)
   - Expiration (`exp`): Standard configured session lifespan.

## API Authentication Header
Protected routes require the `Authorization` header with a Bearer token:
```http
Authorization: Bearer <access_token>
```

## Role-Based Access Control (RBAC)
- **Citizen**: Can register, log in, submit complaints, view own complaints, track progress, check duplicates, and request reopening.
- **Officer**: Can view assigned complaints, update progress notes, and transition statuses for authorized grievances.
- **Administrator**: Complete platform access including analytics, all complaints search/filtering, department reassignment, priority management, officer assignment, escalation handling, reopen approvals, and user management.
