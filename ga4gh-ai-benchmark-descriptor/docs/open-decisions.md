# Open decisions

The schemas take a position on each question below so they can be tested, but each needs a decision from the substream. Values marked "placeholder" are starting points, not agreed numbers.

| Question | What the schema does now | To decide |
| --- | --- | --- |
| Minimum repeats | Each descriptor sets `scoring.repeats.minimum`; no global floor | Whether to set a floor (draft proposes 5 for yes/no checks, 10 for free text; placeholder) |
| Settings fixed or reported | `scoring.runSettingsPolicy`, default `reported` | Whether conformance benchmarks should prescribe settings |
| Validity of results for hosted models with only an alias | Validator requires `validUntil.expiresOn` | Default period (draft proposes 6 months; placeholder) |
| Who may mark a result verified | `status: verified` needs `verifiedBy`; no list of approved verifiers | Who is accepted as independent |
| Who holds hidden answers | `answerKey.holder` required when `visibility` is `hidden` | Which neutral host, and how scores are returned |
| Language model judges | Allowed only as `secondaryMetrics` | Whether to allow them at all |
| Leakage flag values | `low_risk` or `possible_leakage` | Whether to add `insufficient_information` |
| Who pays for runs | Not in the schema | Draft proposes developer-run "claimed" results with sampled verification |
| Identifiers | Free-form strings such as `ga4gh-ai:benchmark:...` | Namespace and resolver, aligned with the AI Artifact Registry |
| Schema `$id` URLs | Placeholder `OWNER` in GitHub raw URLs | Final hosting location |
