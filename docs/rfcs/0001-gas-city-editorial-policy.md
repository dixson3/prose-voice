# RFC 0001 — Editorial policy for selected Gas City rigs

| Field | Value |
| --- | --- |
| Status | Proposed |
| Date | 2026-12-20 |
| Discussion and implementation | [Issue #1 and its sub-issues](https://github.com/dixson3/prose-voice/issues/1) |
| Baseline | [prose-voice at a531a6c](https://github.com/dixson3/prose-voice/tree/a531a6ce18454bd0a9659b0568bf5211ccdfef47) and [Gas City 1.5.3](https://github.com/gastownhall/gascity/tree/v1.5.3) |
| Scope | Skill distribution, rig activation, document selection and review workflows |

## Summary

A contributor should be able to ask an agent to update a reader guide without also asking it to load the project's writing rules. The same city may host a second project with a different audience and a third project that has no editorial policy. Each rig chooses whether to participate, which documents to cover and when review is required.

Keep the standalone `prosevoice` skill. Share its editorial instructions and Python support package with two Gas City packs. A city import supplies commands and diagnostics. A rig import activates the policy and supplies reviewers and formulas. A city administrator connects the two through a one-time prompt configuration.

This RFC describes proposed behavior. The command names, pack paths and policy file below are design choices for review. They are not part of the current release.

## Why the current skill needs an adapter

The [skill](https://github.com/dixson3/prose-voice/blob/a531a6ce18454bd0a9659b0568bf5211ccdfef47/skills/prosevoice/SKILL.md) coordinates twelve specialist prompts. Its [Python helper](https://github.com/dixson3/prose-voice/tree/a531a6ce18454bd0a9659b0568bf5211ccdfef47/skills/prosevoice/scripts/prosevoice_lib) resolves guidance, prepares artifact paths, merges Harper policy, runs lint, fingerprints premises and checks source markers and planned visuals. Its JSON results already distinguish success, evaluated blockers and operational errors.

Today the companion rule reminds an agent to load the skill for narrative essays. Automatic edits are limited to essays identified in the task or conventional `ESSAY.md` and `ESSAY-<number>.md` files. A project can have complete `VOICE.md` and `AUDIENCE.md` guides and still have no automatically selected technical documents. Expanding the global trigger to every Markdown file would also review instructions, generated reports and unrelated notes.

The design separates three decisions. The rig selects the policy. The policy selects the document profile. The controlling workflow decides whether a review must pass before delivery.

## Distribution and ownership

| Proposed location | Responsibility |
| --- | --- |
| `skills/prosevoice/` | Standalone skill, interactive writing rules and installation compatibility |
| `gascity/pack.toml` | Schema 2 city pack, imported under `pv` |
| `gascity/commands/` | `gc pv check`, `resolve`, `guidance`, `lint` and `ready` adapters over the shared helper |
| `gascity/doctor/` | Check installation, policy, dependencies and guide provenance for participating rigs |
| `gascity/template-fragments/` | A short routing fragment named `pv-router` |
| `gascity/assets/` | Packaged helper and editorial resources for the pinned release |
| `gascity/roles/pack.toml` | Schema 2 rig pack, imported under `pvroles` only on participating rigs |
| `gascity/roles/template-fragments/` | Activation instructions named `pv-active` |
| `gascity/roles/skills/prosevoice/` | The skill for providers that install the rig's skill catalog |
| `gascity/roles/agents/` and `formulas/` | Rig-scoped editorial roles and DRAFT, REVIEW and READY workflows |
| `<worktree>/.prosevoice/` | Project guidance, configuration, optional document policy and disposable review cache |

Maintain one source for the reviewer prompts, templates, Harper policy, helper and write-authority rules. Assemble installable copies from the same release and test them from isolated directories. A pack fetched from a Git subdirectory must work without access to a sibling source checkout. Resolve resources relative to the installed package or `GC_PACK_DIR`. Resolve documents and guidance against the target worktree, even when the command starts at city headquarters.

## Activation and isolation

1. Import the city pack in the city's root `pack.toml`. Add `pv-router` once to `[agent_defaults].append_fragments` in `city.toml`, preserving existing fragments. An imported pack's own defaults apply to its agent hierarchy. Existing sibling roles need the city-level connection.
2. Add `[rigs.imports.pvroles]` to each participating rig. Keep it out of `[defaults.rig.imports]`. Pin the two packs to compatible releases.
3. Have `pv-router` require a real rig context before asking `templateFirst` for `pv-active`. A missing fragment produces no instructions. The rig guard matters because Gas City can expose the union of pack directories to a city-scoped agent. A city session acting on an explicitly selected rig resolves that target before requesting editorial work.
4. In the active fragment, instruct writers to resolve the document profile and load the applicable guidance before drafting. A routed worker must claim its bead first. Exclude control infrastructure and prevent editorial reviewers from recursively starting reviews. Give a cold reader only the ordered text and the resolved reader persona.
5. For narrower adoption, use city `[[patches.agent]]` entries with `rig`, a qualified role name and `inject_fragments_append` in place of the shared default. Plain Markdown prompts and sessions that suppress the startup prompt need explicit coverage checks.

For example, suppose `manual` imports `pvroles` and `tools` does not. The same implementation worker updating `docs/guides/start.md` in `manual` receives that project's reader guidance. In `tools` it receives no implicit editorial instruction. A global skill installation or a usable user guide cannot opt `tools` in. Explicit standalone invocation remains available.

The existing companion rule and installer must recognize managed contexts and binding-qualified skill names. Avoid duplicate activation when a user installation and a rig installation coexist. Do not rewrite a user's global instructions during pack installation.

### Provider assumption

Assume rig providers will support automatic skill installation. Use the installed skill as the normal path. Skill discovery, installation and invocation are separate checks. A catalog listing alone cannot establish that a worker can load the skill.

Limit delivery mitigations to **subprocess, Kubernetes and ACP**. For subprocess, check whether the actual worktree already has the skill. For Kubernetes, check from inside the worker container. For ACP, check what the session can access through its host. When installation is unavailable in one of these environments, allow an accessible pack command to supply the pinned instructions and resources. Avoid host-only paths. If neither path is available, report the limitation and hold required reviews. Other providers use the normal installation contract.

## Document policy

Keep the strict version 1 `.prosevoice/config.json` contract. Introduce an optional, separately versioned `.prosevoice/documents.json` for ordered path rules, exclusions, profile selection, review level and project guidance requirements. Match worktree-relative paths. Apply exclusions before the first matching inclusion. Exclude generated review artifacts even with adjacent sidecars. Outside the managed policy, preserve existing standalone essay selection and explicit requests.

| Example scope | Profile | Review priorities |
| --- | --- | --- |
| `README.md`, `docs/design/**` | Technical explanation | Reader assumptions, precision, structure and terminology |
| `docs/spec/**` | Specification | Ambiguity, stable requirement IDs, normative language and acceptance criteria |
| `docs/ADR/**` | Decision record | Rationale, alternatives and consequences, preserving historical decisions |
| `docs/guides/**` | User guide | Task order, familiar language, accessibility and figure text |
| `docs/operations/**` | Procedure | Prerequisites, exact commands, sequencing and recovery |
| Identified essay or ordered parts | Narrative | Existing persuasive or explanatory review, including `status: idea` handling |
| Instructions, caches, exports, generated plans and logs | Excluded by default | No automatic editorial pass |

The profile selects the relevant audience and checks. Preserve code, identifiers, links, `MUST` and `MUST NOT`, and project-specific documentation conventions. A procedure does not need an opposing argument or publication footnotes.

Resolve `VOICE.md` and `AUDIENCE.md` independently and keep `ILLUSTRATIONS.md` optional. Let a managed project require project-owned guidance. Validate the actual resolved paths, including configured paths, so that a user-level override cannot silently satisfy that requirement. Preserve the existing fallback behavior for standalone use. Run setup diagnostics without seeding or overwriting guides.

## Review and enforcement

| Level | Behavior | Evidence |
| --- | --- | --- |
| Advisory | Writers use the guidance during the task. On-edit findings are report-only. | Findings in the current session |
| Audited | A separate reviewer evaluates covered changes and reports findings to the controlling workflow. | A review record for the inspected revision |
| Required | An executable check verifies the review record before the workflow advances. | A current decision with required checks satisfied or an explicitly authorized exception |

An injected instruction influences agent behavior. A workflow dependency provides enforcement for work that actually passes through that workflow. Direct edits outside it retain the standalone skill's behavior. A universal synchronous edit interceptor is outside this proposal.

### Editorial work

- **DRAFT** runs voice and readability together, followed by applicable source work and grammar. Preserve the inexpensive on-edit path and avoid automatic web research on each change.
- **REVIEW** combines grammar, fact-checking and provenance. Persuasive narratives add red-team and cold-read, then curmudgeon followed by steelman. Explanatory narratives add the argument checks when requested or warranted. Technical profiles select only relevant checks.
- **READY** combines mechanical checks with the applicable editorial reviews, resolves or surfaces outstanding findings and rechecks changed inputs. Conversion and inspection of the requested output remain the final steps.

Independent reviewers report findings. Only the designated writer applies authorized changes, serially. Reviewers may write assigned reports at resolved paths. Preserve protected voice patterns and treat uncertain authorship as user prose. Keep the current restriction on automatic cleanup of newly authored passages within the authoring turn. Review alone grants no authority to commit, publish or change the document.

### Evidence and freshness

Bind the review record to the ordered document set and full content revisions, resolved guide and policy revisions, selected profiles, editorial release, check outcomes, findings and disposition. Record skipped, unavailable and failed checks separately. Record who authorized any exception, what it covers and which revision it applies to. Keep workflow evidence available to the acceptance check independently of disposable local caches.

The existing premise fingerprint describes the title and thesis or opening paragraph. Reuse it only for the curmudgeon and steelman pair under the existing multipart rules. An edit to a later paragraph must invalidate general approval even when the premise is unchanged.

`pv lint` may exit successfully when Harper is unavailable. Inspect the structured result for whether grammar ran and what it found. `pv ready` detects outstanding source markers and unresolved active visual selections. Its success establishes neither factual accuracy nor editorial approval. Required checks must reject missing or stale evidence and distinguish a valid no-covered-changes result from a failed scan.

### Existing build workflows

For a `graph.v2` build, inspect the integrated delivery revision. Select covered changes, run independent review alongside the existing reviewers, include findings in synthesis and send corrections through the existing remediation loop. Revalidate the resulting revision before finalization. A no-covered-changes result should avoid starting model sessions.

The public [build-reviewed-graph formula](https://github.com/dixson3/gascity-momotron/blob/207d1e45f46f53c437fe2c2b9c2dee6614ed0e80/formulas/build-reviewed-graph.formula.toml#L160-L224) and [review expansion](https://github.com/dixson3/gascity-momotron/blob/207d1e45f46f53c437fe2c2b9c2dee6614ed0e80/formulas/reviewed-graph-build-review.formula.toml) illustrate the integration point. Supply an opt-in adapter or documented formula extension. Keep the parent workflow responsible for acceptance and publication. Standalone review formulas serve document-only requests.

## Responsibilities retained by the skill

The skill remains the entry point for direct use outside Gas City, informal drafting requests, guide setup, negotiating substantive edits and checking prose immediately before it appears in chat. Those tasks rely on the current conversation and knowledge of which passages the agent wrote. A later review of a Git diff cannot reliably reconstruct that context.

Keep visual selection, author approval and final format conversion delegated to the appropriate skills and tools. A pack can coordinate those steps and inspect recorded outcomes. It cannot infer consent or verify an unseen export. Keep Markdown as the working source.

## Adoption and verification

Start with shared resources and document selection. Introduce advisory activation in a test city with one participating rig and one control rig. Add an independently styled second participant to test isolation. Inspect rendered prompts, installed skill availability and actual worktree guidance. Exercise explicit invocation, automatic edits, a missing guide, an excluded file, conflicting user guidance and a reviewer that must stay isolated.

Move to audited review once the selected files and suggested edits are appropriate. Enable required review per profile after demonstrating stale-result rejection, explicit exceptions, remediation and a clean no-change path. Verify each of the three fallback environments separately. Removing a rig import must stop new implicit activation without deleting guidance, historical evidence or a user's standalone installation.

## Gas City implementation references

- [Pack schema, import scopes and defaults](https://github.com/gastownhall/gascity/blob/v1.5.3/docs/reference/specs/pack-spec.md)
- [Per-rig fragment lookup and the city-scope fallback](https://github.com/gastownhall/gascity/blob/v1.5.3/internal/config/config.go#L3032-L3079)
- [Prompt construction](https://github.com/gastownhall/gascity/blob/v1.5.3/cmd/gc/template_resolve.go#L363-L415) and [conditional fragment selection](https://github.com/gastownhall/gascity/blob/v1.5.3/cmd/gc/prompt.go#L425-L453)
- [Skill catalog selection](https://github.com/gastownhall/gascity/blob/v1.5.3/cmd/gc/skill_catalog.go) and [installation eligibility in the baseline release](https://github.com/gastownhall/gascity/blob/v1.5.3/cmd/gc/skill_integration.go#L18-L109)
