# Safety Handshakes Protocol

**A protocol for coordinating safety across the layers of an autonomy stack.**

[Specification](SPEC.md) · [Guide for coding agents](AGENTS.md) · Paper (arXiv, forthcoming) · [Project page](https://safety-handshakes.github.io)

---

Modern robots and autonomous vehicles reason at one layer and act at another. A
vision-language model can notice that a robot is carrying a glass of water toward a
laptop; only a fast control-level filter can keep the glass clear in time. Each safety
mechanism works, but on its own the system can still fail.

Safety Handshakes connect them. Each layer gets a **guardian**, and guardians exchange
**handshakes**: versioned *assume–guarantee* obligations of the form "while this holds,
that is kept".

- **Down.** An obligation recognized at one layer is refined into a constraint another
  layer can enforce.
- **Up.** Failures, interventions and evidence are reported back, so obligations can be
  revised.
- **Over time.** Obligations change with evidence: stale evidence triggers a fallback,
  never a silent removal, and loosening an obligation requires explicit authority.

The protocol does not prescribe how hazards are perceived, how constraints are enforced,
or how messages are sent. It works with existing stacks, including learned planners,
safety filters, flight software and human operators, and wraps them without changing them.

## How it works

**At design time**, once per platform, you describe your system:

| | |
|---|---|
| **Profile** | How fast your platform moves and stops, how fresh its sensors are, how long each layer takes to react |
| **Layers** | Which part of your stack each guardian watches, which commands it filters, which safe behaviours (stop, hover, divert) already exist |
| **Templates** | Starting obligations for hazards you expect, with starting margins |

From these, every safety number is **computed**: margins, deadlines, how old evidence may
be, which layer is fast enough to hold which hazard.

**At run time**, the guardians take over:

| | |
|---|---|
| **Detect** | Notice hazards, including ones nobody anticipated |
| **Issue** | Create obligations from templates, never with less margin than the physics requires |
| **Enforce** | Filter every command, and fall back locally the moment evidence goes stale |
| **Revise** | Tighten, relax or retire obligations as the scenario changes, within authority and floors |
| **Report** | Send failures and clearances upward, and escalate to a person when needed |

## Example

A robot carries water past a laptop.

| Layer | Guardian does |
|---|---|
| Scene reasoning (VLM) | Recognizes electronics and liquid; issues *"no liquid above the laptop"* |
| Geometry | Refines it into a freshness check on the laptop's pose and a 10 cm keep-out |
| Control (safety filter) | Enforces the keep-out on every command |

If the laptop is hidden from the camera, the filter holds the robot before the pose goes
stale and reports up. The obligation is **not dropped**. The geometry guardian widens the
keep-out to cover what the laptop could have done unseen, and the robot continues. When
the laptop is visible again, the original margin returns.

The same protocol runs on a Franka arm, a multirotor, and crewed aircraft, with different
numbers computed from each platform's profile.

## Implementing it

| You are | Start with |
|---|---|
| A researcher or engineer | [`SPEC.md`](SPEC.md): concepts, the parameter formulas, the protocol, the invariants |
| A coding agent adding it to a stack | [`AGENTS.md`](AGENTS.md): order of work, what to decide, what to bring to the owner |

## Repository

```
SPEC.md       the protocol specification
AGENTS.md     guide for coding agents implementing it
schema/       JSON schema of the handshake record
examples/     worked handshakes: manipulator, multirotor, crewed aircraft
```

## Status

Version 0.1, December 2026, published with the paper. Feedback and implementation
reports are welcome as issues; see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Citation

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

The specification is released under [CC BY 4.0](LICENSE).
