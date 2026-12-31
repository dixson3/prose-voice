# RFC 0002 — Run ProseVoice editorial workflows as reusable EDN processes

| Field | Value |
| --- | --- |
| Status | Proposed |
| Date | 2026-12-29 |
| Discussion and implementation | [Issue #11 and its sub-issues](https://github.com/dixson3/prose-voice/issues/11) |
| Companion proposals | [PIM RFC](https://github.com/dixson3/pim/issues/129) and [Momotron RFC](https://github.com/dixson3/momotron/issues/85) |
| Baseline | [prose-voice a531a6c](https://github.com/dixson3/prose-voice/tree/a531a6ce18454bd0a9659b0568bf5211ccdfef47), [Momotron c3e0965](https://github.com/dixson3/momotron/tree/c3e09656adf409a0d895c9d76bc75a8a71f56315), [PIM 98a48af](https://github.com/dixson3/pim/tree/98a48af550f51aee5c66c7ef9280d3328e76fdf9) |

## Decision requested

Ship an optional, versioned process package for DRAFT, REVIEW and READY. Let Momotron run the package directly or from a larger workflow. Use PIM for durable execution state. Keep the conversational skill and Python command usable independently. A new editorial role, tool or route should ship in a prose-voice release without a corresponding release of either runtime.

Start with a read-only review of a specific Markdown revision. An author should be able to close the initiating session, return to the findings and know exactly which text each reviewer saw. A parent workflow should be able to ask whether those findings still apply before it accepts a delivery.

## What moves

Today the [companion rule](https://github.com/dixson3/prose-voice/blob/a531a6c/skills/prosevoice/PROSEVOICE-PROTOCOL.md) identifies when to load the skill. The caller interprets [SKILL.md](https://github.com/dixson3/prose-voice/blob/a531a6c/skills/prosevoice/SKILL.md), assigns work to [twelve specialists](https://github.com/dixson3/prose-voice/tree/a531a6c/skills/prosevoice/agents), applies permitted changes and reports omissions. The [Python package](https://github.com/dixson3/prose-voice/tree/a531a6c/skills/prosevoice/scripts/prosevoice_lib) already resolves configuration, guides and output paths, merges Harper policy, normalizes tool results, fingerprints premises and checks readiness markers.

| Owner | Responsibility after migration |
| --- | --- |
| Calling skill | Recognize essays and explicit requests, help with setup, resolve ambiguous intent and consent, identify prose written in this turn and check it before showing it. Preserve low-cost on-edit behavior. |
| Prose-voice package | Define EDN entry points and routes, specialist instructions, tool adapters, editorial decisions, artifact rules and evidence validation. Maintain one source for each resource across distributions. |
| Momotron | Pin a trusted package, verify capabilities, supply only authorized inputs, dispatch tools and isolated workers, mediate human decisions, serialize writes and reconcile interrupted effects. |
| PIM | Record process and subject identity, eligible work, claims, attempts, outcomes, decisions and the evidence that justified completion. |
| Parent workflow | Select the required review, decide what blocks delivery and retain the record. A review grants no authority to commit, distribute or publish. |

[The Gas City proposal](https://github.com/dixson3/prose-voice/issues/1) remains independently installable. Reuse its [shared resources](https://github.com/dixson3/prose-voice/issues/2), [document selection](https://github.com/dixson3/prose-voice/issues/3) where applicable and [review record](https://github.com/dixson3/prose-voice/issues/7). Neither adapter should require the other platform. A shared schema or validator should be available from the Python package without installing a city pack.

## What the existing prototype proves

PIM includes a [persuasive essay definition](https://github.com/dixson3/pim/blob/98a48af/examples/review-processes/prosevoice.edn) and [walkthrough](https://github.com/dixson3/pim/blob/98a48af/examples/review-processes/prosevoice.md). Use them as fixtures. That example combines multiple specialists in a single task, calls earlier helper resources and expects a human executor. The current skill permits independent entry at each stage and handles explanatory essays too.

A disposable test with the baseline controller, an EDN store and simulated reviewers validated the example in PIM. Momotron rejected the symbolic role `editor`. Mapping roles to pinned files exposed an undeclared `route` result. Translating the task output contracts to `:accepts` let seven tasks reach the author decision, where the dispatcher rejected `:human`. Moving that decision to a plan gate let approval complete the run and rejection keep it blocked. A separate test routed explanatory and persuasive reviews differently. It also exposed earlier reviewers’ findings to the cold reader and rejected an unregistered `pv-lint` tool. These tests exercised dispatch and state transitions. They did not test live editorial judgment, isolation or rendering quality.

## Invocation and execution

The caller supplies ordered source references and full revisions, stage, trigger, stated or resolved intent, target reader, selected form, requested output, permitted research and explicit edit grants. Resolve the effective guides and policies against the target project. Pin the resources each step actually uses. Keep private content in authorized storage and carry only the necessary references in reusable records. Preserve Markdown and editable sources throughout.

An `idea` remains inactive until the author requests development. A missing required guide on an automatic edit keeps the current silent behavior. An explicit request reports the setup needed. A managed workflow requiring evidence must see an unmet prerequisite even when the interactive caller would stay silent. No path may treat a skipped review as approval.

| Entry | Work and decision |
| --- | --- |
| REVIEW | Run report-only grammar, fact checking and provenance. Persuasive review adds red-team, cold read and the premise challenge. Add argument checks to an explanation when requested or warranted and record the reason. Return findings and conflicting recommendations to the caller. |
| DRAFT | Give voice and readability reviewers the same revision. Then source claims and check the resulting prose. Keep on-edit sourcing local and report-only. Explicit and pre-surface passes add copy editing. |
| READY | Check all parts for source gaps and unresolved planned visuals. Run the applicable full review, apply authorized changes serially and repeat affected checks on the resulting revision. Resolve or explicitly accept outstanding findings before producing and inspecting the requested format. |

A fresh cold reader receives exactly the ordered text and resolved reader persona. Exclude register rules, research, earlier assessments, plan notes and inherited conversation. The steelman deliberately receives the counter-essay. These two cases test both withholding and passing selected outputs. Serial dispatch with isolated contexts is sufficient initially. Enable concurrent readers when the runtime can join the same revision and retain successful siblings through retries.

## Authority and revision changes

Reviewers report findings and may write only assigned reports. One writer applies validated changes against the reviewed base. Preserve protected voice patterns, the exact contextual de-jargon rule and the narrow Harper spelling rule. Footnotes, visuals and substantive changes to operator prose follow the existing approval rules. Treat uncertain authorship as operator prose. A grant for current-turn cleanup expires at the turn boundary. A resumed run needs durable authority for any remaining change.

Record a proposal, target revision, exact scope, actor and disposition for each exception. A revision change invalidates a pending approval. An uncertain write requires reconciliation before retry. Bound remediation rounds and return unresolved findings when the budget expires. Never turn rejection into an automatic approval or a blind retry.

**Example.** Changing a count in paragraph six leaves the title and thesis intact. The premise fingerprint can stay the same and `pv ready` can still succeed. The old general review no longer covers the text. Reuse only the curmudgeon and steelman reports when both match the ordered part set, each premise fingerprint and the existing reuse rules. A malformed report, changed premise, reordered set or explicit rerun requires a new pair.

The durable record identifies source order and full content digests, effective guide and policy revisions, package and tool versions, selected checks, outcomes, findings, resolutions, evidence references and scoped exceptions. Keep acceptance evidence outside the disposable cache. `pv lint` can return success with a skipped check. `pv ready` can return exit 1 for a correctly detected blocker. Neither condition means the tool crashed. Mechanical success alone establishes no factual or visual judgment.

## Adoption and rollback

1. Establish shared fixtures and register read-only tools. Run an explanatory review with synthetic workers from an isolated installation. Compare decisions and evidence with the current skill.
2. Add the independent argument readers and premise pair. Verify context boundaries and stale-evidence rejection with multipart documents, then exercise live reviewers with public fixtures.
3. Introduce bounded writing and author decisions. Exercise interruption before and after a write, a rejected change and an edited source while approval is pending.
4. Add optional illustration work, final checks and inspected exports. Verify that a text-only essay needs no visual artifact and a Markdown delivery requires no conversion.
5. Offer the process through the skill and a parent workflow. Preserve standalone installation and test coexistence with other adapters. Disable new dispatch by configuration while retaining pinned resources for unfinished runs and evidence for completed runs.

The first release can use local PIM with one worker at a time. Shared storage, a Rust port and a particular model provider are independent deployment decisions. Required review must stop visibly when a necessary capability is unavailable. Never silently substitute an advisory result for required evidence.

## Implementation issues

- [Package the editorial processes and pin shared resources for isolated installation](https://github.com/dixson3/prose-voice/issues/12)
- [Adapt preflight, Harper and readiness checks to typed process outcomes](https://github.com/dixson3/prose-voice/issues/13)
- [Run a read-only explanatory REVIEW and return revision-bound evidence](https://github.com/dixson3/prose-voice/issues/14)
- [Isolate argument reviewers and reuse only valid premise reports](https://github.com/dixson3/prose-voice/issues/15)
- [Implement DRAFT with one authorized writer and bounded revision decisions](https://github.com/dixson3/prose-voice/issues/16)
- [Implement READY with optional visuals, inspected exports and scoped exceptions](https://github.com/dixson3/prose-voice/issues/17)
- [Connect the conversational skill and parent workflows with a reversible rollout](https://github.com/dixson3/prose-voice/issues/18)
