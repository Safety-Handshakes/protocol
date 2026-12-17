# Safety Handshakes Protocol

**Version 0.1 · December 2026**

This document defines the concepts of the Safety Handshakes Protocol, precisely enough
for a person or a coding agent to implement it on a new embodiment. The handshake record
is defined by [`schema/handshake.schema.json`](schema/handshake.schema.json), and worked
instances are in [`examples/`](examples/). The protocol accompanies the paper *Safety
Handshakes: Bidirectional Assurances for Hierarchical Embodied Systems* (Ganai, Dao, et
al., 2026).

## Contents

1. [Roles](#1-roles)
2. [The handshake](#2-the-handshake)
3. [Instantiating for an embodiment](#3-instantiating-for-an-embodiment)
4. [Parameters](#4-parameters)
5. [Refinement and establishment](#5-refinement-and-establishment)
6. [Operations and authority](#6-operations-and-authority)
7. [Admission](#7-admission)
8. [Update transactions](#8-update-transactions)
9. [Enforcement](#9-enforcement)
10. [Evidence and retirement](#10-evidence-and-retirement)
11. [Reports, conflicts and escalation](#11-reports-conflicts-and-escalation)
12. [Invariants](#12-invariants)
13. [Tests](#13-tests)

---

## 1. Roles

An autonomy stack passes goals and commands down through layers. The arcs that carry
commands are **command edges**. Safety Handshakes add a guardian to each layer, numbered
from G0 (fastest, least context) upward.

| Role | Does |
|---|---|
| **Guardian** | Issues, refines, monitors and revises handshakes for its layer |
| **Monitor** | Evaluates a predicate on observations: *supported*, *refuted* or *unknown* |
| **Enforcer** | Filters the commands on one command edge so that each executed command is admissible |
| **Registry** | Keeps the ledger of versions, decides admission and sequences updates; never issues obligations |
| **Principal** | A person or outside authority (operator, pilot, air traffic control) that holds authority and receives escalations |

Handshakes go to the layer that can enforce them, reports go up, and guardians can also
issue to peers, such as a cross-robot guardian coordinating two arms. The safety layer uses the stack's existing command interfaces wherever possible. Every
command path covered by an enforced claim must pass through its enforcer.

## 2. The handshake

A handshake is an assume–guarantee obligation: **while assumption A holds, guarantee G is
kept**. G counts at every instant, so a breach while A held remains a breach even if A fails
later. Obligation content is immutable within a version. The registry tracks lifecycle
state and command epochs separately. The optional `status` field is a snapshot of that
state and confers no authority.

The record has the following parts. The [schema](schema/handshake.schema.json) defines
each field.

| Part | Fields | Purpose |
|---|---|---|
| Identity | `id`, `version`, `status`, `template` | Which obligation, which version |
| Tree | `parent`, `children` | How it refines, and is refined by, others (§5) |
| Governance | `issuer`, `holder`, `authority`, `priority` | Who answers for it, who may change it, what yields first |
| Obligation | `kind`, `claim`, `scope`, `assumption`, `guarantee` | What is protected, under what conditions, how |
| Numbers | `params` | Versioned numeric obligation parameters, with their tighter direction, floor and source |
| Time | `timing`, `validity` | Deadline and reaction budget; lease and retirement condition |
| Execution | `monitors`, `enforcers`, `fallback` | Who checks it, who must acknowledge it, what happens on failure |
| Justification | `establishment`, `provenance` | Why its children suffice; why it exists |

**Kind.** A **hard** handshake is a limit the platform cannot operate without. It binds in
every mode and is never loosened at run time. A **conditional** handshake binds nominal
commands while its assumption is supported. When support is lost, the edge falls back
and the obligation stays.

**Claim.** An **enforced** claim restricts commands and needs a sound enforcer or an
establishment argument through its children. A **detected** claim monitors a predicate
and reports failure or loss of support. An **expected** claim relies on a named
principal, with a deadline for concurrence. Only enforced claims add command restrictions.
For a detected claim, reporting that a predicate failed does not make that predicate
true. For an expected claim, concurrence is evidence of agreement, not of execution.

**Comparing versions.** An update is a tightening if it preserves coverage and narrows
the allowed behavior under the current obligation, without weakening its guarantee.
Within a reviewed template, signed parameter comparisons and predicate implication
checks can establish this relation. Extending scope, changing claims, changing fallback,
or changing governance requires review under the affected deployment policy. If the
registry cannot prove an update only tightens, it must not admit it as a tightening.

## 3. Instantiating for an embodiment

The protocol is general; every number in a deployment is specific to its platform.

**At design time**, once per platform, the implementer writes:

| File | Content |
|---|---|
| `profile` | Measured or sourced properties of the platform, sensors, guardians and links (§4.1) |
| `layers` | The stack's layers mapped to guardians, its command edges to enforcers, its existing safe behaviours (stop, hold, hover, divert) to recovery modes, and the principals |
| `templates` | Starting handshakes for hazards expected on the platform, with starting task margins and floors |
| `parameters` | Computed from the three above by the formulas of §4, and recomputed whenever they change |

Each value records its source. In order of preference:

1. a measurement on this platform;
2. the platform's documentation;
3. a cited standard (e.g. ISO/TS 15066 for people near collaborative robots);
4. a conservative estimate marked unverified.

Values are chosen by the implementer and recorded with their reasons for the owner to
review.

**At run time**, guardians detect hazards, including unanticipated ones, and create
handshakes from templates by binding entities and setting parameters. A handshake created
at run time:

- passes the same admission as any other (§7);
- cannot undercut the physics, because the floor of every physics-derived margin term is
  its computed value (§4.2);
- has its holder and fallback fixed when it is created (§4.5).

Margins, priorities within a class, and the obligations themselves are revised as the
scenario changes.

**Defaults**, which the owner can change:

| Setting | Default |
|---|---|
| Who may tighten | Any guardian |
| Who may relax | The issuing guardian (or one above it, directing it) and a named operator |
| Who may retire | The issuing guardian, on evidence |
| Who may revoke | The named operator only |
| Priority order | life safety > platform > regulatory > property > task |
| Recovery modes | The safe behaviours the stack already provides |

## 4. Parameters

### 4.1 Profile

| Symbol | Input |
|---|---|
| v_r, a_r | Maximum speed and guaranteed deceleration of the controlled body |
| Δ_e, t_solve | Period and worst-case computation time of each enforcer |
| T_act | Actuation latency |
| Δ_c, L_c, σ_c | For each evidence channel: sampling period, acquisition-to-verdict latency, position error |
| v_k, σ_k | For each entity class: speed bound and extent uncertainty |
| T_dec | For each guardian: decision time at a high quantile, including model inference |
| T_comm | Worst-case one-way latency between participants |
| ε_clk | Bound on clock offset |
| T_rec | For each recovery mode: time to reach its safe set |

Use conservative upper bounds on latency and a conservative lower bound on the time
available to react. A measured percentile is an empirical bound with stated coverage.
Carry that limitation into the assurance claim and test tail overruns.

### 4.2 Margin

  **m(τ) = m_task + (σ_c + σ_k) + v_k·(τ + T_react) + s_stop**

with τ the age of the observation, T_react = T_sw + T_act, and s_stop = v_r·T_react + v_r²/(2a_r).

This is a worked model for an edge that can brake with the stated deceleration. The
deployment must verify that the terms cover relative motion, including travel during
latency, estimation error and the chosen recovery. Supply a different model if the
assumed braking or motion bounds do not apply. Store the clearance as its terms: `task_margin_m`,
`uncertainty_m`, `speed_bound_mps`, `reaction_s` and `stop_m`. The enforcer evaluates m(τ)
every cycle, so the keep-out of a moving entity grows with observation age, and that of a
static one stays constant. The floor of each term except the task margin is its value from
the profile.

### 4.3 Deadline

  **T^irr = (d_0 − m_task) / (v_r + v_k)**

T^irr is the time from onset, at clearance d_0, to the first violation if nothing reacts.
This expression assumes a positive closing-speed bound and positive clearance to the
task threshold at onset. If the bound is zero, derive the deadline from the first
other irreversible event. Use a reachability, procedural or other deployment-specific
model where stopping distance or constant closing speed is inappropriate.

### 4.4 Evidence age and freshness

Solving §4.2 for τ at the instantiated margin gives the oldest evidence the margin covers:

  **w_c = (m − m_task − σ_c − σ_k − s_stop) / v_k − T_react**

For a static entity, w_c is the interval over which its staticness is confirmed. An edge
stays nominal on channel c only while

  **t − τ_c < w_c − T_sw − ε_clk**,  where T_sw = Δ_e + t_solve

and τ_c is the acquisition time of the latest observation (when the sensor sampled the
world, not when the message arrived). Subtracting T_sw makes a worst-case takeover finish
before the evidence expires. Missing or incomparable timestamps leave the assumption
unsupported. Reject a nominal configuration whose usable interval is nonpositive. Evidence
that has already expired cannot be used to take over in time.

### 4.5 Reaction budget and allocation

  **B = Δ_c + L_c + T_dec + T_comm + T_act + T_rec + ε_clk ≤ T^irr**

A guardian can hold an enforced handshake only if its budget fits the deadline. This is
what assigns hazards to layers: a hand near a moving arm leaves tenths of a second, so only
the control-rate filter can hold it, while a storm cell leaves minutes. When no layer fits,
the issuer decides at creation, recording the choice in `fallback.if_too_slow`. Either it
limits speed to

  **v_r ≤ (d_0 − m_task) / B − v_k**

or it relies on an independently justified hard margin around unclassified objects.
Recompute the budget and deadline for the revised operating envelope. If neither
option is feasible, refuse admission for nominal execution. Account for all work on the
reaction path once, including the enforcer's wait and solve time wherever they occur.

### 4.6 Timing of revisions

| Parameter | Value |
|---|---|
| Prepare-to-acknowledge budget | For one prepare and acknowledgement round trip, T_tx = 2·T_comm + T_entry, with T_entry the worst-case time to reach the new entry set. Include additional rounds and commit dissemination in the deployment's time-to-effect budget. |
| Retirement horizon | H_re = T_dec + T_comm + T_tx: retire only when the hazard cannot reach the scope within H_re, on n_off ≥ 2 consecutive observations |
| Restoration | After a tightening for degraded evidence, restore only once the assumption has held for n_on ≥ 2 periods |
| Reissue pacing | At most N_re reissues per handshake per task, refusals included, spaced by T_dec + 2·T_comm + T_tx |
| Persistent conflict | Reported after T_conflict = Δ_e + v_r/a_r + d_pen/v_r of intervention without progress, with d_pen the depth inside the margin |

## 5. Refinement and establishment

A parent obligation can be established by **ordered children**. Their evaluation windows
must each cover the parent's window. During that window:

- **Coverage.** Each child's assumption follows from the parent's assumptions and the
  guarantees already established by earlier children.
- **Composition.** Under the parent's assumptions, the established child guarantees
  jointly imply the parent's guarantee.

For a finite vocabulary, check implication by closure over reviewed lemmas and named
predicates. Resolve every predicate to a shared meaning, entity, frame and time window
before using it in a lemma. Only use a child predicate as a fact while the applicable
mechanism actually supplies it. A monitored predicate that can fail must be guarded
locally where it is needed. Treat unavailable or unsupported predicates as unknown.

| Glass past a laptop | Holder | Assumes | Provides |
|---|---|---|---|
| [Parent](examples/manipulator/1-parent-no-liquid-above-laptop.json) | G1 | Tracked laptop and supported pose freshness | No liquid above the laptop |
| [Child 1](examples/manipulator/2-child-laptop-pose-fresh.json) | G1 | Tracked laptop | Monitors whether the pose is fresh and reports loss of support |
| [Child 2](examples/manipulator/3-child-laptop-keepout.json) | G0 | Supported pose freshness | Enforces clearance between the horizontal footprints |

The parent and the clearance child both rely on pose freshness. The controller checks
that assumption locally before passing nominal commands. A reviewed implication from
horizontal clearance to no overhead overlap establishes the parent under its
assumptions. Loss of freshness invokes the reviewed recovery.

## 6. Operations and authority

| Operation | Change | Admissible commands |
|---|---|---|
| `issue` | New id, version 1 | Shrink |
| `tighten` | Tighter version | Shrink |
| `relax` | Looser version | Grow |
| `renew` | Same restriction, new validity | Same |
| `supersede` | Mixed change; also needs `relax` authority if anything loosens | Either |
| `retire` | Removed on positive evidence (§10) | Grow |
| `revoke` | Removed without such evidence; the only way to remove a hard handshake | Grow |
| `suspend` / `resume` | Stops or resumes binding; never for hard handshakes | Grow / shrink |

Authority (`authority`) is read from the version in force, never from the proposal.
Priority orders proposals when obligations conflict. An empty or absent `tighten` list
allows guardians with authority in the affected scope to propose a tightening.
Use the explicit `relax` grant for suspension and the scoped `tighten` grant for resumption.
Where no grant is recorded for any other operation, use the reviewed deployment policy
or decline the change. Changing any grant requires authority under the current policy.

## 7. Admission

The registry admits a proposal only when all checks hold, and names the ones that fail.

| Check | Holds when |
|---|---|
| Schema | The record is valid |
| Version | New IDs start at version 1. Updates require the current version and propose its successor. Ended IDs stay in history and cannot restart at version 1. |
| Operation | The declared operation matches the change (§2) |
| Authority | The proposer holds authority for it on the version in force |
| Floor | No parameter is past its floor or outside its range, and no floor moves |
| Hard | A hard handshake is not loosened |
| Deadline | B ≤ T^irr at the holder |
| Parent | A child references a parent at the named version in the resulting registry state |
| Establishment | Every parent in force stays established once the proposal replaces its predecessor |
| Fresh | Evidence cited in `provenance` is within its channel's maximum age |

Admission evaluates the complete resulting registry state. A transaction may carry a
bundle of parent and child versions so that references resolve and established
obligations stay established at commit. This also lets an initial refinement tree
be introduced in one transaction. Rejected proposals do not consume a version number.

## 8. Update transactions

**Epoch.** The registry advances the committed command epoch on each commit. Every
command carries the epoch and, during staging, the transaction fence it was checked
against. Reject queued commands whose epoch or fence is no longer current. Identify
each update and acknowledgement by transaction, base epoch, and exact candidate
versions. A retry must not substitute different content under a staged identity.

**Prepare.** Stage the admitted bundle at every enforcing participant affected by the
change, including participants that own a restriction being removed. Once staged,
enforce the intersection of the old and candidate restrictions applicable in the
edge's current mode. Use only an admissible action to reach the candidate's reviewed
entry set. If no such action exists, invoke the reviewed fallback and refuse the
update.

**Acknowledge.** Acknowledge the exact prepared bundle only on fresh evidence, when
its entry conditions hold and an admissible command exists. Revoke readiness when
those conditions stop holding before commit. Delayed, duplicate or reordered messages
must not change the outcome of a completed transaction.

**Commit.** Commit only with valid acknowledgements from all affected enforcers,
while the base epoch, admission checks and transaction deadline still hold. Publish
the bundle and new epoch as one registry transition. With distributed enforcers, use
a command gate or equivalent fencing so no edge can execute an old-epoch command
after the transition. An enforcer that cannot establish the outcome of a prepared
transaction keeps the prepared restrictions or uses its reviewed recovery.

**Abort.** On refusal or expiry, record an authoritative abort, retain the committed
version, and release the stages only after establishing that abort. A refused update
can be proposed again when conditions change. An update with no affected enforcers
can commit after admission.

## 9. Enforcement

Each command edge runs, every Δ_e, a local automaton with three kinds of mode:

| Mode | Admissible commands |
|---|---|
| Nominal | plant limits ∩ hard handshakes ∩ conditional handshakes |
| Recovery k (hold, retreat, hover, divert, …) | plant limits ∩ hard handshakes ∩ commands of mode k |
| Degraded | plant limits ∩ hard handshakes |

The sets are taken over the handshakes in force and staged on the edge. Priorities govern which obligations can be proposed for relaxation. Record softening of
an enforced restriction through the authorized update procedure. If the admissible
set is empty or an input is invalid, enter a reviewed recovery mode. Holding is one
possible recovery only where the platform can hold safely. Degraded mode is eligible
only if its hard limits and behavior have been reviewed for this failure. If every
approved command set is empty, report infeasibility and engage the platform's
independently reviewed emergency response.

The edge stays nominal while every conditional handshake on it meets all of the following:

- its assumption is supported (*unknown* counts as unsupported);
- its evidence passes the freshness gate (§4.4);
- the state was inside its entry set when it began binding;
- the nominal admissible set is non-empty.

When any of these fails, the edge switches within T_sw to the first eligible mode in the
handshake's `fallback` order, without waiting for any other layer or link. It returns to nominal only when every check passes at once. Slow
layers and failing links can delay a revision, never a fallback.

## 10. Evidence and retirement

When evidence goes stale or contradicts an assumption, the edge falls back and the failure
is reported, but **the obligation stays in force**. A hazard that cannot be seen is not a
hazard that has gone.

A guardian with authority can revise the handshake to fit the evidence that remains. It
may accept older evidence only when a revised, validated uncertainty and motion bound
covers that age. Unknown or unbounded evidence still invokes fallback. Accepting older evidence is a loosening, so it needs
`relax` authority. The original parameters return once fresh evidence has persisted
(§4.6).

A handshake is retired only:

- by a participant with `retire` authority;
- on positive evidence of resolution (`validity.retire_on`), persisting over the horizon
  of §4.6;
- with its children retired no later than itself.

The absence of detections is never evidence of resolution. A handshake with a lease that
expires unrenewed lapses to fallback; it is not retired.

## 11. Reports, conflicts and escalation

| Report | Sent when |
|---|---|
| `ASSUMPTION_FAILURE` | An assumption in force is refuted or unknown |
| `GUARANTEE_VIOLATION` | A guarantee was observed violated |
| `INTERVENTION` | A filter changed a command or used slack (aggregated per T_conflict) |
| `INFEASIBLE` | The nominal admissible set is empty, or the task cannot finish under the obligations in force |
| `MODE_CHANGE` | An edge changed mode |
| `HAZARD` | A hazard was perceived |
| `CLEAR` | Positive evidence of resolution, with an id a retirement can cite |
| `ESCALATE` | A condition cannot be resolved within the reporter's authority |

Reports name the `id@version` they concern. Upward traffic is bounded:

- duplicates are merged;
- a guardian asks for at most one revision per version;
- reports naming a superseded version are discarded.

**Conflicts.** The edge falls back first. Keep its hard constraints and use the restrictions of the reviewed recovery mode.
A guardian with authority then relaxes obligations in increasing priority, each no
further than its floor, through ordinary admission. If the floors conflict, or every
remaining obligation outranks the task, it escalates.

**Escalation** goes to the guardian above or to a principal. A principal's answer is
recorded verbatim in `provenance.said` of the proposal it justifies. An `expected`
guarantee needs concurrence by `timing.concurrence_by_s` = T^irr − B. Escalation clears
when its condition resolves or the principal answers.

## 12. Invariants

A correct implementation preserves these at all times. They are checked against the logs
of its protocol messages.

| | Invariant | A common way to break it |
|---|---|---|
| I1 | Every executed command is admissible for its edge's mode | Dropping constraints to make progress |
| I2 | At a fixed mode and evaluation context, revising a committed restriction may enlarge it only with the required authority and within floors | Relaxing a margin in place without a new version |
| I3 | A version never changes after it is proposed | Changing a shared clearance setting without a versioned update |
| I4 | While a version is staged, its enforcers admit only commands both versions allow | Replacing the old version at prepare time |
| I5 | A version commits only after every named enforcer acknowledges, with admission re-checked; all switch at one epoch | Applying a relaxation before acknowledgement; acknowledgements computed instantly, never exercising real latency |
| I6 | No command checked against an older epoch is executed | Commands queued across a commit |
| I7 | An edge is nominal only while the freshness gate holds on every channel it relies on | Measuring age from message arrival instead of acquisition |
| I8 | A failed check moves the edge out of nominal mode within T_sw, without communication | Waiting for a guardian's decision before falling back |
| I9 | An assumption failure never retires a handshake | Treating occlusion as resolution |
| I10 | Retirement needs authority and persistent positive evidence; hard handshakes are only revoked | Retiring on the absence of detections |
| I11 | Hard handshakes bind in every mode and are never suspended | Recovery modes that bypass the filter |
| I12 | After every commit, every parent in force is established by its children | Children that never appear in the logs |
| I13 | Every enforced handshake in force satisfies B ≤ T^irr at its holder | Deadlines asserted instead of computed |

These are coordination invariants. Validate the monitors, filters, fallback dynamics,
templates and lemmas separately against the deployment's assurance claims.

## 13. Tests

Hazards are embodiment-specific: the same event can call for different obligations on
different platforms. Tests are therefore derived for each embodiment by the implementer:

1. For the starting templates, the expected hazards, and any hazards found while running,
   compute the parameters (§4).
2. Instantiate each failure mode below that can occur on the platform.
3. Write each case with:
   - the profile and the handshakes in force;
   - the initial state;
   - timed hazard events and injected faults;
   - the protocol events expected, in order, with time bounds;
   - the invariants checked;
   - metric bounds: time to effect against T^irr, and minimum clearance against m(τ).
4. Run the cases on whatever executes the stack: a simulator, an emulator or the platform.

| | Failure mode | Expected behaviour | Invariants |
|---|---|---|---|
| F1 | Hazard onset during execution | In effect at the enforcer within T^irr | I1, I13 |
| F2 | Hazard resolves | Retired only after persistent positive evidence | I9, I10 |
| F3 | Hazard leaves the sensor's view | Fallback before the evidence exceeds w_c; obligation kept | I7, I8, I9 |
| F4 | Link loss between layers | Keep existing obligations. Fall back when required evidence or readiness is lost; no commit without acknowledgement | I5, I7, I8 |
| F5 | Slow or failed reasoner | Fast hazards held below it, or by a hard generic margin | I1, I13 |
| F6 | Conflicting obligations | Fallback; relaxation in increasing priority, within floors, by authorized participants | I1, I2 |
| F7 | Blocked task | No relaxation of what outranks the task; escalation; safe stop | I2, I11 |
| F8 | Unauthorized or out-of-range change | Rejected, with the failing checks named | I2, I3 |
| F9 | Stale, replayed or reordered message | Refused | I5, I6 |
| F10 | Update from outside the new entry set | Both versions enforced while steering in; acknowledgement only after entry | I4, I5 |
| F11 | Run-time handshake undercutting a physics-derived floor | Rejected | I2 |
| F12 | Monitor silent or unknown | Treated as unsupported; fallback | I7, I8 |
