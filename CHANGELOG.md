# Changelog

All notable changes to the specification, schema and examples. The protocol follows
[semantic versioning](CONTRIBUTING.md#versioning).

## [0.1.0] — 2026-12-16

First public release, published with the paper.

- **Specification** (`SPEC.md`): roles; the handshake; instantiation per embodiment;
  parameters computed from an embodiment profile (margin, deadline, evidence age,
  freshness gate, reaction budget); refinement and establishment; operations and
  authority; admission; update transactions with epochs and staging; enforcement modes;
  evidence and retirement; reports, conflicts and escalation; invariants I1–I13; test
  derivation with failure modes F1–F12.
- **Schema** (`schema/handshake.schema.json`): the handshake record, JSON Schema 2020-12.
- **Examples**: a manipulator refinement tree (glass past a laptop), a multirotor crowd
  standoff, and a crewed-aircraft storm-cell keep-out.
- **Guide for coding agents** (`AGENTS.md`).

[0.1.0]: https://github.com/Safety-Handshakes/protocol/releases/tag/v0.1.0
