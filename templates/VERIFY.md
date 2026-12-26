# Subsystem Verification Playbook (VERIFY.md)

Define how agents boot, exercise, and try to break this service end-to-end before reporting completion.

## 1. Boot & Health Check
- Command to start service/container: `[e.g., docker compose up -d && ./scripts/wait-for-health.sh]`

## 2. Real-Surface Verification Steps
- **Web UI**: Run Playwright / Chrome extension flow against live dev server and capture visual/console evidence.
- **API / Backend**: Execute integration + contract tests against running container with real DB/queue.
- **Mobile**: Build & exercise inside iOS/Android simulator.

## 3. Adversarial Self-Break Checklist
- Test empty inputs, invalid auth tokens, cross-tenant IDs, network timeouts, and double-submit idempotency.
- Attach exact command + output evidence to `DONE.md`.
