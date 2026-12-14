"""Each test maps to a requirement in the plain-language draft (v0.3)."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import cross_check, schema_errors  # noqa: E402

EX = ROOT / "examples"
GIF = EX / "gif-mcp-service-discovery"


def load(path):
    return json.loads(Path(path).read_text())


@pytest.fixture
def records():
    return {p.name: load(p) for p in GIF.glob("*.json")}


@pytest.mark.parametrize("path", sorted(EX.rglob("*.json")), ids=lambda p: str(p.relative_to(EX)))
def test_examples_are_valid(path):
    assert schema_errors(load(path)) == []


def test_examples_cross_check(records):
    errors, _ = cross_check(records)
    assert errors == []


# Question 2: what does it measure?
def test_descriptor_requires_what_score_does_not_show(records):
    d = copy.deepcopy(records["descriptor.json"])
    del d["measures"]["doesNotShow"]
    assert schema_errors(d)


# Question 3: tools are a must have for agents
def test_agent_benchmark_requires_allowed_tools(records):
    d = copy.deepcopy(records["descriptor.json"])
    del d["testCases"]["cases"][0]["allowedTools"]
    assert schema_errors(d)


# Question 3: setup and teardown when the starting context is not "none"
def test_starting_context_requires_setup(records):
    d = copy.deepcopy(records["descriptor.json"])
    del d["testCases"]["startingContext"]["setup"]
    assert schema_errors(d)


# Question 4: data use conditions for data from people
def test_human_data_requires_duo_terms(records):
    d = copy.deepcopy(records["descriptor.json"])
    d["answers"]["containsHumanData"] = True
    assert schema_errors(d)
    d["answers"]["dataUseConditions"] = [
        {"id": "DUO:0000042", "label": "general research use", "ontology": "DUO", "ontologyVersion": "2021-02-23"}
    ]
    assert schema_errors(d) == []


# Question 4: hidden answers are held by a named neutral party
def test_hidden_answers_require_holder(records):
    d = copy.deepcopy(records["descriptor.json"])
    d["answers"]["visibility"] = "hidden"
    assert schema_errors(d)


# Question 4: an expert rubric needs the rubric and at least two raters
def test_expert_rubric_requires_rubric_and_raters(records):
    d = copy.deepcopy(records["descriptor.json"])
    d["answers"]["answerType"] = "expert_rubric"
    assert schema_errors(d)
    d["answers"]["answerKey"].update({"rubric": "Must name the tissue and the main finding.", "minimumRaters": 2})
    assert schema_errors(d) == []


# Question 4: public material needs a date, to judge leakage
def test_public_material_requires_date(records):
    d = copy.deepcopy(records["descriptor.json"])
    del d["answers"]["exposure"]["publicSince"]
    assert schema_errors(d)


# Question 5: a language model is never the main mark
def test_language_model_judge_cannot_be_primary(records):
    d = copy.deepcopy(records["descriptor.json"])
    d["scoring"]["method"] = {"type": "language_model_judge", "name": "judge", "version": "1", "code": "x", "judge": {}}
    assert schema_errors(d)


# Question 5: a pass rule is a must have for conformance
def test_conformance_requires_pass_rule():
    d = load(EX / "drs-conformance" / "descriptor.json")
    del d["scoring"]["passRule"]
    assert schema_errors(d)


# Question 6: a local model must give every setting
def test_local_run_cannot_use_provider_default(records):
    card = copy.deepcopy(records["run-card-local.json"])
    card["settings"]["temperature"] = {"status": "provider_default"}
    assert schema_errors(card)


def test_local_run_requires_weights_checksum(records):
    card = copy.deepcopy(records["run-card-local.json"])
    del card["model"]["weightsChecksum"]
    assert schema_errors(card)


def test_fine_tuned_model_must_say_if_benchmark_material_was_used(records):
    card = copy.deepcopy(records["run-card-local.json"])
    card["model"]["fineTuning"] = {"fineTuned": True, "data": "In-house variant reports"}
    assert schema_errors(card)


# Question 6: repeats at least the benchmark minimum
def test_too_few_repeats_is_an_error(records):
    recs = copy.deepcopy(records)
    recs["run-card-local.json"]["repeatsCompleted"] = 3
    recs["result-local.json"]["variation"]["totalRepeats"] = 3
    errors, _ = cross_check(recs)
    assert any("repeats" in e for e in errors)


# Question 6: prescribed settings must be followed
def test_prescribed_setting_mismatch_is_an_error(records):
    recs = copy.deepcopy(records)
    recs["descriptor.json"]["scoring"]["runSettingsPolicy"] = {"mode": "prescribed", "prescribed": {"temperature": 0}}
    errors, _ = cross_check(recs)
    assert any("prescribes temperature" in e for e in errors)


# Question 7: every case has an outcome; failures are never left out
def test_missing_case_outcome_is_an_error(records):
    recs = copy.deepcopy(records)
    recs["descriptor.json"]["testCases"]["cases"].append(
        {"id": "case-2", "input": {"prompt": "Which services implement DRS?"}, "allowedTools": ["list_services"]}
    )
    errors, _ = cross_check(recs)
    assert any("case-2" in e for e in errors)


# Question 7: verified results name who verified them
def test_verified_requires_verifier(records):
    r = copy.deepcopy(records["result-local.json"])
    del r["verifiedBy"]
    assert schema_errors(r)


# Question 7: the pass rule outcome must agree with the repeats
def test_pass_rule_outcome_must_match_repeats(records):
    recs = copy.deepcopy(records)
    recs["result-local.json"]["passRuleOutcome"] = "meets_pass_rule"
    errors, _ = cross_check(recs)
    assert any("passRuleOutcome" in e for e in errors)


# Question 7: a hosted model with only an alias needs an expiry date
def test_alias_only_hosted_result_needs_expiry(records):
    recs = copy.deepcopy(records)
    recs["run-card-hosted.json"]["model"]["version"]["aliasOnly"] = True
    del recs["result-hosted.json"]["validUntil"]["expiresOn"]
    errors, _ = cross_check(recs)
    assert any("expiresOn" in e for e in errors)
