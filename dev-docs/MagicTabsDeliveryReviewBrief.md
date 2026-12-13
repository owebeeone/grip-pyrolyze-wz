# Magic Tabs delivery review

The user approved the sequence of Qt edge splits, the full chooser and responsive fixture, one existing Gyldan Admin Inspector pilot, and equivalent AppKit and Tk behavior. After the implementation and regression runs, the user requested one combined review. The original constraints include toolkit-independent shared code, exact painted landing cues measured against the original widgets, stable tab identity and context, optional tear-out, application-defined geometry and responsive layouts, and reachable choices for crowded tabs.

| Repository | Baseline | Isolated review snapshot |
| --- | --- | --- |
| PyRolyze | `7ee3148645933e3196b89ff05d7f740f5330f370` | `9b33087593fdb1ea67c124748697b46f1d1a4fdc` |
| Qt6 | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` | `91510f336f85a62cab51a370435e88517382d478` |
| Tk | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` | `7e12459eb8eb0cbbf44548ae0661ef8afb8908ed` |
| AppKit | `39a6f69989580f511ee7265393dbd1cf93eabf25` | `ca7f17ba7fb3784132cd4487f921b12eb6e00916` |
| Gyldan Admin | `e35e43f18767bd76f932ce07b14b54e6de31e29a` | `a3b5706f014287e9dabe3705934ca08eb394a326` |
| Design documents | | `5cd08d55585d2a7b07f8f786bbdb8e74b1f7b3b9` |

