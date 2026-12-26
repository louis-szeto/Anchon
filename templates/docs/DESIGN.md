# Design & UX Principles (DESIGN.md)

## Visual & Interaction Standards
- **Clarity first**: Clear hierarchy, accessible contrast (WCAG AA/AAA), zero layout shift.
- **Error states**: Every failure state must preserve user input and offer a clear, actionable retry path.
- **No silent mutations**: Destructive UI actions require explicit confirmation.

## Component & Architecture Boundaries
- Use designated design-system primitives; ban ad-hoc inline styles or footgun lifecycle hooks (e.g., raw `useEffect` for data fetching).
- Visual changes must be verified end-to-end via the subsystem `verify` skill (real browser/simulator render check).
