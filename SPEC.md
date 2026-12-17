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
issue to peers, such as a cross-robot guardian coordinating two arms. The safety layer
wraps the existing stack without modifying it.

## 2. The handshake

A handshake is an assume–guarantee obligation: **while assumption A holds, guarantee G is
kept**. G counts at every instant, so a breach while A held remains a breach even if A fails
later. A version is immutable; any change is a new version.

The record has the following parts. The [schema](schema/handshake.schema.json) defines
each field.

| Part | Fields | Purpose |
|---|---|---|
| Identity | `id`, `version`, `status`, `template` | Which obligation, which version |
| Tree | `parent`, `children` | How it refines, and is refined by, others (§5) |
| Governance | `issuer`, `holder`, `authority`, `priority` | Who answers for it, who may change it, what yields first |
| Obligation | `kind`, `claim`, `scope`, `assumption`, `guarantee` | What is protected, under what conditions, how |
| Numbers | `params` | Every number a monitor or enforcer uses, each with its tighter direction, floor and source |
| Time | `timing`, `validity` | Deadline and reaction budget; lease and retirement condition |
| Execution | `monitors`, `enforcers`, `fallback` | Who checks it, who must acknowledge it, what happens on failure |
| Justification | `establishment`, `provenance` | Why its children suffice; why it exists |

**Kind.** A **hard** handshake is a limit the platform cannot operate without. It binds in
every mode and is never loosened at run time. A **conditional** handshake binds nominal
commands while its assumption is supported. When support is lost, the edge falls back
and the obligation stays.

**Claim.** **Enforced**: a filter restricts commands so that G holds while A does. This
rests on the filter's soundness, which comes from its design (a barrier-function proof, a
reachability computation) and is recorded, not established, by the protocol. **Detected**:
a monitor alarms. **Expected**: a principal is relied on by a stated time.

**Tighter and looser.** Every parameter declares which direction is safer. A version H′ is
**tighter** than H when:

- no parameter is looser;
- no evidence age is longer;
- no assumption predicate is added;
- no guarantee predicate is removed;
- the claim is not lowered.

It is **looser** in the reverse case and **mixed** otherwise. This is decidable from the
two records, which is what lets authority be checked mechanically.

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

Worst cases throughout, never means.

### 4.2 Margin

  **m(τ) = m_task + (σ_c + σ_k) + v_k·(τ + T_react) + s_stop**

with τ the age of the observation, T_react = T_sw + T_act, and s_stop = v_r·Δ_e + v_r²/(2a_r).

The margin covers everything that can close the gap between the last observation and the
moment the fallback takes effect. It is stored as its terms: `task_margin_m`,
`uncertainty_m`, `speed_bound_mps`, `reaction_s` and `stop_m`. The enforcer evaluates m(τ)
every cycle, so the keep-out of a moving entity grows with observation age, and that of a
static one stays constant. The floor of each term except the task margin is its value from
the profile.

### 4.3 Deadline

  **T^irr = (d_0 − m_task) / (v_r + v_k)**

T^irr is the time from onset, at clearance d_0, to the first violation if nothing reacts.
For a hazard that is not geometric, it is the time to the first irreversible event: a
reserve reached, a boundary crossed, a concurrence too late.

### 4.4 Evidence age and freshness

Solving §4.2 for τ at the instantiated margin gives the oldest evidence the margin covers:

  **w_c = (m − m_task − σ_c − σ_k − s_stop) / v_k − T_react**

For a static entity, w_c is the interval over which its staticness is confirmed. An edge
stays nominal on channel c only while

  **t − τ_c < w_c − T_sw − ε_clk**,  where T_sw = Δ_e + t_solve

and τ_c is the acquisition time of the latest observation (when the sensor sampled the
world, not when the message arrived). Subtracting T_sw makes a worst-case takeover finish
before the evidence expires.

### 4.5 Reaction budget and allocation

  **B = Δ_c + L_c + T_dec + T_comm + T_act + T_rec + ε_clk ≤ T^irr**

A guardian can hold an enforced handshake only if its budget fits the deadline. This is
what assigns hazards to layers: a hand near a moving arm leaves tenths of a second, so only
the control-rate filter can hold it, while a storm cell leaves minutes. When no layer fits,
the issuer decides at creation, recording the choice in `fallback.if_too_slow`. Either it
limits speed to

  **v_r ≤ (d_0 − m_task) / B − v_k**

or it relies on a hard generic margin around unclassified objects.

### 4.6 Timing of revisions

| Parameter | Value |
|---|---|
| Transaction time | T_tx = 2·T_comm + T_entry, with T_entry the worst-case time to reach the new entry set |
| Retirement horizon | H_re = T_dec + T_comm + T_tx: retire only when the hazard cannot reach the scope within H_re, on n_off ≥ 2 consecutive observations |
| Restoration | After a tightening for degraded evidence, restore only once the assumption has held for n_on ≥ 2 periods |
| Reissue pacing | At most N_re reissues per handshake per task, refusals included, spaced by T_dec + 2·T_comm + T_tx |
| Persistent conflict | Reported after T_conflict = Δ_e + v_r/a_r + d_pen/v_r of intervention without progress, with d_pen the depth inside the margin |

## 5. Refinement and establishment

A parent obligation is upheld by **ordered children**, usually held at lower layers. The
children **establish** the parent when:

- **Coverage.** Each child's assumption follows from the parent's assumption and the
  guarantees of the children before it.
- **Composition.** Under the parent's assumption, the children's guarantees together imply
  the parent's guarantee.

With predicates named, both are checked by closure. A predicate is available when it is in
the parent's assumption or an earlier child's guarantee, or when one of the parent's
`establishment.lemmas` derives it from available predicates. The order rules out circular
support: the keep-out relies on freshness, never the reverse.

