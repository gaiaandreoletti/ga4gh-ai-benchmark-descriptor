# GA4GH AI Benchmark Descriptor

JSON schemas for describing an AI benchmark, recording each time a model or agent is run on it, and reporting the result, so that anyone can tell what a score means and whether two scores can be compared.

This is a draft from the Benchmarking substream of the GA4GH AI Work Stream. The schemas implement the plain-language requirements in *GA4GH AI Benchmark Descriptor: Minimum Requirements* (draft v0.3, Gaia Andreoletti, Sage Bionetworks). Status: **proposed, version 0.1.0**. Field names and requirement levels will change after substream review.

## The three records

```mermaid
flowchart LR
  BD["Benchmark descriptor<br/>written once per benchmark version<br/>(questions 1 to 5)"] --> RC["Run card<br/>one per execution<br/>(question 6)"]
  RC --> RR["Result record<br/>sent to the AI Artifact Registry<br/>(question 7)"]
```

| Record | Schema | Written by | Answers |
| --- | --- | --- | --- |
| Benchmark descriptor | [`benchmark-descriptor.schema.json`](schemas/v0.1/benchmark-descriptor.schema.json) | The benchmark's owner | 1. What is it and who looks after it? 2. What does it measure? 3. What are the test cases? 4. What are the reference answers or assessment criteria? 5. How is it scored? |
| Run card | [`run-card.schema.json`](schemas/v0.1/run-card.schema.json) | Whoever runs the benchmark | 6. What was tested, and under which conditions? |
| Result record | [`result-record.schema.json`](schemas/v0.1/result-record.schema.json) | Whoever runs the benchmark, or the verifier | 7. What result came back? |

Shared building blocks (contacts, licenses, checksums, DRS file references, ontology terms, and the `notReported` object) are in [`common.schema.json`](schemas/v0.1/common.schema.json).

Keeping the run card separate is what lets one benchmark serve both a hosted commercial model and a locally run open-weights model: only the run card differs.

## Requirement levels

In the draft, "Must have" items are `required` in the schema and "Nice to have" items are optional properties. Some items are required only in some cases, written as `if`/`then` rules:

| Rule | Where |
| --- | --- |
| Agents must list the tools they may use | descriptor, `testCases.cases[].allowedTools` |
| A starting context other than "none" needs setup and teardown steps | descriptor, `testCases.startingContext` |
| Test data from people needs GA4GH DUO terms | descriptor, `answers.dataUseConditions` |
| Hidden answers need a named neutral holder | descriptor, `answers.answerKey.holder` |
| An expert rubric needs the rubric and at least two raters | descriptor, `answers.answerKey` |
| Public test material needs the date it became public | descriptor, `answers.exposure.publicSince` |
| Conformance benchmarks need a pass rule | descriptor, `scoring.passRule` |
| A language model judge is never the primary scoring method | descriptor, `scoring.method` |
| Local models must give every setting and a checksum of the weights | run card |
| A fine-tuned model must say whether benchmark material was in the training data | run card, `model.fineTuning` |
| Verified results name the verifier | result record, `verifiedBy` |

A missing value is never left blank. Where a setting cannot be given, record why with `{"status": "provider_default" | "not_configurable" | "unknown" | "not_disclosed" | "not_applicable"}`.

Some rules need more than one record, so the validator checks them after the schemas: the run card points to a benchmark version that exists, repeats meet the benchmark's minimum, prescribed settings were used, every test case has an outcome, the pass rule outcome agrees with the repeats, and a hosted model with only an alias version carries an expiry date. The full mapping from each requirement to its field is in [`docs/requirements-mapping.md`](docs/requirements-mapping.md).

## Quick start

```bash
pip install -r requirements.txt
python tools/validate.py examples            # validate every record, then cross-check them
python tools/validate.py my-benchmark/       # your own folder of records
pytest -q                                    # the test suite
```

Output lists each file as `ok` or `FAIL` with the path of every error, followed by cross-record errors and warnings. The exit code is non-zero if anything failed.

## Examples

| Folder | What it shows |
| --- | --- |
| [`examples/gif-mcp-service-discovery`](examples/gif-mcp-service-discovery) | The worked example from the draft: finding TRS services through the GIF MCP server. One descriptor, two run cards (a hosted model and a local 4-bit model) and two results (10 of 10 passed; 8 of 10 passed, with check 5 failing twice). |
| [`examples/drs-conformance`](examples/drs-conformance) | A conformance benchmark descriptor for the DRS API, with a pass rule and a prescribed temperature of 0. |

Model names, versions, checksums, scores and costs in the examples are illustrative.

## Repository layout

```
schemas/v0.1/      JSON Schema 2020-12 files
examples/          valid example records
tools/validate.py  schema and cross-record validator
tests/             one test per rule in the draft
docs/              requirement mapping and open decisions
```

## Relation to other GA4GH work

- **AI Artifact Registry:** systems are identified by `registryId`; result records are sent back to the system's registry entry. How a model was trained belongs in its registry card, not here.
- **Agent Trace Protocol (Provenance substream):** run cards link to one trace per repeat, and `structured_checks` can read from the trace.
- **Conformance query set:** a conformance query set is a benchmark descriptor with `measures.kind` set to `conformance`; it needs no separate schema.
- **DRS and DUO:** test files are referenced by DRS URI with a checksum; data use conditions use DUO terms.

## Open decisions

See [`docs/open-decisions.md`](docs/open-decisions.md). In short: minimum repeats, how long results stay valid for hosted models, who may mark a result as verified, and who holds hidden answers.

## Contributing and license

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Licensed under the [Apache License 2.0](LICENSE).
