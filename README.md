<p align="center">
  <img src="assets/banner.png" alt="Safety Handshakes Protocol" width="100%">
</p>

<p align="center">
  <a href="SPEC.md"><img alt="Specification v0.1" src="https://img.shields.io/badge/specification-v0.1-3A78F2?style=flat-square"></a>
  <a href="schema/handshake.schema.json"><img alt="JSON Schema 2020-12" src="https://img.shields.io/badge/JSON%20Schema-2020--12-2B3BC4?style=flat-square"></a>
  <a href="https://github.com/Safety-Handshakes/protocol/actions/workflows/validate.yml"><img alt="Validate" src="https://img.shields.io/github/actions/workflow/status/Safety-Handshakes/protocol/validate.yml?branch=main&label=examples&style=flat-square"></a>
  <a href="LICENSE"><img alt="License: CC BY 4.0" src="https://img.shields.io/badge/license-CC%20BY%204.0-1F2D52?style=flat-square"></a>
</p>

<p align="center">
  <a href="SPEC.md"><b>Specification</b></a> &nbsp;·&nbsp;
  <a href="schema/handshake.schema.json"><b>Schema</b></a> &nbsp;·&nbsp;
  <a href="examples/"><b>Examples</b></a> &nbsp;·&nbsp;
  <a href="AGENTS.md"><b>Guide for coding agents</b></a> &nbsp;·&nbsp;
  <a href="https://safety-handshakes.github.io"><b>Project page</b></a> &nbsp;·&nbsp;
  <b>Paper</b> (arXiv, forthcoming)
</p>

---

Modern robots and autonomous vehicles reason at one layer and act at another. A
vision-language model can notice that a robot is carrying a glass of water toward a
laptop; only a fast control-level filter can keep the glass clear in time. Each safety
mechanism works, but on its own the system can still fail.

Safety Handshakes connect them. Each layer gets a **guardian**, and guardians exchange
**handshakes**: versioned *assume–guarantee* obligations of the form "while this holds,
that is kept".

| | |
|---|---|
| **Down** | An obligation recognized at one layer is refined into a constraint another layer can enforce |
| **Up** | Failures, interventions and evidence are reported back, so obligations can be revised |
| **Over time** | Obligations change with evidence. Stale evidence triggers a fallback, never a silent removal, and loosening requires explicit authority. |

The protocol does not prescribe how hazards are perceived, how constraints are enforced,
or how messages are sent. It wraps existing stacks without changing them, including
learned planners, safety filters, flight software and human operators. It has been
demonstrated on a Franka FR3 arm, a multirotor, and two crewed aircraft.

## How it works

<p align="center">
  <img src="assets/architecture.png" alt="Guardians pass handshakes down and reports up, alongside the autonomy stack. (a) Normal operation. (b) Recovery: a monitor detects a failure, the guardian falls back and reports, and the obligation is reissued and refined." width="100%">
</p>
<p align="center"><sub><b>(a)</b> Systems pass commands down; guardians pass handshakes down and reports up. <b>(b)</b> A monitor detects a failure (1), its guardian falls back (2) and reports (3), and the upper guardian reissues the obligation (4), which is refined for the layer below (5).</sub></p>

**At design time**, once per platform, you describe your system:

| | |
|---|---|
| **Profile** | How fast your platform moves and stops, how fresh its sensors are, how long each layer takes to react |
| **Layers** | Which part of your stack each guardian watches, which commands it filters, which safe behaviours (stop, hover, divert) already exist |
| **Templates** | Starting obligations for hazards you expect, with starting margins |

From these, every safety number is **computed**: margins, deadlines, how old evidence may
be, and which layer is fast enough to hold which hazard.

**At run time**, the guardians take over:

| | |
|---|---|
| **Detect** | Notice hazards, including ones nobody anticipated |
| **Issue** | Create obligations from templates, never with less margin than the physics requires |
| **Enforce** | Filter every command, and fall back locally the moment evidence goes stale |
| **Revise** | Tighten, relax or retire obligations as the scenario changes, within authority and floors |
| **Report** | Send failures and clearances upward, and escalate to a person when needed |

## A handshake

The keep-out that holds a glass clear of a laptop, abridged from
[`examples/manipulator`](examples/manipulator/3-child-laptop-keepout.json):

```json
{
  "protocol": "shp/0.1",
  "id": "laptop.keepout",
  "version": 1,
  "issuer": "G1",
  "holder": "G0",
  "parent": { "id": "electronics.laptop", "version": 1 },
  "kind": "conditional",
  "claim": "enforced",
  "assumption": {
    "predicates": ["laptop_pose_fresh"],
    "evidence": [{ "channel": "laptop_pose", "max_age_s": 0.5 }]
  },
  "guarantee": {
    "predicates": ["clear_of:laptop"],
    "function": "h = dist(glass, laptop) - (task_margin_m + uncertainty_m + speed_bound_mps*(age_s + reaction_s) + stop_m) >= 0"
  },
  "params": {
    "task_margin_m": { "value": 0.1, "tighter": "larger", "floor": 0.05 },
    "stop_m":        { "value": 0.029, "tighter": "larger", "floor": 0.029 }
  },
  "timing": { "t_irr_s": 0.4, "switch_s": 0.087 },
  "fallback": { "modes": ["hold", "retreat"] }
}
```

If the laptop is hidden from the camera, the filter holds the robot before the pose goes
stale and reports up. The obligation is **not dropped**. A guardian with authority widens
the keep-out to cover what the laptop could have done unseen, and the robot continues.
When the laptop is visible again, the original margin returns.

## Get started

| You are | Start with |
|---|---|
| A researcher or engineer | [`SPEC.md`](SPEC.md): concepts, parameter formulas, the protocol, its invariants |
| Building an implementation | [`schema/handshake.schema.json`](schema/handshake.schema.json) and [`examples/`](examples/) |
| A coding agent adding it to a stack | [`AGENTS.md`](AGENTS.md): order of work, what to decide, what to bring to the owner |

## Repository

```
SPEC.md          the protocol specification
AGENTS.md        guide for coding agents implementing it
schema/          JSON Schema of the handshake record
examples/        worked handshakes: manipulator, multirotor, crewed aircraft
CHANGELOG.md     release history
CONTRIBUTING.md  how to report issues and propose changes
```

## Citation

If you use the protocol, please cite the paper:

```bibtex
@article{ganaidao2026safetyhandshakes,
  title   = {Safety Handshakes: Bidirectional Assurances for
             Hierarchical Embodied Systems},
  author  = {Ganai, Milan and Dao, Jadelynn and Holt, Finley R. and
             Verma, Anushka and Alora, John Irvin and Zadeh, Reza Bosagh and
             Barrett, Clark and Pavone, Marco},
  year    = {2026}
}
```

## License

The specification, schema and examples are released under [CC BY 4.0](LICENSE).
Contributions are welcome; see [`CONTRIBUTING.md`](CONTRIBUTING.md).
