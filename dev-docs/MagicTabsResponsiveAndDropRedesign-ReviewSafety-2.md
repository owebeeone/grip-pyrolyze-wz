# Magic Tabs responsive state and native drop redesign — SAFETY-AXIS RE-REVIEW

**Review object** `dev-docs/MagicTabsResponsiveAndDropRedesign.md` and its evidence probes at `cd3cbdec8f43bed373c45196e878b1b47bab6263`, revised from `ea47e45c54736536844f7cf5b23e41aefaf2b7d2`.  
**Date** 2026-12-13.  
**Axis** Native cue exposure, release authorization, cancellation, and fail-closed state advancement. Independent, adversarial, read-only. This report relies on no current-round evidence from the parallel reviewer.

**Verdict: GO for the revised design.** All five originating Safety P2 findings are closed at design level. The pinned implementation retains its prior NO-GO verdict and reproduces all seven original acceptance failures.

---

## 0. Evidence base

I verified these HEADs and clean porcelain status at both review boundaries.

| Repository | Reviewed HEAD |
| --- | --- |
| Design | `cd3cbdec8f43bed373c45196e878b1b47bab6263` |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- I read the tracked redesign at lines 7–79, the prior-to-current diff, the merged remediation plan, and the originating Safety report. I checked the revised rules against the original design’s requirements, window lifecycle, responsive layouts, and native release handoff.
- I ran the pinned `magic_tabs_redesign_acceptance.py` in Transactional Mode for `core`, `appkit`, and `tk`. All seven cases reached their intended red assertions. The collapsed open-and-detach case independently reproduced each command.
- I ran both strengthened `magic_tabs_cue_visibility.py` probes sequentially. AppKit passed the retained-overlay geometry check and rejected a visible non-key owned window over the stroke while the pointer still hit the target. Aqua Tk exposed all nine strokes of a clear split, detected one-pixel corner and divider covers, and restored the exact full sibling order after excluding the markers from input lookup.
- An in-memory implementation of the draft’s fractional edge rule matched the pinned integer resolver at 199,458 points across five pane sizes, including the split eligibility threshold. It also passed the six right and bottom edge cases just inside, on, and outside the trailing boundary. No files were modified.

## Problem, requirement provenance, and scope

The operator authorized a focused redesign after the combined delivery reproduced failures in responsive profile ownership and native drop validity. The original design requires exact native hit provenance, a visible cue before a single release, cancellation that preserves the arrangement, and stable tab identity through re-docking. The shared controller owns profile and floating-host transitions. Each adapter owns native attachment identity, cue exposure, and release authorization.

The revised design uses the existing serialized controller, guarded AppKit delivery, public AppKit window ordering, and Aqua Tk marker frames. The strengthened probes establish feasibility through those paths. No package, generic native host, or infrastructure change is a prerequisite. Review scope was the draft and evidence. Any subsequent implementation belongs to the shared Magic Tabs controller and the AppKit and Tk extension adapters and fixtures. Qt, Admin, GRIP, generic native hosts, release infrastructure, and unqualified platform variants remain references. The AppKit nested-root shutdown deferral still applies.

## 2. Invariant analysis and closure table

| Originating Safety finding | Recheck | Disposition |
| --- | --- | --- |
| P2-1, AppKit queued release survives supersession | Redesign lines 37 and 43 bind release to the gesture and the native registrations. A new press, Escape, focus or capture loss, or attachment invalidation revokes the pending identity. Only the current identity can be consumed, and the final native checks and mutation share one GUI turn. The fresh-press and duplicate-delivery oracles at line 76 distinguish the prior failure from a valid queued release. A superseded callback has no authority to clear a newer cue. | Closed in design. |
| P2-2, Tk split strokes obstruct one another | Lines 41 and 47 partition the visual outline into disjoint rectangles and restore the full native stack before checking exposure. The revised Aqua probe at lines 212–247 exposed the clear nine-stroke cue, rejected a one-pixel cover over a corner and then the divider, and verified the exact sibling order after native input lookup. Line 78 adds mounted release and stale-generation acceptance. | Closed in design and native feasibility. |
| P2-3, fractional pane-body points lose eligible edges | Lines 37–39 preserve native role, use half-open containment, and clamp trailing distances to zero in the final fractional interval. That restores eligible body hits at `(679.75, 200)` and `(511, 399.75)` in the prior mounted geometry. The arithmetic replay preserved integer outcomes and rejected the boundary and exterior points. Line 77 calls for mounted role crossing and integer controls. | Closed in design and arithmetic replay. |
| P2-4, re-dock on window close lacks an inverse profile transition | Lines 21 and 29–31 separate detach and return. A window close consumes the exact current floating host, restores the tab once per initialized profile by home or fallback, and publishes in the existing committed profile with the same binding. An explicit move or split uses its chosen destination in the edited profile. The former reproduction now has a defined outcome: a wide detach followed by a collapsed close updates the wide snapshot without replacing it with `single`. Line 74 covers both directions, explicit placement, and a stale callback after re-detach. | Closed in design. |
| P2-5, an owned AppKit window can cover the stroke | Lines 41, 43, and 45 require exposure checks through actual delivery, including ordered same-process foreground windows. The attached, unhidden, hit-transparent overlay keeps its exposure geometry when the cue drawing is cleared. The revised probe at lines 106–126 passed that clear control, rejected the non-key child solely on stroke overlap, and recovered exposure after removing the child. Line 79 calls for all three mounted cover timings and a fresh successful release. | Closed in design and native feasibility. |

The four original native red cases remain useful implementation gates. `fractional-strip` tests the exact strip hit and the corresponding insertion. `queued-source-detach` tests source registration loss before the posted mutation. `covered-insertion` and `covered-divider` test stroke-only obstruction while the target remains valid. The strengthened probes establish the native primitives those tests need. Production qualification must exercise the full mounted gesture, including same-geometry registration replacement, actual queue delivery, and reused Tk markers.

## 3. Risks and next action

The native evidence covers AppKit and Aqua Tk on macOS in Transactional Mode. Compositor timing, other-process window occlusion, other Tk window systems, and Direct Mode remain open. Mounted acceptance for the revised behavior is pending implementation.

Proceed to implementation once both design axes have returned GO, then validate the mounted acceptance oracles and review the combined production changes. The targets are shared PyRolyze, AppKit, and Tk `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.
