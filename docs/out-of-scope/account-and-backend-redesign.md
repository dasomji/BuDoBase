# Broader account and backend redesign

Decider: agent: gpt-6.1-sol, high, Codex in T3 Code, preserving the original accepted design rather than authorizing new product work.

This migration does not replace Django accounts, implement organisation tenancy, add automatic identity verification, grant Leitung promotion powers, implement invitations/MFA/social login, or restyle unrelated screens. Those changes need independent acceptance criteria because they broaden the sensitive access boundary or product scope.

The [membership decision](../adr/0005-turnus-membership-and-team-management.md) preserves the original product rationale. The [backend deferral](../adr/0001-backend-rewrite-deferred.md) records a historical time-bounded decision; its expiry is not approval for a rewrite. A backend direction requires renewed scope approval. Dark mode remains outside the [frontend decision](../adr/0002-frontend-design-system.md).
