# Implementing Safety Handshakes: guide for coding agents

You are implementing the [Safety Handshakes Protocol](SPEC.md) on one specific
embodiment, around an existing autonomy stack. This guide sets the order of work, what you
decide yourself, and what you bring to the system's owner (the user).

The protocol is general; its instantiation is not. Compute every parameter from this
platform's profile. Never copy values from another platform, including the examples in
this repository.

## Ground rules

- **Do not modify the existing stack.** The safety layer wraps it: guardians, monitors and
  enforcers are added around its layers and command edges. Control rates, planner
  interfaces and sensor configuration stay as they are.
- **Decide, justify, record.** Most choices are yours. For each one, record the value,
  its source and the reason in the embodiment's files.
- **Sources, in order:**
  1. a measurement on this platform;
  2. the platform's documentation;
  3. a cited standard;
  4. otherwise, a conservative estimate, marked `unverified` and listed in your report.
- **Setting up is not a decision.** Installing, configuring and running the tooling, the
  simulator or the tests needs no permission.

## Bring to the owner

| # | When | What to bring | Spec |
|---|---|---|---|
| 1 | The stack cannot support a requirement without being modified (for example, an enforcer that cannot apply two versions at once, or logs that cannot record acknowledgements) | What is missing, the invariants affected, and the options | §12 |
| 2 | A test shows an invariant broken, or a metric outside its bound, and you cannot fix it within the safety layer | The failing case, the evidence and your diagnosis | §13 |

Everything else you decide yourself and report afterwards.

## What you decide

| Decision | Default or rule | Spec |
|---|---|---|
| Entity speed bounds and other profile values | Standards first; otherwise a conservative estimate, flagged | §3 |
| Mapping the stack onto guardians, enforcers and recovery modes | Use the stack's existing layers and safe behaviours | §3 |
| Authority | The default table, unless the owner has set otherwise | §3 |
| Starting templates and example hazards | From the platform's tasks and environment; not a closed list | §3 |
| Starting task margins and floors | From task tolerances or standards; margin terms never below their physics-derived floors; recorded for the owner's review | §3, §4.2 |
| What happens when no layer is fast enough | Fixed when the handshake is created: slow down to v_r ≤ (d_0 − m_task)/B − v_k, or a hard generic margin | §4.5 |
| Priority order | The default order | §11 |
| Which failure modes to test | Every one that can occur on the platform, prioritized by risk | §13 |

## Order of work

1. **Read the stack.** Identify its layers, command edges, safe behaviours, sensors and
   logs. Map each existing safety mechanism to a guardian, monitor or enforcer (§1).
2. **Profile.** Fill in `embodiment/profile.yaml` (§3, §4.1), with a source for each value.
3. **Layers.** Write `embodiment/layers.yaml` (§3).
4. **Templates.** Write starting templates for the hazards you expect, with task margins and
   floors and the reason for each (§3).
5. **Parameters.** Compute `embodiment/parameters.json` with the formulas of §4, using a
   script that reruns whenever the profile or templates change. Check B ≤ T^irr for every
   enforced template, and apply §4.5 where it fails.
6. **Registry and transactions.** Implement admission (§7), epochs, staging,
   acknowledgement and commit (§8) on the stack's existing messaging.
7. **Enforcement.** Add the mode automaton and freshness gate around each command edge
   (§9). The switch to fallback is local and never waits on communication.
8. **Run-time obligations.** Let guardians create handshakes for hazards they detect, from
   templates, with every margin term at or above its physics-derived floor (§4.2) and with holder and fallback fixed at
   creation (§3).
9. **Reports and retirement.** Implement the reports of §11 and retirement on evidence
   (§10).
10. **Tests.** Derive and run the test cases (§13) on whatever executes the stack.

## Rules that are easy to get wrong

- A handshake version never changes; every change is a new version through admission.
- Every number an enforcer uses is a field of the handshake record.
- No margin term goes below its physics-derived floor (§4.2), however the handshake was created.
- Evidence age is measured from acquisition time, not message arrival.
- *Unknown* is not *supported*.
- Stale evidence triggers fallback, never retirement.
- During an update, enforce the old and new versions together until commit.
- Log every protocol message, because the invariants (§12) are checked from those logs:
  - proposals;
  - admissions, with the failing checks;
  - prepares, acknowledgements and commits;
  - reports and mode changes.

## What to report back

- The map from the stack to protocol roles.
- The profile, task margins, floors and computed parameters, with each value's source and
  reason; `unverified` values listed first.
- Every decision you made, and its reason.
- Test results, failures included.
- Every place the implementation falls short of an invariant, and why.
