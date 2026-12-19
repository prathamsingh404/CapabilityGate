# Project state

Phase 2. Core references inspected, extended literature and industry inventories in progress. Scope and trust boundary in docs/adr/001-scope.md. Next implement scaffold, registry, grants, policy and dispatch. No runtime evidence yet.
Phase 003 — Lock local runtime and test dependencies and add cross-platform CI. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Remote CI pending. Next — Implement scoped principals.
Phase 004a — Authenticate opaque expiring sessions and separate tenant roles. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Trusted local bootstrap and clock. Next — Bound delegated authority.
Phase 004b — Limit scoped grants and check every delegated ancestor. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Three delegation edges at most. Next — Implement pure policy evaluator.
Phase 005 — Version and validate restrictive policies separately from dispatch. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Only fixed grammar supported. Next — Exercise real synthetic operations.
Phase 006 — Serialize dispatch, usage and receipts across eight synthetic operations. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Private trusted storage only and no arbitrary networking. Next — Propagate context labels.
Phase 007 — Join actor and task sensitivity and record lineage for successful calls. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Fixed test helper task mismatch. Context overtaint remains possible. Next — Bind and consume one-time approvals.
Phase 008 — Bind consent to canonical action, source version and context under writer lock. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — Redacted arguments require an independent review channel. Next — Verify journal and sign portable evidence.
Phase 009 — Verify journal linkage and export Ed25519 signed decision and outcome evidence. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — External retention of trusted checkpoints required. Next — Confirm stdio MCP interoperability.
