---
name: api-standards-prefetch
description: Mandatory Stage 0 skill. Before writing code against any external service (AWS, Stripe, databases, auth, third-party APIs), fetches verified current documentation, tests API usage, and writes a reusable code-quality standard doc in docs/standards/services/.
---

# Verified External API & Service Standards Prefetch

Never rely on stale parametric memory for external SDKs, cloud IAM policies, or API schemas.

## Procedure
1. **Inventory external services**: Identify every external service or SDK touched by the current goal (e.g., AWS Bedrock, DynamoDB, Cognito, ECS, Stripe, Resend).
2. **Check cache**: Look in `docs/standards/services/<service>.md`. If missing or older than 30 days (or major SDK version changed), refresh it.
3. **Fetch authoritative docs**: Use Context7 MCP (or live web search against official vendor docs) to confirm exact current SDK package/version, verified method signatures, pagination/idempotency/retry semantics, least-privilege IAM requirements, and known deprecations to ban via lint rules.
4. **Smoke-test usage**: Run a minimal read-only verification test or schema/type check against the installed SDK to prove the API compiles and matches runtime behavior.
5. **Write `docs/standards/services/<service>.md`**: Save a concise standard doc with verified version, approved wrapper pattern, banned anti-patterns, and test commands.
6. **Ask the Boss** if a service introduces new cost tiers, region constraints, or vendor lock-in.