The isolated snapshots capture the exact working-tree files for the Magic Tabs core, backend extensions and fixtures, and the Admin pilot and its documentation. The review commits live in temporary repositories. The existing native host machinery, GRIP, database code, other Admin tools, and release infrastructure serve as references. The user previously deferred the AppKit nested Cocoa shutdown race, P2-4. A distinct regression introduced by this delivery remains reviewable. [Controlling design and implementation evidence](PyRolyzeExtensionsDockingDesign.md#implementation-validation) · [Deferred AppKit finding](MagicTabsBackends-ShutdownFinding.md)

Both reviewers assess the same five implementation snapshots and the matching design. The Code axis checks scope, public behavior, native integration, and the pilot's dependency and CLI path. The State axis checks event provenance, release eligibility, responsive placement restoration, and cleanup. Previous fixture and full-suite passes provide baseline evidence. Each reviewer verifies the behavior against independently chosen counterexamples.

## Review outcome

**NO-GO for the combined delivery checkpoint.** Both reviewers reproduced AppKit accepting a drop behind an overlapping native control and Tk rejecting an eligible pane edge when some tab slots were clipped. They also found that the responsive fallback can leave an undersized split in place. The State review reproduced a subscriber exception stranding a logically closed native tab. Further findings cover resize and notification ordering, active-tab fallback, per-tab tear-out, and chooser preview dismissal. [Code verdict](MagicTabsDelivery-ReviewCode.md) · [State verdict](MagicTabsDelivery-ReviewState.md) · [Consolidated remediation plan](MagicTabsDelivery-RemPlan.md)

The focused gates passed on the review snapshots. Core passed 7 tests, Qt 15, Tk 10, and AppKit 10. The focused Admin run passed 3 checks with the development packages and 2 with the released packages, with the development-only check skipped in the latter run. The reported blockers come from additional counterexamples. The earlier AppKit shutdown issue remains deferred. [Deferral record](MagicTabsBackends-ShutdownFinding.md)

## Remediation reviews

Round 2 verified the original narrow fallback, per-tab detach, resize during binding, observer failure, and crowded Tk slot cases. Both axes still returned NO-GO. Their counterexamples involved dormant pane selection, closing and splitting during collapse, and native hit, cue, and focus behavior. [Code round 2](MagicTabsDelivery-ReviewCode-2.md) · [State round 2](MagicTabsDelivery-ReviewState-2.md) · [Second remediation](MagicTabsDelivery-RemPlan-2.md)

The second correction was reviewed as this isolated round-3 tuple. The source fixes target the corresponding development branches, with release line and level unassigned.

| Repository | Round 3 snapshot |
| --- | --- |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` |
| Design documents | `325e06796333378375564391432fddb694f7315b` |

The generated round-3 prompts repeated the current design SHA in the prior-design field. The round-2 design snapshot was `c8fbafd6e0128a82208411a1b302a118345ec1e8`. The round-3 design commit added review records and retained the same controlling draft. The implementation pins and ranges in the reports are accurate.

**Round 3 verdict is NO-GO after two remediation patches.** Both axes verified the original round-2 counterexamples and independently reproduced the loss of an emergency-pane reorder after visiting a wider layout. The reviewers found seven distinct blockers in total. [Code round 3](MagicTabsDelivery-ReviewCode-3.md) · [State round 3](MagicTabsDelivery-ReviewState-3.md)

| Remaining finding | Observed failure | Correction to evaluate in a new plan |
| --- | --- | --- |
| Code P2-1 | At a fractional strip boundary AppKit paints and commits an edge split while Cocoa hits the tab strip. | Preserve the native surface identity and fractional point through shared proposal resolution. |
| Code P2-11 | AppKit commits a posted drop after the native source strip is unmounted. | Revalidate the source attachment as well as the current target before applying the posted release. |
| State P2-3 and P2-4 | An opaque sibling can cover the Tk divider or AppKit insertion marker while the pointer stays over a valid target. The adapters still accept the release. | Establish visibility of essential cue geometry at paint and release, including deferred AppKit delivery. |
| Code P2-3 | Closing the active tab while collapsed can leave a stale pane selection that reappears on expansion. | Apply the close fallback selection to remembered panes that contain the selected tab. |
| State P2-1 | Opening or tearing out a tab while collapsed publishes unrelated moves on the committed feed. | Apply each shared tab-record command to the committed and presented arrangements using their respective placement rules. |
| Code P2-12 and State P2-2 | An accepted reorder in the emergency pane is lost after a wide visit. | Define where accepted emergency order is remembered and preserve the fitting variants' layouts and order. |

The review-loop checkpoint stops here for disposition. The remaining work includes the retained responsive edit-ownership and committed-state boundaries, so a further patch would extend beyond the exception for bounded nonarchitectural corrections. The prior AppKit nested-root shutdown issue remains deferred by the user. The Admin release-package diagnostic stays open and nonblocking. Implementation corrections and review records remain local. [Shutdown deferral](MagicTabsBackends-ShutdownFinding.md)

### Validation on the round-3 tuple

| Suite | Result |
| --- | --- |
| PyRolyze, five pytest workers | 2,477 passed and 7 skipped |
| Qt6, offscreen | 496 passed |
| Tk, Aqua | 91 passed, 1 skipped, and 1 expected failure |
| AppKit, native macOS | 367 passed and 2 skipped |
| Gyldan Admin, development dependencies | 48 passed |
| Gyldan Admin, installed release dependencies | 47 passed and the development-only pilot skipped |

All five Qt Cocoa fixture checks passed for drag, cancellation, edge split, chooser, and responsive layout. Core imported with native backends and GRIP blocked. Scoped working files matched the reviewed implementation snapshots. The passing suites cover the implemented regressions. The additional reviewer counterexamples determine the NO-GO verdict.

The user subsequently authorized trying a focused redesign of responsive state ownership and native drop handoff. The draft records the executable red acceptance cases and the native cue feasibility results. [Redesign draft](MagicTabsResponsiveAndDropRedesign.md)

The redesign and its replacement implementation subsequently passed separate combined reviews. The implementation checkpoint records the new accepted tuple, closed counterexamples, and regression results. [Implementation checkpoint](MagicTabsResponsiveAndDropImplementation-Checkpoint.md)