| Glass past a laptop | Holder | Assumes | Guarantees |
|---|---|---|---|
| [Parent](examples/manipulator/1-parent-no-liquid-above-laptop.json) | G1 | `laptop_tracked` | `no_liquid_above:laptop` |
| [Child 1: freshness](examples/manipulator/2-child-laptop-pose-fresh.json) | G1 | `laptop_tracked` | `laptop_pose_fresh` |
| [Child 2: keep-out](examples/manipulator/3-child-laptop-keepout.json) | G0 | `laptop_pose_fresh` | `clear_of:laptop` |
| Lemma | | `clear_of:laptop` ⇒ `no_liquid_above:laptop` | |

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
Priority never confers authority. Tightening is open because it only shrinks what the
system may do; every operation that enlarges it names who may perform it.

## 7. Admission

The registry admits a proposal only when all checks hold, and names the ones that fail.

| Check | Holds when |
|---|---|
| Schema | The record is valid |
| Version | `issue` names an id not in force; other operations name the next version of an id in force, with nothing else staged |
| Operation | The declared operation matches the change (§2) |
| Authority | The proposer holds authority for it on the version in force |
| Floor | No parameter is past its floor or outside its range, and no floor moves |
| Hard | A hard handshake is not loosened |
| Deadline | B ≤ T^irr at the holder |
| Parent | A child's parent is in force, at the named version |
| Establishment | Every parent in force stays established once the proposal replaces its predecessor |
| Fresh | Evidence cited in `provenance` is within its channel's maximum age |

A rejected proposal changes nothing and does not consume a version number.

## 8. Update transactions

**Epoch.** The registry increments an epoch on every commit. Messages carry the epoch
their sender last saw, and commands carry the epoch they were checked against. Stale
messages are refused, and stale commands are not executed.

**Prepare.** The registry stages the admitted version at every enforcer in `enforcers`.
While a version is staged, the enforcer admits only commands that both the old and the new
version allow, and steers toward the new version's entry set: the states from which its
filter is certified.

**Acknowledge.** An enforcer acknowledges once that intersection is non-empty and the
state is inside the new entry set, on fresh evidence, reporting the measured time this
took. An enforcer that cannot get there refuses and says why; for example, no landing site
would remain within glide range.

**Commit.** The registry commits when every named enforcer has acknowledged, the
transaction is younger than T_tx, the epoch is unchanged, and admission still holds. The
swap is atomic.

**Abort.** On a refusal or expiry the version in force stays, uninterrupted. A refused
update can be parked and offered again when whatever blocked it lifts. Handshakes without
enforcers commit on admission.

Staging, rather than swapping, is what keeps a transition from admitting a command that
either version forbids.

## 9. Enforcement

Each command edge runs, every Δ_e, a local automaton with three kinds of mode:

| Mode | Admissible commands |
|---|---|
| Nominal | plant limits ∩ hard handshakes ∩ conditional handshakes |
| Recovery k (hold, retreat, hover, divert, …) | plant limits ∩ hard handshakes ∩ commands of mode k |
| Degraded | plant limits ∩ hard handshakes |

The sets are taken over the handshakes in force and staged on the edge. Constraints are
tiered by priority class: hard tiers are constraints, and slack on lower tiers is reported
as an intervention. If the nominal problem is infeasible, the filter is solved again with
the safety tiers alone. If that also fails, or any input is not finite, the edge holds.

The edge stays nominal while every conditional handshake on it meets all of the following:

- its assumption is supported (*unknown* counts as unsupported);
- its evidence passes the freshness gate (§4.4);
- the state was inside its entry set when it began binding;
- the nominal admissible set is non-empty.

When any of these fails, the edge switches within T_sw to the first eligible mode in the
handshake's `fallback` order, without waiting for any other layer or link, and degraded
mode is the last resort. It returns to nominal only when every check passes at once. Slow
layers and failing links can delay a revision, never a fallback.

## 10. Evidence and retirement

When evidence goes stale or contradicts an assumption, the edge falls back and the failure
is reported, but **the obligation stays in force**. A hazard that cannot be seen is not a
hazard that has gone.

A guardian with authority can revise the handshake to fit the evidence that remains. It
evaluates m(τ) at the current observation age, to cover what the unseen entity could have
done, and accepts the older evidence. Accepting older evidence is a loosening, so it needs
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

**Conflicts.** The edge falls back first; it never drops constraints to make progress.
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
| I2 | The admissible set grows only through an authorized relaxation, retirement or revocation, never past a floor | Relaxing a margin in place without a new version |
| I3 | A version never changes after it is proposed | Enforcement parameters kept outside the record, such as one global margin |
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

Preserving these shows that the coordination is correct. Whether monitors, filters,
templates and lemmas are correct is verified for those components themselves.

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
| F4 | Link loss between layers | Local fallback; no commit without acknowledgement | I5, I7, I8 |
| F5 | Slow or failed reasoner | Fast hazards held below it, or by a hard generic margin | I1, I13 |
| F6 | Conflicting obligations | Fallback; relaxation in increasing priority, within floors, by authorized participants | I1, I2 |
| F7 | Blocked task | No relaxation of what outranks the task; escalation; safe stop | I2, I11 |
| F8 | Unauthorized or out-of-range change | Rejected, with the failing checks named | I2, I3 |
| F9 | Stale, replayed or reordered message | Refused | I5, I6 |
| F10 | Update from outside the new entry set | Both versions enforced while steering in; acknowledgement only after entry | I4, I5 |
| F11 | Run-time handshake undercutting a physics-derived floor | Rejected | I2 |
| F12 | Monitor silent or unknown | Treated as unsupported; fallback | I7, I8 |
