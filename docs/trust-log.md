# Trust log

## 2026-12-10 · Kitchen contract v5 migration
- Case: bring the repo to kitchen contract v5 (agent docs, verification toolbox, trust log); merging changes development storage defaults and may trigger a deployment.
- Proposal: the agent's migration gap list and the verification toolbox listed in the PR.
- Decision: Daniel, "Alle aktiven jetzt" (migrate all active repos now), "Pauschal, Abweichungen im PR" (accept each proposed toolbox, objections in the PR) and "Du, nach CI + Review" (the orchestrating agent merges after green CI and a clean cross-family review); T3 thread of 2026-12-10.
- Scope: this migration PR; merged by the orchestrating agent after green CI on the head, a clean cross-family review with nothing weakened, and the deploy check afterwards.
- Rule: none.
- Link: https://github.com/dasomji/BuDoBase/pull/213

## 2026-12-10 · Move open issues to Plane
- Case: one ticket tracker for BuDoBase; preserve open work and its acceptance criteria without implementing it in this migration.
- Proposal: agent; move the four open GitHub issues into Plane Backlog with backlinks and close the originals with Plane links.
- Decision: Daniel, "nur plane. ich bin der einzige der tickets anlegt"; T3 thread of 2026-12-10, migration decision 8.
- Scope: this migration PR and the four issue transfers; the parent disables GitHub Issues only after merge. GitHub #150 → BUDOBASE-16, #128 → BUDOBASE-17, #8 → BUDOBASE-18, #3 → BUDOBASE-19.
- Rule: none.
- Link: https://github.com/dasomji/BuDoBase/pull/213
