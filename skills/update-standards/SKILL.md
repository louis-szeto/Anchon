---
name: update-standards
description: Update Button #2 (/update-standards). Searches latest UI/WCAG, protocol, cybersecurity (OWASP/CIS/AWS), and code-quality standards, updates docs/standards/ and lint/Semgrep rules, re-scans all existing code, and files prioritized follow-up issues.
---

# Update Button #2: Standards Refresh & Retroactive Codebase Re-Scan

Triggered when the Boss runs `/update-standards`.

## Procedure
1. **Search Updated External Standards**: Run fresh web searches for current versions and advisories across Cybersecurity (OWASP Top 10 Web/API/LLM, CIS AWS Foundations, CVEs), Protocols & External Services (refresh every file in `docs/standards/services/*.md`), UI & Accessibility (WCAG, browser/design standards), and Code Quality / Lean 4 toolchains.
2. **Update Repository Standards & Deterministic Rules**: Update `docs/standards/` with dated headers and source URLs, and encode new requirements into Semgrep, Checkov, ESLint/Biome, or Ruff rules in `checks/`.
3. **Retroactive Full-Codebase Re-Scan**: Run updated SAST, SCA, IaC, secret scan, `/no-comments`, and UI/protocol checks across **all previously written code** in the repo.
4. **Generate Audit Report & Follow-Up Issues**: Write `docs/audits/YYYY-MM-DD-standards-audit.md` ranked by severity (`Critical`, `High`, `Medium`, `Low`), group findings into vertical remediation tickets (`AFK` / `HITL`), and ask the Boss which follow-up issues to dispatch.
