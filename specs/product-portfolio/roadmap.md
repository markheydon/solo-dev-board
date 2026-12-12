# Product portfolio, delivery projects and relationships

**Epic:** [#632](https://<scrubbed-url-domain>/markheydon/solo-dev-board/issues/632)  
**State:** Roadmap only; not implementation-ready  
**Method:** [Spec Kit spec of specs](https://<scrubbed-url-domain>/spec-kit/how-to/spec-of-specs.html)

## Intent

Make **Product** the enduring organising entity in Solo Dev Board. Distinguish finite delivery **Projects** (GitHub Projects v2), independent **Products** acting as **Components** of others, GitHub **Repositories**, lightweight linked **Resources**, and **Tasks** (GitHub issues/PRs/project draft issues). GitHub remains the source of truth for delivery; SDB owns product identity, relationships and deliberate focus.

## Slices

| ID | Slice | Intent | In scope / boundary | Depends on | Status | Spec |
| --- | --- | --- | --- | --- | --- | --- |
| PORT-01 | Product identity and lifecycle | Manage enduring products and pre-repo ideas. | Product CRUD and lifecycle only; no journal, feedback or GitHub links. | None | Not specified | TBD |
| PORT-02 | Product–repository associations | Associate 0..n existing GitHub repositories with products. | Linking and navigation; no duplicate repository catalogue or group CRUD. | PORT-01 | Not specified | TBD |
| PORT-03 | Product dependencies and component roles | Model typed, directional product-to-product relationships. | Independent products can act as components; no dependency discovery or ownership hierarchy. | PORT-01 | Not specified | TBD |
| PORT-04 | Delivery project associations | Link GitHub Projects v2 to products and expose finite outcomes. | Shared associations, read-through and deep links; no replacement board or issue store. | PORT-01 | Not specified | TBD |
| PORT-05 | Lightweight resource links | Associate titled URLs with products and projects. | External links including OneDrive/SharePoint folder URLs; no file management. | PORT-01, PORT-04 | Not specified | TBD |
| PORT-06 | Portfolio focus and outcome navigation | Distinguish deliberate current focus from parked work and surface next actions. | Portfolio view over linked outcomes and available GitHub work; no sprint engine or AI ranking. | PORT-02, PORT-03, PORT-04 | Not specified | TBD |

## Example acceptance walk

- Create independent products **Better FreeAgent Projects**, **FreeAgent C# Library**, **Turpinverse**.
- Record BFAP depends on the library; the library uses Turpinverse demonstration data. Do not make either a BFAP child product.
- Link the BFAP application repository to BFAP, and the supporting repositories to their respective products.
- Link two distinct outcomes to BFAP: **Deliver BFAP MVP** and **Complete BFAP Partner Demo**. Both remain legitimate even if one is completed before the other.
- Each linked GitHub Project may contain issues from multiple repositories and internal draft issues; SDB does not copy or publish them.
- Link a OneDrive or SharePoint folder URL to a product or outcome.
- Park one outcome without abandoning its product; identify the current-focus outcome and its next available work.

## Decisions for individual specifications

1. Choose durable, per-operator SDB-owned persistence that works with PAT-only local and hosted sign-in; do not assume SQL or browser localStorage. Record a binding decision.
2. Agree exact product/project many-to-many rules, primary association if any, and orphan/unlinked project behaviour.
3. Keep product lifecycle, project execution state, native issue status and SDB focus selection separate.
4. Handle inaccessible, deleted or renamed GitHub references without leaking data or silently losing links.
5. Preserve existing operations with zero product records; repository groups (#381) remain a separate concept.

## Deferred

Document management and Microsoft Graph file access; journal; feedback registry; research wiki; idea scoring; CRM; duplicate task tracker; team/sprint metrics. MCP/Copilot is a separate epic [#633](https://<scrubbed-url-domain>/markheydon/solo-dev-board/issues/633).

## Spec Kit workflow

For each selected slice, create its own feature directory and run `/speckit.specify`, `/speckit.plan`, `/speckit.tasks`, then bounded `/speckit.implement`. Update this roadmap with its spec link and status. Do not generate all detailed specs or implement all slices in one run.

**Earlier direction:** [#475](https://<scrubbed-url-domain>/markheydon/solo-dev-board/issues/475), [`plan/PRODUCT_OPERATING_SYSTEM.md`](../../plan/PRODUCT_OPERATING_SYSTEM.md).