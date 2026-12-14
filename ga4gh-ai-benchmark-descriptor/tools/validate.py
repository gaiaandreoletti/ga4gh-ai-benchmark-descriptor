#!/usr/bin/env python3
"""Validate GA4GH AI benchmark records.

Checks each JSON file against its schema (picked from the file's recordType),
then checks the records against each other: run cards and results must point
to a benchmark version that exists, every test case must have an outcome, and
so on. Exit code 0 means no errors; warnings do not fail the run.

Usage:
    python tools/validate.py examples/gif-mcp-service-discovery
    python tools/validate.py path/to/descriptor.json path/to/run-card.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas" / "v0.1"
SCHEMA_FILES = {
    "benchmark_descriptor": "benchmark-descriptor.schema.json",
    "run_card": "run-card.schema.json",
    "result_record": "result-record.schema.json",
}


def load_registry() -> tuple[Registry, dict[str, dict]]:
    resources, schemas = [], {}
    for path in SCHEMA_DIR.glob("*.schema.json"):
        schema = json.loads(path.read_text())
        resources.append((schema["$id"], Resource.from_contents(schema)))
        schemas[path.name] = schema
    return Registry().with_resources(resources), schemas


def validator_for(record_type: str) -> Draft202012Validator:
    registry, schemas = load_registry()
    schema = schemas[SCHEMA_FILES[record_type]]
    return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())


def schema_errors(record: dict) -> list[str]:
    record_type = record.get("recordType")
    if record_type not in SCHEMA_FILES:
        return [f"recordType must be one of {sorted(SCHEMA_FILES)}, got {record_type!r}"]
    validator = validator_for(record_type)
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.absolute_path))
    return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in errors]


def key(ref: dict) -> tuple[str, str]:
    return ref["id"], ref["version"]


def cross_check(records: dict[str, dict]) -> tuple[list[str], list[str]]:
    """Checks that need more than one record. Returns (errors, warnings)."""
    errors, warnings = [], []
    descriptors = {key(r["identity"]): r for r in records.values() if r.get("recordType") == "benchmark_descriptor"}
    run_cards = {r["id"]: r for r in records.values() if r.get("recordType") == "run_card"}
    results = [(name, r) for name, r in records.items() if r.get("recordType") == "result_record"]

    for rid, card in run_cards.items():
        d = descriptors.get(key(card["benchmark"]))
        if d is None:
            warnings.append(f"run card {rid}: benchmark {key(card['benchmark'])} not among the files checked")
            continue
        minimum = d["scoring"]["repeats"]["minimum"]
        if card["repeatsCompleted"] < minimum:
            errors.append(f"run card {rid}: {card['repeatsCompleted']} repeats completed, benchmark requires at least {minimum}")
        policy = d["scoring"].get("runSettingsPolicy", {"mode": "reported"})
        if policy["mode"] == "prescribed":
            for setting, value in policy["prescribed"].items():
                if card["settings"].get(setting) != value:
                    errors.append(f"run card {rid}: benchmark prescribes {setting}={value}, run used {card['settings'].get(setting)!r}")
        version = card["model"]["version"]
        if card["system"]["deployment"] == "hosted" and version.get("aliasOnly"):
            warnings.append(f"run card {rid}: hosted model has only an alias version; the result must carry an expiry date")

    for name, res in results:
        rid = res["id"]
        card = run_cards.get(res["runCard"]["id"])
        if card is None:
            warnings.append(f"result {rid}: run card {res['runCard']['id']} not among the files checked")
        else:
            if key(card["benchmark"]) != key(res["benchmark"]):
                errors.append(f"result {rid}: benchmark {key(res['benchmark'])} differs from its run card's {key(card['benchmark'])}")
            if res["variation"]["totalRepeats"] != card["repeatsCompleted"]:
                errors.append(f"result {rid}: totalRepeats {res['variation']['totalRepeats']} differs from the run card's repeatsCompleted {card['repeatsCompleted']}")
            if card["system"]["deployment"] == "hosted" and card["model"]["version"].get("aliasOnly") and "expiresOn" not in res["validUntil"]:
                errors.append(f"result {rid}: hosted model with alias-only version needs validUntil.expiresOn")
            if res["appliesTo"]["model"]["version"] != card["model"]["version"]["name"]:
                errors.append(f"result {rid}: appliesTo model version differs from the run card")
        if res["variation"]["passedRepeats"] > res["variation"]["totalRepeats"]:
            errors.append(f"result {rid}: passedRepeats is greater than totalRepeats")
        for outcome in res["caseOutcomes"]:
            if outcome["passedRepeats"] > outcome["totalRepeats"]:
                errors.append(f"result {rid}: case {outcome['caseId']} passedRepeats is greater than totalRepeats")
        d = descriptors.get(key(res["benchmark"]))
        if d is None:
            continue
        case_ids = {c["id"] for c in d["testCases"]["cases"]}
        reported = [o["caseId"] for o in res["caseOutcomes"]]
        missing = case_ids - set(reported)
        unknown = set(reported) - case_ids
        if missing:
            errors.append(f"result {rid}: no outcome for cases {sorted(missing)}; failures are never left out")
        if unknown:
            errors.append(f"result {rid}: outcomes for cases not in the benchmark: {sorted(unknown)}")
        if len(reported) != len(set(reported)):
            errors.append(f"result {rid}: a case is reported more than once")
        check_ids = {c["id"] for c in d["scoring"]["method"].get("checks", [])}
        for outcome in res["caseOutcomes"]:
            for failed in outcome.get("failedChecks", []):
                if check_ids and failed["checkId"] not in check_ids:
                    errors.append(f"result {rid}: case {outcome['caseId']} reports unknown check {failed['checkId']}")
        if "passRule" in d["scoring"] and res.get("passRuleOutcome") in (None, "not_applicable"):
            errors.append(f"result {rid}: the benchmark has a pass rule, so passRuleOutcome must be given")
        if "passRule" in d["scoring"] and res.get("passRuleOutcome") in ("meets_pass_rule", "does_not_meet_pass_rule"):
            rule = d["scoring"]["passRule"]
            meets = res["variation"]["passedRepeats"] >= rule["minPassingRepeats"] * res["variation"]["totalRepeats"] / rule["ofRepeats"]
            expected = "meets_pass_rule" if meets else "does_not_meet_pass_rule"
            if res["passRuleOutcome"] != expected:
                errors.append(f"result {rid}: passRuleOutcome is {res['passRuleOutcome']} but the repeats give {expected}")
        if d["answers"]["exposure"]["everPublic"] and res["leakage"]["flag"] == "low_risk" and card is not None:
            cutoff = card["model"].get("trainingDataCutoff")
            if not isinstance(cutoff, str):
                warnings.append(f"result {rid}: test material is public and the training cutoff is not known; consider possible_leakage")
            elif cutoff >= d["answers"]["exposure"]["publicSince"]:
                warnings.append(f"result {rid}: training data ends after the test material became public; consider possible_leakage")
    return errors, warnings


def collect(paths: list[str]) -> list[Path]:
    files = []
    for p in map(Path, paths):
        files.extend(sorted(p.rglob("*.json")) if p.is_dir() else [p])
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", help="JSON files or folders of JSON files")
    args = parser.parse_args(argv)

    records, failed = {}, False
    for path in collect(args.paths):
        try:
            record = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            print(f"FAIL {path}: not valid JSON ({exc})")
            failed = True
            continue
        errs = schema_errors(record)
        if errs:
            failed = True
            print(f"FAIL {path}")
            for e in errs:
                print(f"     {e}")
        else:
            print(f"ok   {path}")
            records[str(path)] = record

    errors, warnings = cross_check(records)
    for w in warnings:
        print(f"warn {w}")
    for e in errors:
        print(f"FAIL {e}")
    return 1 if failed or errors else 0


if __name__ == "__main__":
    sys.exit(main())
