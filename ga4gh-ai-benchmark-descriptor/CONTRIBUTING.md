# Contributing

This repository is a working draft of the Benchmarking substream of the GA4GH AI Work Stream. Comments and changes are welcome from anyone in the work stream.

## How to propose a change

1. Open an issue describing the problem and the requirement it affects (the question number from the plain-language draft helps).
2. For a schema change, open a pull request that updates, in the same change:
   - the schema in `schemas/`,
   - `docs/requirements-mapping.md`,
   - the examples, so they stay valid,
   - a test in `tests/` showing the new rule is enforced,
   - `CHANGELOG.md`.
3. CI runs the schema check, the validator on `examples/` and the tests. All three must pass.

## Conventions

- JSON Schema draft 2020-12.
- Field names in camelCase; enum values in snake_case.
- "Must have" items are `required`. "Nice to have" items are optional. Case-specific requirements use `if`/`then`.
- A missing value is never left blank: use the `notReported` object from `common.schema.json`.
- Rules that need more than one record go in `tools/validate.py`, with a test.
- Examples use illustrative values and say so.
