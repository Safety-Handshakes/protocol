# Examples

Each file is one valid handshake version. The numbers are illustrative: they come from the
example profiles below, not from a deployed platform. **Do not copy them**; compute your
own from your platform's profile (SPEC §4, AGENTS.md).

## Manipulator: glass past a laptop (SPEC §5)

Three records form one refinement: a parent held by G1 and two ordered children.

| File | Holder | Role |
|---|---|---|
| `1-parent-no-liquid-above-laptop.json` | G1 | Parent: no liquid above the laptop |
| `2-child-laptop-pose-fresh.json` | G1 | Child 1: check and report pose freshness (detected) |
| `3-child-laptop-keepout.json` | G0 | Child 2: the control-rate filter keeps the glass clear (enforced) |

Example profile and the values it gives in `3-child-laptop-keepout.json`:

| Input | Value |
|---|---|
| v_r, a_r | 0.25 m/s, 1.5 m/s² |
| Δ_e, t_solve, T_act | 0.033 s, 0.054 s, 0.03 s |
| v_k (laptop is static) | 0 m/s |
| d_0 (clearance at onset) | 0.20 m |

| Parameter | Formula | Value |
|---|---|---|
| `switch_s` | T_sw = Δ_e + t_solve | 0.087 s |
| `reaction_s` | T_sw + T_act | 0.117 s |
| `stop_m` | v_r·T_react + v_r²/(2a_r) | 0.051 m (rounded up) |
| `t_irr_s` | (d_0 − m_task)/(v_r + v_k) = (0.20 − 0.10)/0.25 | 0.4 s |
| budget B | sum of `timing.budget` | 0.277 s ≤ 0.4 s |

The pose's 0.5 s evidence limit gives a nominal cutoff of 0.408 s after subtracting
the 0.087 s switch and 0.005 s clock reserves. The local monitor gates commands on
this cutoff even if the upstream freshness monitor has yet to report.

## Multirotor: crowd standoff

| Input | Value |
|---|---|
| v_r, a_r | 5 m/s, 3 m/s² |
| Δ_e, t_solve, T_act | 0.2 s, 0.02 s, 0.1 s |
| v_k (people) | 2 m/s |
| d_0 | 60 m |

| Parameter | Formula | Value |
|---|---|---|
| `switch_s` | Δ_e + t_solve | 0.22 s |
| `reaction_s` | T_sw + T_act | 0.32 s |
| `stop_m` | v_r·T_react + v_r²/(2a_r) | 5.767 m |
| `t_irr_s` | (60 − 30)/(5 + 2) | 4.285 s (rounded down) |
| budget B | sum of `timing.budget` | 3.247 s ≤ 4.285 s |
| `recovery_s` | time to stop, v_r/a_r | 1.667 s |

## Crewed aircraft: storm-cell keep-out

This detected handshake monitors the route and alerts the pilot. It leaves control with
the pilot. A separate expected claim could specify the pilot's concurrence deadline.

| Input or derived value | Illustrative value |
|---|---|
| Aircraft speed and cell drift bounds | 60 m/s and 15.4 m/s |
| Policy clearance and onset distance | 37,040 m and 110,000 m |
| Route-planning allowance | 60 s of additional cell drift |
| Deadline | (110,000 − 37,040) / (60 + 15.4) = 967.639 s, rounded down |
| Alert budget | 120 s sampling + 30 s processing + 10 s decision + 5 s delivery + 1 s clock reserve = 166 s |

The alert budget ends at delivery. The route geometry uses a swept weather envelope
and the 20 NM policy clearance. The example does not use the braking formula or
credit pilot response time as part of its detected claim.

## Validate

```bash
pip install check-jsonschema
check-jsonschema --schemafile schema/handshake.schema.json examples/*/*.json
```
