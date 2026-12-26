# Security Principles & Threat Model (SECURITY.md)

*Why this file exists (Boris Cherny): Without an explicit threat model, agents either assume worst-case paranoia and block harmless work, or miss real high-impact boundaries.*

## Assets to Protect
1. **Multi-tenant isolation**: Tenant A must never read, infer, or mutate Tenant B's data.
2. **Credentials & secrets**: Zero hardcoded keys; least-privilege AWS IAM (observe agents are strictly read-only).
3. **Billing & entitlement integrity**: Server-side authoritative state machines (eligible for Lean 4 verified kernel).

## Trust Boundaries & Threat Model
- **Untrusted inputs**: All public HTTP/webhook payloads, user-uploaded files, and LLM/prompt inputs (enforce OWASP Top 10 Web/API/LLM).
- **Trusted internal boundaries**: Authenticated service-to-service calls inside private VPC with verified tenant context.
- **Out-of-scope / accepted risks**: [Document explicitly so agents do not over-engineer harmless internal dev scripts.]

## Mandatory Review Escalation
- Any diff touching auth, tenancy, billing, cryptography, IAM/VPC, or `kernel-lean/` MUST run `/code-review xhigh` and receive Boss approval.
