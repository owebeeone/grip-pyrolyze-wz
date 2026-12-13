# Magic Tabs redesign implementation checkpoint

Status **accepted at the exact tuple below after both Code and State reported GO**. This accepts the Magic Tabs responsive controller and its macOS Transactional AppKit and Aqua Tk drop behavior. The design was separately accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. [Design acceptance](MagicTabsResponsiveAndDropRedesign-Checkpoint.md) · [Code verdict](MagicTabsResponsiveAndDropImplementation-ReviewCode-4.md) · [State verdict](MagicTabsResponsiveAndDropImplementation-ReviewState-4.md)

| Component | Reviewed snapshot |
| --- | --- |
| Design and review evidence | `3412034068e57177a821c2716c739565ef2da881` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` |
| AppKit | `162e02a167f4824a4bf20eabd40fd78a456aee8b` |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` |
| Qt6 regression reference | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Gyldan Admin regression reference | `a3b5706f014287e9dabe3705934ca08eb394a326` |

The shared controller owns live tab records independently of profile placement. Opening, closing, and returning a float preserve unrelated committed placements across resize. Explicit moves and splits edit the visible profile. The emergency profile remembers its own order, and a reselect of the active tab preserves both snapshot identities.

AppKit uses exact native hit geometry and exposure of the intended cue strokes. Its pending release carries the AppKit press identity, so a press consumed by a different workbench still invalidates the older release. The two axes independently exercised that Cocoa monitor order. They observed zero old commits and one valid new commit with the original binding. Aqua Tk uses disjoint strokes, restores sibling order after hit testing, and rejects releases when a required stroke is covered.

Every original failure reproduced before implementation and passed on the accepted sources. The last remediation was confined to the retained AppKit supersession root. Both reviewers classified it as bounded and found zero new architectural roots. [First remediation](MagicTabsResponsiveAndDropImplementation-RemPlan.md) · [Second remediation](MagicTabsResponsiveAndDropImplementation-RemPlan-2.md) · [Bounded AppKit remediation](MagicTabsResponsiveAndDropImplementation-RemPlan-3.md)

| Full regression suite | Result |
| --- | --- |
| PyRolyze | 2,484 passed, 7 skipped |
| AppKit | 368 passed, 2 skipped |
| Aqua Tk | 91 passed, 1 skipped, 1 expected failure |
| Qt6 offscreen | 496 passed |
| Gyldan Admin with development dependencies | 48 passed |

All five Qt Cocoa drag, cancellation, split, chooser, and responsive fixture controls passed. The shared package imported with native backends and GRIP blocked. Scoped working files match the reviewed implementation snapshots.

The changes are local on the shared PyRolyze, AppKit, and Tk `main` working trees. Release line and level are unassigned. The prior AppKit nested-root shutdown deferral remains open. Qualification for other window systems, Direct Mode, compositor timing, and other-process occlusion remains open. [Recorded shutdown deferral](MagicTabsBackends-ShutdownFinding.md)
