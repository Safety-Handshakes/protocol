# AGENTS.md

Instructions for a coding agent implementing the Safety Handshakes Protocol in an existing
autonomy stack. The protocol is defined in [`SPEC.md`](SPEC.md). Section numbers (§) refer
to it.

## Purpose

Add Safety Handshakes to one specific system (the "embodiment": an arm, a drone, an
aircraft, a software agent) without changing the system itself. When you are done:

- each layer of the stack has a guardian;
- each command interface has an enforcer;
- every safety parameter is computed from measured or sourced properties of this platform;
- the behaviour is tested against the failure modes of §13.

## Inputs

| Input | Where it comes from |
|---|---|
| The existing stack | The repository you are working in |
| The protocol | `SPEC.md`, `schema/handshake.schema.json`, `examples/` |
| Platform properties | Measurements, platform documentation, standards (§4.1) |
| Owner preferences | Anything the user has stated; otherwise the defaults in §3 |

## Guardrails

- **Do not modify the existing stack.** Add guardians, monitors and enforcers around its
  layers and command interfaces. Leave control rates, planner interfaces and sensor
  configuration as they are.
- **Do not copy parameters** from another platform, including the examples in this
  repository. Compute them for this platform.
- **Source every value.** Use, in this order:
  1. a measurement on this platform;
  2. the platform's documentation;
  3. a cited standard;
  4. a conservative estimate marked `unverified`.
- **Never let a margin term go below its physics-derived floor** (§4.2), including for
  handshakes created at run time.
- **Never change a handshake in place.** Every change is a new version that goes through
  admission (§7).
- **Keep every number an enforcer uses in the handshake record** (`params`).
- **Measure evidence age from acquisition time,** not message arrival. Treat *unknown* as
  *unsupported*.
- **Stale evidence triggers a fallback, never a retirement** (§10).
- **During an update, enforce the old and new versions together until commit** (§8).
- **Log every protocol message:**
  - proposals;
  - admission decisions, with the checks that failed;
  - prepares, acknowledgements and commits;
  - reports and mode changes.

  The invariants (§12) are checked from these logs.
- **Setup needs no permission.** You may install tooling and run simulators and tests.

## Decisions you make

Make these yourself, and record the value, its source and the reason.

| Decision | Rule | § |
|---|---|---|
| Profile values, including entity speed bounds | Standards first; otherwise a conservative estimate marked `unverified` | 3, 4.1 |
| Mapping the stack to guardians, enforcers and recovery modes | Use the stack's existing layers and safe behaviours | 3 |
| Authority | The default table in §3, unless the owner has set otherwise | 3 |
| Starting templates and hazards | From the platform's tasks and environment; not a closed list | 3 |
| Starting task margins and floors | From task tolerances or standards | 3, 4.2 |
| No layer can react within the deadline | Decide at creation: limit speed to v_r ≤ (d_0 − m_task)/B − v_k, or use a hard generic margin | 4.5 |
| Priority order | The default order in §3 | 3, 11 |
| Which failure modes to test | Every one that can occur on this platform, ordered by risk | 13 |

## Procedure

1. **Read the stack.** Find its layers, command interfaces, safe behaviours, sensors and
   logs. Map each to a protocol role (§1).
2. **Profile.** Write `embodiment/profile.yaml` (§4.1).
3. **Layers.** Write `embodiment/layers.yaml` (§3).
4. **Templates.** Write `embodiment/templates/`, one file per hazard family (§3).
5. **Parameters.** Write a script that computes `embodiment/parameters.json` from the
   profile and templates with the formulas of §4. Check B ≤ T^irr for every enforced
   template, and apply §4.5 where it fails.
6. **Registry and updates.** Implement admission (§7) and update transactions (§8) on the
   stack's existing messaging.
7. **Enforcement.** Add the mode automaton and freshness gate on each command interface
   (§9).
8. **Run-time handshakes.** Let guardians create handshakes for hazards they detect, from
   templates. Fix the holder and fallback at creation (§3).
9. **Reports and retirement.** Implement the reports in §11 and retirement on evidence
   (§10).
10. **Tests.** Derive test cases from §13 and run them on whatever executes the stack:
    simulator, emulator or the platform.

## Escalation

Stop and ask the user only in these cases.

| Case | What to give the user |
|---|---|
| A requirement cannot be met without modifying the stack (for example, an enforcer that cannot apply two versions at once, or logs that cannot record acknowledgements) | What is missing, which invariants are affected, and the options |
| A test breaks an invariant or misses a metric bound, and you cannot fix it within the safety layer | The failing case, the evidence, and your diagnosis |

Make every other decision yourself, and report it in the output.

## Output contract

When you finish, the repository contains:

| Path | Content |
|---|---|
| `embodiment/profile.yaml` | Every profile value, with `source` and, for estimates, `unverified: true` |
| `embodiment/layers.yaml` | Guardians, enforcers, recovery modes and principals, mapped to stack components |
| `embodiment/templates/` | One template per hazard family, each with `task_margin_m`, floors and a reason |
| `embodiment/parameters.json` | Computed parameters, regenerated by a script in the repository |
| `embodiment/tests/` | Test cases and their latest results |
| `embodiment/REPORT.md` | The report below |

Every handshake the implementation produces validates against
`schema/handshake.schema.json`.

`embodiment/REPORT.md` uses these sections, in this order:

1. **Stack mapping**: each stack component and its protocol role.
2. **Unverified values**: every value marked `unverified`, with the estimate used and how
   to verify it.
3. **Decisions**: each decision from the table above, with the value and the reason.
4. **Parameters**: margins, deadlines, evidence ages and reaction budgets per template,
   with B ≤ T^irr shown for each.
5. **Test results**: each case, pass or fail, with evidence for failures.
6. **Gaps**: every invariant the implementation does not fully preserve, and why.
