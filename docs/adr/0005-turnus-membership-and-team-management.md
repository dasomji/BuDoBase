# Approval-gated Turnus membership and master-detail management

- Status: accepted design, preserved from the original membership specification and prototype verdict.
- Provenance: [original specification](https://github.com/dasomji/BuDoBase/blob/7dd4dc5f355e6708a05a2cff61c27faba3ac2a7e/docs/specs/turnus-membership-and-team-management.md) and [prototype verdict](https://github.com/dasomji/BuDoBase/blob/7dd4dc5f355e6708a05a2cff61c27faba3ac2a7e/budo_database/frontend/prototypes/NOTES.md).

## Decision and rationale

Registration alone grants no camp access. Membership approves one account for one Turnus and carries Leitung or Teamer authority independently of its descriptive team label. Selected Turnus is working context, revalidated against approved membership. Global Admin uses Django superuser status; staff status alone is not product Admin. This separates identity, selection, and authorization because child records are sensitive.

Approval requires a deliberate human decision and an out-of-band identity check. A plausible email address, join request, or team label is insufficient evidence of identity. The reminder is a defense against impersonation, not automated verification.

The approved Variant C direction groups Turnusse by year in a desktop left rail and shows requests and members together in a detail pane. Mobile uses a horizontal Turnus selector above a single-column detail view. Member actions use person-specific accessible pencil buttons. The scoped translucent card composes the existing card contract without restyling unrelated pages.

## Enforcement and limits

Inspect `budo_database/budo_app/models.py#TurnusMembership`, `budo_database/budo_app/models.py#TurnusJoinRequest`, `budo_database/budo_app/memberships.py`, `budo_database/frontend/src/domains/profiles.jsx` and their owning tests before changing the access boundary. This ADR records the product choice; it is not acceptance evidence for every historical specification checkbox. Open invitation/rewrite work remains in Plane BUDOBASE-18 and BUDOBASE-19.
