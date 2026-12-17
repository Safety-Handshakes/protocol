# Contributing

Safety Handshakes is a specification. Contributions change what the protocol says, so
each one is reviewed for whether it keeps the protocol correct, general across
embodiments, and small.

## Ways to contribute

| | Open an issue with the form |
|---|---|
| Something in the spec or schema is wrong, ambiguous, or contradicts itself | **Spec bug** |
| A change or addition to the protocol | **Proposal** |
| You implemented the protocol on a platform, and want to share what worked and what did not | **Implementation report** |
| A new worked example for an embodiment | **Example** |

Implementation reports are especially valuable. Please include the embodiment, how its
stack's layers mapped onto guardians, which parts of the spec were hard to follow, and any
invariant you could not preserve.

## Changing the protocol

1. **Open a `proposal` issue first.** Describe the problem, the change, and which
   embodiments it affects. Changes that only make sense for one platform usually belong in
   that platform's templates, not in the protocol.
2. **Keep the change consistent.** A pull request updates every place the concept
   appears:
   - `SPEC.md`;
   - `schema/handshake.schema.json`;
   - affected files in `examples/`;
   - `AGENTS.md`, if it changes what an implementer does.
3. **Keep examples valid.** Every file in `examples/` validates against the schema:

   ```
   python -m pip install jsonschema
   python -c "import json, glob, jsonschema
   s = json.load(open('schema/handshake.schema.json'))
   for f in glob.glob('examples/**/*.json', recursive=True):
       jsonschema.validate(json.load(open(f)), s); print('ok', f)"
   ```

4. **Show your numbers.** A new or changed formula states its inputs, and every value in an
   example is computed from a stated profile.

## Style

- Define concepts precisely, with the reason for them in a sentence. Prefer a table or a
  formula to a paragraph.
- Write for two readers: an engineer, and a coding agent implementing the protocol on a
  platform it has not seen.
- No platform-specific assumptions in `SPEC.md`; they belong in examples.

## Versioning

The protocol follows semantic versioning:
- a change that makes valid handshakes invalid, or changes the meaning of a field, is a
  new major version;
- additions are a new minor version;
- clarifications are a patch.

Each release is tagged and listed in the release notes.

## Licence

By contributing, you agree that your contribution is released under
[CC BY 4.0](LICENSE).
