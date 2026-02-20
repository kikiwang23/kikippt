<!--
Sync Impact Report
- Version change: (none) → 1.0.0
- Modified principles: N/A (initial fill from template placeholders)
- Added sections: Core Principles (4), Additional Constraints, Development Workflow, Governance
- Removed sections: none
- Templates: plan-template.md ✅ (Constitution Check aligns with 4 principles); spec-template.md ✅ (no principle name refs); tasks-template.md ✅ (task types compatible); commands: N/A
- Follow-up TODOs: none
-->

# AgentSlide Constitution

## Core Principles

### I. Code Quality

- All production code MUST pass project lint/format rules (e.g. ESLint/Prettier for frontend, Ruff/Black for backend) before merge.
- Naming MUST be consistent: domain terms in code match product/PRD language; files and symbols follow repository conventions.
- Public APIs, modules, and non-trivial logic MUST have clear comments or docstrings; complexity MUST be justified or refactored.
- **Rationale**: Maintainability and onboarding depend on readable, consistent, and lint-clean code.

### II. Testing Standards

- New features and contract changes MUST be covered by tests (unit and/or integration as defined per feature).
- Tests MUST be deterministic and independently runnable; flaky tests MUST be fixed or removed.
- Critical paths (auth, payments, data integrity, core user flows) MUST have automated tests before release.
- **Rationale**: Regression prevention and safe refactoring require reliable, scoped test coverage.

### III. User Experience Consistency

- UI and copy MUST align with defined design system and terminology; deviations require documented justification.
- User-facing errors MUST be actionable (clear message and next step); loading and empty states MUST be explicit.
- Accessibility and i18n requirements (where adopted) MUST be met for shipped surfaces.
- **Rationale**: Predictable, coherent UX reduces support burden and builds trust.

### IV. Performance Requirements

- Performance goals (e.g. p95 latency, throughput, bundle size, LCP) MUST be stated per feature or service and verified in CI or release gates where feasible.
- Regressions beyond agreed thresholds MUST be triaged before merge or explicitly accepted with a tracked follow-up.
- Resource usage (memory, CPU, external calls) MUST be bounded for key operations; N+1 and unbounded growth MUST be avoided.
- **Rationale**: Performance is a product requirement; explicit targets and gates prevent silent degradation.

## Additional Constraints

- Technology choices MUST align with PROJECT_PRD.md and approved stack (e.g. Next.js/TypeScript frontend, Python/FastAPI backend, python-pptx for PPT).
- Security-sensitive operations (auth, tenant isolation, PII) MUST follow project security guidelines and review.
- Breaking changes to public APIs or data contracts MUST be versioned and documented with migration path.

## Development Workflow

- All PRs/reviews MUST verify compliance with the four Core Principles; violations require explicit waiver and record.
- Feature work MUST trace to a spec/plan; Constitution Check in plan MUST pass before Phase 0 research and after Phase 1 design.
- Test-first or test-along is expected for critical paths; complexity and new dependencies MUST be justified in plan or ADR.

## Governance

- This constitution overrides conflicting local practices; amendments require documented rationale, approval, and version bump.
- Compliance is reviewed at plan and PR stages; unresolved violations MUST be recorded in plan (Complexity Tracking) or in code review.
- For day-to-day implementation, follow README.md and docs/quickstart.md; constitution defines non-negotiable gates.

**Version**: 1.0.0 | **Ratified**: 2025-02-20 | **Last Amended**: 2025-02-20
