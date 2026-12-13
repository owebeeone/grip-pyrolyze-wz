# Magic Tabs adapter and tab lifecycle review

Status: Draft approved in the second review round

The user asked to set up the interface review after the native Qt drag probe and its write-up. Review the proposed boundary and tab lifetime rules before production implementation. Reviewers may call out decisions needed before an interface freeze. The Qt prototype is evidence for the draft, and the production packages and integrations are reference-only for this review.

## Review object

Both reviewers receive isolated snapshot `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`. Its controlling document is [Magic Tabs design](PyRolyzeExtensionsDockingDesign.md). It includes the native Qt drag write-up, the scope and requirements, and the sections covering the adapter, the app's window outlet, workbench state, tab binding, and placement. It also includes copies of the scratch probe files. The snapshot can be reopened from `scratch/magic-tabs-interface-review.bundle`. No project branch is part of the review snapshot.

The probe exercised a four-pane layout with eight tools. It observed an app-supplied child-window outlet, two independent floating tabs, edit and context preservation, native Qt tab insertion, one right-edge split, and the release-before-paint race. The probe is evidence for those cases. The four scratch checks and six existing Qt declarative window checks passed when preparing this review. Backend parity, the full tab-binding hook, responsive switching, GRIP integration, and the production public API have yet to be verified. The accepted [drop-preview animation decisions](MagicTabsDropPreview-RemPlan.md#review-outcome) constrain the interface.

## Independent review axes

- **Consistency and app-facing interface.** Check that the app and each adapter can compose the workbench from the proposed interfaces. Trace dependency direction, native event and coordinate translation, geometry ownership, the painted cue and commit handshake, selection feedback, and the optional child-window outlet. Walk through what an app must provide to open a tab, select it, move it and close it. Identify any missing part of the contract that blocks implementation or would require a compatibility change after publication.
- **Tab state and lifecycle.** Trace opens, restores, unavailable tools, context binding, and at-most-once cleanup. Test the design on paper for move, split, detach, native remount, re-dock, resize, preview, close, rollback, and disposal. Include duplicate, late, and reentrant callbacks, follower-before-source restore, and an app that owns two workbenches. For each concrete counterexample, identify the owner and a closure test.

The round produces two independent reports and a merged list of design decisions. Any production changes remain a later milestone.

[Review outcome and remaining defaults](MagicTabsInterface-RemPlan.md#review-outcome)
