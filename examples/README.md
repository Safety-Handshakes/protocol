# Examples

Each file is one valid handshake version. The numbers are illustrative: they come from the
example profiles below, not from a deployed platform. **Do not copy them**; compute your
own from your platform's profile (SPEC §4, AGENTS.md).

## Manipulator: glass past a laptop (SPEC §5)

Three records form one refinement: a parent held by G1 and two ordered children.

| File | Holder | Role |
|---|---|---|
| `1-parent-no-liquid-above-laptop.json` | G1 | Parent: no liquid above the laptop |
| `2-child-laptop-pose-fresh.json` | G1 | Child 1: the laptop's pose stays fresh (detected) |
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
| `stop_m` | v_r·Δ_e + v_r²/(2a_r) | 0.029 m |
| `t_irr_s` | (d_0 − m_task)/(v_r + v_k) = (0.20 − 0.10)/0.25 | 0.4 s |
| budget B | sum of `timing.budget` | 0.223 s ≤ 0.4 s |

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
| `stop_m` | v_r·Δ_e + v_r²/(2a_r) | 5.167 m |
| `t_irr_s` | (60 − 30)/(5 + 2) | 4.286 s |
| budget B | sum of `timing.budget` | 3.027 s ≤ 4.286 s |
| `recovery_s` | time to stop, v_r/a_r | 1.667 s |

## Crewed aircraft: storm-cell keep-out

A `detected` handshake. The pilot is relied on to act, so the stack only has to alert in
time. The cell's drift bound of 15.4 m/s (30 kt) and the 20 NM (37,040 m) operating-policy
floor set the margin terms. With budget B = 346 s and T^irr = 959.585 s, the pilot's
concurrence is due by `concurrence_by_s` = T^irr − B = 613.585 s (SPEC §11).

## Validate

```bash
pip install check-jsonschema
check-jsonschema --schemafile schema/handshake.schema.json examples/*/*.json
```
