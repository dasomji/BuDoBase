# Frontend design system

Use the accepted [frontend decision](../../docs/adr/0002-frontend-design-system.md) and [verification toolbox](../../docs/agents/verify.md).
The source defines exact tokens and component APIs; this guide explains how to work within those seams.

## Tokens and fonts

Prefer semantic Tailwind tokens over literal colors and local aliases. Inspect `budo_database/frontend/src/app.css` when choosing a surface or state; changing one token can affect many pages. Keep vendor CSS in its own cascade layer before application utilities. Preserve self-hosted fonts and their license notices (`budo_database/frontend/src/app.css`, `budo_database/frontend/package.json`). Dark mode was not part of the accepted frontend scope.

A table row must remain opaque: translucency allows background illustrations and scrolled columns to show through. Set the row-state custom property through its data attribute so sticky cells receive the same surface; a background class on the row alone does not reach that seam (`budo_database/frontend/src/app.css`, `budo_database/frontend/src/components/ui/table.jsx`). The scoped translucent team-management surface is a separate accepted choice, not permission to restyle every Card ([membership decision](../../docs/adr/0005-turnus-membership-and-team-management.md)).

## Tested token examples

These five examples are a documentation compatibility contract enforced by `budo_database/frontend/src/design-system-contrast.test.js`; their source is `budo_database/frontend/src/app.css`. The remaining token values are read from source rather than copied here.

| Token | Value |
| --- | --- |
| `link` | `#373737` |
| `success` | `#54b958` |
| `destructive` | `#b93f3b` |
| `input` | `#686868` |
| `ring` | `#686868` |

## Shared actions and header

Use the shared `Button` and its native type/form/ARIA semantics. A link uses href; an icon action needs an accessible name and decorative icons hidden from assistive technology. Do not put focus-visible overrides on individual variants: class merging can erase the base ring. Use the responsive icon-size variant for actions that retain text on desktop and become a circle on mobile (`budo_database/frontend/src/components/ui/button.jsx#Button`, `budo_database/frontend/src/components/ui/button.jsx#buttonVariants`).

Declare route actions through the existing header-action seam rather than mounting a second header. Preserve measured header height for sticky controls and viewport-sized layouts; copying a numeric header height creates layout drift (`budo_database/frontend/src/components.jsx#Header`).

## Cards and errors

Compose Card for collapsible content. Keep non-toggling header actions separate, preserve keyboard activation and expand a collapsed error-containing card before focusing its invalid control. Use TranslucentCard only where the accepted feature calls for it (`budo_database/frontend/src/components.jsx#Card`, `budo_database/frontend/src/components.jsx#TranslucentCard`, `budo_database/frontend/src/components.test.jsx`).

Field-addressable errors belong in the owning form: concise summary, inline association, aria-invalid and focus on the first invalid field. Do not duplicate those errors as generic toasts. Transport/action failures need visible recovery, and pending state must clear on failure (`budo_database/frontend/src/components.jsx#NativeForm`, `budo_database/frontend/src/components.jsx#RestForm`, `budo_database/frontend/src/components.test.jsx`).

## Native controls

Use Input, NativeSelect and Textarea for shared native-control styling and semantics; put layout constraints on labels/containers. Keep disabled surfaces distinct from boundary colors and preserve the common focus token. Specialized checkboxes/radios/files/search controls keep their owning contract (`budo_database/frontend/src/components/ui/input.jsx#Input`, `budo_database/frontend/src/components/ui/input.jsx#NativeSelect`, `budo_database/frontend/src/components/ui/input.jsx#Textarea`).

Limitation: the NativeForm form-grid boundary still has an open contrast gap tracked in Plane BUDOBASE-16. The shared-controls tests do not establish that every native form meets the same measured boundary contract.

## Tables

Use Table primitives and TableScroll for editable/custom/in-card/print grids. Supply semantic headers, labels and ordinary table attributes at the call site. Let the wrapper own scrolling; avoid page-wide minimum widths (`budo_database/frontend/src/components/ui/table.jsx`).

Use DataTable for read-only grids with sorting and optional name filtering. Supply stable row IDs and explicit column metadata. The child-name filter is deliberately narrower than arbitrary full-row search; provide filterText if the displayed name comes from a different shape. Avoid generated duplicate DOM IDs. Tall controls must scroll rather than covering rows with a sticky summary (`budo_database/frontend/src/components.jsx#DataTable`, `budo_database/frontend/src/components.test.jsx`).

## Responsive and map work

Use the shared reactive useIsMobile hook and matching CSS boundary; read its constant rather than introducing another breakpoint. Do not copy window-width detection into each page (`budo_database/frontend/src/hooks/use-mobile.js#useIsMobile`).

Map marker changes belong at the shared Google Maps seam. Preserve the icon/state hierarchy, meaningful marker titles, native marker accessibility, the selected location's label and distinct home marker. Keep parkspot routing as an action instead of adding another marker category (`budo_database/frontend/src/components/google-map.jsx`).

Physical mobile browser chrome and nested scroll arbitration require device QA. Measure document/viewport/map bounds before and after browser chrome retracts, isolate the list's scroll boundary, and verify pointer cancellation, focus, reduced motion and keyboard/orientation changes. The source owns the controlled non-modal Drawer, dynamic viewport shell and overscroll boundaries; preserve those seams rather than reviving the historical hand-built sheet (`budo_database/frontend/src/domains/places.jsx#MobileListSheet`, `budo_database/frontend/src/domains/places-map-first.test.jsx`). Limitation: component tests do not establish physical-device browser-chrome behavior.

## Printing

React screen and bespoke paper layouts share page data and business logic. A normal page uses the global print fallback; a distinct same-data arrangement uses a hidden print section in the same page. Reserve a separate route for a different document/workflow. Print through the shared Button after React commits any on-demand data (`budo_database/frontend/src/app.css`, `budo_database/frontend/src/domains/happyCleaning.jsx`).

Keep the global raw print block outside named layers. Normal unlayered declarations override normal utility-layer rules, while important-layer precedence reverses; moving that block into a components layer can silently break paper output. Use Tailwind print utilities for simple local visibility, and raw print CSS for page mechanics and pagination. Never restore server-body injection, hidden legacy print roots, a second Bootstrap print sheet, runtime stylesheet-media changes or duplicated business logic (`budo_database/frontend/src/app.css`, `budo_database/budo_app/templates/react_app.html`).

Before shipping a print change, compare screen and print preview using identical synthetic data and viewports. Old capture records are historical and may be stale; BUDOBASE-17 tracks trustworthy recapture. Do not claim unchanged print output from unit tests alone.

## Verification

Use rendered DOM, roles, ARIA, visible text and user events for behavior rather than class-list snapshots. The shared tests and owning domain tests provide stable seams (`budo_database/frontend/src/components.test.jsx`, `budo_database/frontend/src/domains/profiles.test.jsx`). Browser evidence covers CSS cascade, overflow, narrow/wide layouts and paper pagination. Rebuild the committed bundle and refresh the exposed preview using the [development guide](../../docs/agents/development.md).
