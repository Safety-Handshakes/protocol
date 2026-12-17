# Integrating Safety Handshakes

Start with one reviewed hazard and one command edge. Use your stack's existing
messaging, monitors and recovery controllers where they meet the specification.
The repository supplies the protocol and illustrative records. Your deployment
defines the command adapters, clocks, numeric bounds, and recovery behavior.

## 1. Assign responsibilities

Record the following for each command path you cover.

| Role | Integration work |
|---|---|
| Issuer and holder | Bind detected entities to a reviewed template and identify which participant coordinates the obligation. |
| Monitor | Publish the predicate result, observation identity, acquisition time, and clock domain. Report unknown when the predicate cannot be evaluated. |
| Enforcer | Resolve the template to a reviewed restriction and check each command at the final dispatch boundary. |
| Registry | Check authority, bounds, deadlines and refinement. Persist committed versions and sequence updates. |
| Principal | Define who may authorize a relaxation or decide what to do after escalation. |

Define the frame, units and meaning of every predicate used by more than one layer.
Register supported templates and their fallback modes in the deployment. A reasoner
can propose a template instance. Admission and command dispatch have their own checks.

## 2. Bind a handshake to your stack

1. Write the assumption, guarantee, scope, authority and recovery modes. Choose an
   enforced, detected or expected claim based on what the stack can deliver.
2. Measure or bound the reaction path. Allow for sampling, decision, transport,
   command dispatch, actuation, clock error and recovery. Compare the total with
   the time to irrecoverability before allowing nominal operation.
3. Map each edge and predicate ID to your own components. Validate the record
   against the [schema](schema/handshake.schema.json), then run the registry's
   [admission checks](SPEC.md#7-admission). Admission covers timing, authority
   and refinement relationships beyond JSON structure.
4. If a parent depends on children, stage their versions as one bundle where needed.
   Check coverage and composition over the parent's scope and evaluation window.

## 3. Walk through a run

Use the [manipulator records](examples/manipulator/) to follow the sequence. You can
exercise this sequence against a test harness using your own message transport.

| Event | Expected stack behavior |
|---|---|
| Issue the parent and its two children | Admit the bundle. The enforcer stages the restriction, checks the entry set and acknowledges. The registry commits and advances the command epoch. |
| A fresh, timestamped pose arrives | The controller checks the local evidence and filters nominal commands against the horizontal clearance restriction. |
| Pose updates stop | Before the usable evidence window expires, the controller enters a reviewed recovery mode and reports the loss. The committed versions stay registered. |
| Fresh evidence returns and the task still conflicts | A guardian may propose a revised margin within its authority. During preparation, the controller applies both versions' applicable restrictions. |
| A valid acknowledgement arrives | Commit only while every affected enforcer is ready and admission still holds. Reject commands cached at the previous epoch. |
| An acknowledgement is missing or stale | Keep the existing protection. Refuse the update or resolve the pending transaction in recovery. |
| Positive evidence shows the hazard has cleared | An authorized issuer may submit retirement, including any affected children. |

Use your stack's wire format. Carry the sender identity, transaction ID, base epoch,
and exact versions on update messages. Include the evidence IDs and their acquisition
timestamps when a decision relies on them. Check that your actuator cannot use a
command queued under an older epoch or staging context.

## 4. Check your integration

Use [the test cases in the specification](SPEC.md#13-tests) to write timed traces
for your own stack. Check which version and mode applied to each executed command.
Exercise stale or missing evidence, a refused update, loss of an acknowledgement,
replayed messages, and command dispatch across commit. Test your platform's
reviewed recovery separately, including loss of communication and an empty
admissible command set. Record any claims you were unable to verify.
