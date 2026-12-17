<p align="center">
  <img src="assets/banner.png" alt="Safety Handshakes Protocol" width="100%">
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.27056"><img alt="arXiv 2612.27056" src="https://img.shields.io/badge/arXiv-2612.27056-B31B1B?style=flat-square"></a>
  <a href="SPEC.md"><img alt="Specification v0.1" src="https://img.shields.io/badge/specification-v0.1-3A78F2?style=flat-square"></a>
  <a href="schema/handshake.schema.json"><img alt="JSON Schema 2020-12" src="https://img.shields.io/badge/JSON%20Schema-2020--12-2B3BC4?style=flat-square"></a>
  <a href="https://github.com/Safety-Handshakes/protocol/actions/workflows/validate.yml"><img alt="Validate" src="https://img.shields.io/github/actions/workflow/status/Safety-Handshakes/protocol/validate.yml?branch=main&label=examples&style=flat-square"></a>
  <a href="LICENSE"><img alt="License: CC BY 4.0" src="https://img.shields.io/badge/license-CC%20BY%204.0-1F2D52?style=flat-square"></a>
</p>

# Safety Handshakes Protocol

A specification for integrating safety coordination across planners, learned policies,
controllers and human operators.

Each layer gets a *guardian*. Guardians exchange *handshakes*, which are versioned
obligations of the form "while assumption A holds, guarantee G is kept":

- Handshakes go **down** to the layer that can enforce them.
- Failures and evidence go **up**, so obligations can be revised.
- Obligations change only through checked, versioned updates.

The protocol has been used on a Franka FR3 arm, a quadrotor, and two crewed aircraft.

**Contents:** [What's in this repo](#whats-in-this-repo) ·
[Quick start](#quick-start) · [How it works](#how-it-works) ·
[Example](#example) · [Documentation](#documentation) · [Contributing](#contributing) ·
[Citation](#citation) · [License](#license)

## What's in this repo

Use the specification, schema and worked examples to implement the protocol in your own
stack. The repository includes checks for the example records.

| File | Purpose |
|---|---|
| [`SPEC.md`](SPEC.md) | The protocol: concepts, parameter formulas, update rules, invariants, test procedure |
| [`schema/handshake.schema.json`](schema/handshake.schema.json) | JSON Schema for the handshake record |
| [`examples/`](examples/) | Valid handshakes for a manipulator, a multirotor and a crewed aircraft, with the profiles their numbers are computed from |
| [`INTEGRATION.md`](INTEGRATION.md) | Integration steps and a worked trace from issuance to recovery and revision |
| [`AGENTS.md`](AGENTS.md) | Instructions for a coding agent integrating the protocol in an adopter's stack |

## Quick start

**Validate handshakes against the schema**

```bash
git clone https://github.com/Safety-Handshakes/protocol.git
cd protocol
pip install check-jsonschema
check-jsonschema --schemafile schema/handshake.schema.json examples/*/*.json
```

Use the same command on handshakes your system produces. Any JSON Schema 2020-12
validator works. Shape validation is the first step in [admission](SPEC.md#7-admission).

**Implement it with a coding agent**

Clone this repository next to your stack, then give your agent (Claude Code, Cursor,
Copilot) a prompt like:

```text
Integrate Safety Handshakes into my autonomy stack using ../protocol/AGENTS.md.
Start with one command edge and one hazard. Use my stack's existing interfaces
and record the assumptions and checks for this integration.
```

The agent maps your stack onto guardians and enforcers, computes the parameters from your
platform's measured properties, implements the protocol, and reports back what it decided.

**Implement it yourself**

Start with [the integration guide](INTEGRATION.md). It maps the abstract roles to your
stack and walks through what happens when evidence becomes stale or an update is refused.

## How it works

<p align="center">
  <img src="assets/architecture.png" alt="Guardians pass handshakes down and reports up alongside the autonomy stack, in normal operation (a) and recovery (b)." width="100%">
</p>
<p align="center"><sub><b>(a)</b> Systems pass commands down. Guardians pass handshakes down and reports up. <b>(b)</b> A monitor detects a failure (1). Its guardian falls back (2) and reports (3). The upper guardian reissues the obligation (4), which is refined for the layer below (5).</sub></p>

The work splits into two phases.

**Design time** (once per platform):

| Step | What you do |
|---|---|
| Profile | Record how fast the platform moves and stops, sensor rates and latencies, and how long each layer takes to react |
| Layers | Map the stack's layers to guardians, its command interfaces to enforcers, and its existing safe behaviours (stop, hover, divert) to recovery modes |
| Templates | Write starting handshakes for hazards you expect, with starting margins |
| Parameters | Compute margins, deadlines, maximum evidence ages, and which layer can react fast enough for each hazard (SPEC §4) |

**Run time** (continuously):

| Step | What the guardians do |
|---|---|
| Detect | Find hazards, including ones not anticipated in the templates |
| Issue | Create handshakes from templates; margins never go below the physical minimum |
| Enforce | Filter every command, and fall back locally as soon as evidence is too old |
| Revise | Tighten, relax or retire handshakes, subject to authority and floors |
| Report | Send failures and clearances up, and escalate to a person when needed |

## Example

The keep-out that keeps a carried glass away from a laptop, abridged from
[`examples/manipulator/3-child-laptop-keepout.json`](examples/manipulator/3-child-laptop-keepout.json):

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
    "function": "h = dist_xy(glass_footprint, laptop_footprint) - (task_margin_m + uncertainty_m + speed_bound_mps*(age_s + reaction_s) + stop_m) >= 0"
  },
  "params": {
    "task_margin_m": { "value": 0.1, "tighter": "larger", "floor": 0.05 },
    "stop_m":        { "value": 0.051, "tighter": "larger", "floor": 0.051 }
  },
  "timing": { "t_irr_s": 0.4, "switch_s": 0.087 },
  "fallback": { "modes": ["hold", "retreat"] }
}
```

G1 issues this handshake and G0 checks each command. In this example, the observation
limit is 0.5 s. After reserving time to switch controllers and accounting for clock
offset, nominal commands require a pose younger than 0.408 s. If updates stop, G0
enters recovery and reports the failure while the obligation stays registered. See
[the three records and their derivations](examples/README.md#manipulator-glass-past-a-laptop).

## Documentation

- [`SPEC.md`](SPEC.md): the full specification
- [`INTEGRATION.md`](INTEGRATION.md): integration walkthrough
- [`AGENTS.md`](AGENTS.md): instructions for coding agents
- [`CHANGELOG.md`](CHANGELOG.md): release history
- [Project page](https://safety-handshakes.github.io): videos and results
- [Paper (arXiv:2612.27056)](https://arxiv.org/abs/2612.27056): *Safety Handshakes:
  Bidirectional Assurances for Hierarchical Embodied Systems*

## Contributing

Bug reports, proposals, implementation reports and new examples are welcome. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).

## Citation

```bibtex
@article{ganaidao2026safetyhandshakes,
  title   = {Safety Handshakes: Bidirectional Assurances for
             Hierarchical Embodied Systems},
  author  = {Ganai, Milan and Dao, Jadelynn and Holt, Finley R. and
             Verma, Anushka and Alora, John Irvin and Zadeh, Reza Bosagh and
             Barrett, Clark and Pavone, Marco},
  journal = {arXiv preprint arXiv:2612.27056},
  year    = {2026}
}
```

## License

[CC BY 4.0](LICENSE)
