# Safety Handshakes integration instructions

This file guides an agent working on an adopter's autonomy stack.
Contributions to the protocol repository follow [CONTRIBUTING.md](CONTRIBUTING.md).

Read the [integration guide](INTEGRATION.md), [specification](SPEC.md), and
[record schema](schema/handshake.schema.json). Begin with the hazard and command
edge the owner wants to cover. Reuse the stack's existing controller, messaging
and sensor interfaces when they can meet the required guarantees.

## Integrate and verify

1. Map issuers, holders, monitors, enforcers, the registry and principals onto
   identifiable components and command paths. Identify where actuator commands
   are finally accepted and where fallback can run locally.
2. Inventory the bounds needed for clearance, evidence age and reaction time.
   Record each value, its units and its source. Flag provisional assumptions
   and specify how the owner can verify them. The values in this repository's
   examples describe illustrative platforms.
3. Bind a reviewed template to observed entities. Define the applicable edges,
   evaluation windows, predicates, provenance and eligible recovery modes.
   Keep authority and priority separate. Use a detected claim for an alert
   and an expected claim when an obligation depends on a principal's action.
4. Validate records against the schema, then check admission against the
   current registry. Include parent coverage, floors and timing. Verify the
   enforcer and recovery controller against the claimed operating envelope.
5. Implement an immutable version history with prepare, acknowledge and
   commit. Apply the applicable current and candidate restrictions while
   preparing, and fence command dispatch across a change of epoch.
6. Derive timed tests from SPEC §13. Exercise unsupported evidence, rejected
   updates, link loss, authority, and dispatch with an obsolete epoch.

Keep platform-specific implementation and measurements in the adopter's repo.
Report the role mapping, parameter sources and timing budget, tests and their
results, and any remaining gaps in coordination or enforcement.
