# MCP and Copilot access for product and project management

**Epic:** [#633](https://<scrubbed-url-domain>/markheydon/solo-dev-board/issues/633)  
**Prerequisite:** [Product portfolio epic #632](https://<scrubbed-url-domain>/markheydon/solo-dev-board/issues/632)  
**State:** Roadmap only; not implementation-ready  
**Method:** [Spec Kit spec of specs](https://<scrubbed-url-domain>/spec-kit/how-to/spec-of-specs.html)

## Intent

Expose a **bounded product and delivery-project management capability** from Solo Dev Board to AI assistants. Offer a portable MCP interface to compatible clients and a supported Microsoft 365 Copilot integration/plugin. Both reuse SDB's application services and security model; neither should duplicate GitHub business logic or require direct GitHub access from the AI client.

## Slices

| ID | Slice | Intent | In scope / boundary | Depends on | Status | Spec |
| --- | --- | --- | --- | --- | --- | --- |
| AI-01 | Bounded application capability contract | Define shared read/write operations and DTOs for products, dependencies, repositories, projects, resources and focus. | No MCP transport or general GitHub admin. | Relevant PORT slices | Not specified | TBD |
| AI-02 | Read-only MCP tools | Expose product/project/focus lookup and work context to MCP clients. | No mutations, no code/PR administration. | AI-01 | Not specified | TBD |
| AI-03 | Authorised MCP mutations | Manage product records, links, relationships and focus with validation and permissions. | No arbitrary GitHub issue, repo or board writes. | AI-01, AI-02 | Not specified | TBD |
| AI-04 | Remote access and identity | Provide a secure, supported remote endpoint and operator isolation while retaining local development. | No assumption local MCP is reachable from cloud Copilot. | AI-02 | Not specified | TBD |
| AI-05 | Microsoft 365 Copilot integration/plugin | Implement the currently supported Copilot integration using the same capabilities. | Validate plugin/agent/connector format and licensing at spec time; do not assume MCP alone is enough. | AI-01, AI-04; AI-03 for writes | Not specified | TBD |
| AI-06 | Cross-client acceptance and guidance | Verify consistent reads/writes, permissions, errors and deployment with an MCP client and Microsoft 365 Copilot. | No autonomous general-purpose agent platform. | AI-02 through AI-05 | Not specified | TBD |

## Example acceptance walk

- Ask an MCP-compatible agent and Microsoft 365 Copilot to list products and the linked delivery outcomes for **Better FreeAgent Projects**.
- Both can explain BFAP's relationship to FreeAgent C# Library and Turpinverse, list linked repositories, and identify the deliberately selected current-focus outcome.
- Both can read available work from a linked GitHub Project without inventing or copying tasks.
- An authorised user can request a narrow reversible mutation such as linking a GitHub Project or adding a folder URL, and receive a truthful confirmation.
- An unauthorised user cannot read another operator's private portfolio or cause changes; failures and unavailable GitHub resources are explicit.

## Decisions for individual specifications

1. Confirm the current Microsoft 365 Copilot plugin/agent/connector path, tenant availability, licensing and MCP interoperability. The requirement is a working Copilot integration, not a predetermined packaging format.
2. Choose a remote MCP transport and identity/authorisation approach; local development does not imply remote accessibility.
3. Define least-privilege operations, mutation confirmation policy, audit/redaction and rate limits.
4. Test private user-owned GitHub Projects v2 access with the existing GitHub App/PAT constraints (#293).
5. Preserve existing PAT-only local and hosted sign-in paths; keep MCP optional.

## Deferred

Full SDB feature exposure, code edits, unrestricted GitHub administration, document-management connectors, general autonomous agent orchestration, and unsupervised destructive changes.

## Spec Kit workflow

For each selected slice, create its own feature directory and run `/speckit.specify`, `/speckit.plan`, `/speckit.tasks`, then bounded `/speckit.implement`. Update this roadmap with the spec link and status. Do not implement the whole epic as one feature.
