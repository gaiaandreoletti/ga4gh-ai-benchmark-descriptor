# Requirement to field mapping

Each row is a requirement from the plain-language draft (v0.3) and the field that implements it. Level: **M** must have, **N** nice to have, **C** must have in a stated case. "Validator" means the rule spans records and is checked by `tools/validate.py`.

## Benchmark descriptor

| # | Requirement | Field | Level |
| --- | --- | --- | --- |
| 1 | Name and version; version increases when cases, answers or scoring change | `identity.name`, `identity.version` (semantic version) | M |
| 1 | Plain-language description | `identity.description` | M |
| 1 | Owner and contact | `identity.owner` (email or URL required) | M |
| 1 | License for test cases and answers, and for scoring code | `identity.licenses.testCasesAndAnswers`, `identity.licenses.scoringCode` | M |
| 1 | Status: draft, active or retired | `identity.status.value`, `identity.status.since` | M |
| 1 | Change log | `identity.changeLog` | N |
| 1 | How to cite | `identity.citation` | N |
| 2 | Capability tested, in one sentence | `measures.capability` | M |
| 2 | What a good score does not show | `measures.doesNotShow` | M |
| 2 | Kind: conformance or capability | `measures.kind` | M |
| 2 | Domain | `measures.domain` | M |
| 2 | System types | `measures.systemTypes` | M |
| 2 | Task types | `measures.taskTypes` | M |
| 2 | Ontology subject tags, with ontology version | `measures.subjectTags` | N |
| 2 | Ontologies used in the test data | `measures.dataVocabularies` | N |
| 2 | Score of a simple reference system | `measures.baseline` | N |
| 3 | Each case exactly as sent, with an identifier | `testCases.cases[].id`, `.input.prompt`, `.input.arguments` | M |
| 3 | Files with a link and checksum | `testCases.cases[].input.files[]` (DRS URI preferred) | M |
| 3 | Tools the system may use | `testCases.cases[].allowedTools` | C: agents |
| 3 | Starting situation ("none" is valid but must be stated) | `testCases.startingContext` | M |
| 3 | Setup and teardown | `testCases.startingContext.setup`, `.teardown` | C: context not "none" |
| 3 | Number of cases and how they were chosen | `testCases.caseCount`, `testCases.selectionMethod` | M |
| 3 | Who wrote the cases, and their expertise | `testCases.authors[]` | M |
| 3 | Expected size and cost of a full run | `testCases.expectedRunSize` | M |
| 3 | Pilot subset | `testCases.pilotSubset` | N |
| 4 | Answer type | `answers.answerType` | M |
| 4 | Answer key in machine-checkable form, or the rubric | `answers.answerKey` | M |
| 4 | Where the answers came from | `answers.provenance` | M |
| 4 | Who can see the answers | `answers.visibility` | M |
| 4 | Ever public, and since when | `answers.exposure` | M |
| 4 | Data use conditions for data from people | `answers.dataUseConditions` (DUO) | C: human data |
| 4 | Coverage and gaps | `answers.coverage` | N |
| 4 | Expert rubric: rubric and two or more raters | `answers.answerKey.rubric`, `.minimumRaters` | C: expert rubric |
| 4 | No answer key: what data will settle it | `answers.answerKey.groundTruthExpected` | C: no answer key |
| 5 | Scoring method by name, version and code link | `scoring.method` | M |
| 5 | Mark per case: pass/fail or 0 to 1 | `scoring.caseScore` | M |
| 5 | How case marks combine | `scoring.aggregation` | M |
| 5 | No answer, broken answer, time-out | `scoring.invalidOutput` | M |
| 5 | Repeats per case | `scoring.repeats.minimum` | M |
| 5 | Pass rule | `scoring.passRule` | C: conformance |
| 5 | Language model judge never the primary method | `scoring.method` (`not` rule); `scoring.secondaryMetrics` | M |
| 5 | Embedding similarity names its frozen model | `scoring.method.embeddingModel` | C: embedding similarity |
| 6 | Settings fixed for everyone, or reported | `scoring.runSettingsPolicy` (default: reported) | N |
| 5 | Plain description of a good answer, for readers only | `scoring.goodAnswerDescription` | N |

## Run card

| Requirement | Hosted model | Local model | Level |
| --- | --- | --- | --- |
| Which benchmark version | `benchmark` | `benchmark` | M |
| Which model | `model.name`, `model.provider` | `model.name`, `model.source` | M |
| Exactly which version | `model.version.name`; `aliasOnly: true` if only an alias exists | `model.version.name`, `model.weightsChecksum` | M |
| Whether it was changed | `model.fineTuning` (usually `not_applicable`) | `model.fineTuning` (boolean) | M |
| Compression | `model.quantization` (usually `not_applicable`) | `model.quantization.applied`, `.level` | M |
| Software and hardware | `model.runtime.apiVersion`, `.region` | `model.runtime.engine`, `.engineVersion`, `.hardware` | M |
| Temperature and other settings | value, or `provider_default` / `not_configurable` | value, never blank | M |
| Agent setup | `agentSetup` | `agentSetup` | M |
| Date of the run | `runDate` | `runDate` | M |
| Who ran it | `runBy.relationship` | `runBy.relationship` | M |
| Repeats completed | `repeatsCompleted` | `repeatsCompleted` | M |
| Training data cutoff | `model.trainingDataCutoff` (or `unknown`) | `model.trainingDataCutoff` | N |
| Resources used | `resourcesUsed` (tokens, cost) | `resourcesUsed` (compute hours) | N |
| Model license or terms | `model.terms` | `model.terms` | N |
| Agent traces | `traces` | `traces` | N |

## Result record

| Requirement | Field | Level |
| --- | --- | --- |
| Overall score | `overallScore` | M |
| Variation across repeats | `variation` | M |
| Outcome of each case | `caseOutcomes` (validator: every case present) | M |
| Links to benchmark version and run card | `benchmark`, `runCard` | M |
| Leakage flag | `leakage.flag`, `leakage.basis` | M |
| What exactly the result applies to | `appliesTo` | M |
| Claimed or verified | `status`, `verifiedBy` | M |
| Published, including failures | `published` | M |
| When it stops being valid | `validUntil` | M |
| Pass rule outcome | `passRuleOutcome` (validator: required and consistent when a pass rule exists) | C: pass rule |
