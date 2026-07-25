#!/usr/bin/env python3
"""Validate a deterministic optimization-study contract.

The script validates study design and confirmation evidence. It does not run
DOE, solve CAD/FEM models, or prove that an optimum is globally or physically valid.
"""

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

from validation_common import present


DIRECTIONS = {"minimize", "maximize", "target"}
OPERATORS = {"<=", "<", ">=", ">", "=="}
STATUSES = {"planned", "running", "complete", "superseded"}
APPROVALS = {"not_selected", "selected_pending_confirmation", "confirmed"}
CONFIRMATION_FIELDS = {"authoritative_rebuild", "independent_fine_mesh", "analytical_check", "dfm_review"}


def validate(data):
    errors = []
    warnings = []
    if not isinstance(data, dict):
        return {"verdict": "FAIL", "errors": ["study root must be an object"], "warnings": []}
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    study = data.get("study") if isinstance(data.get("study"), dict) else {}
    for key in ("id", "revision", "baseline_analysis_contract", "status", "seed"):
        if not present(study.get(key)):
            errors.append(f"study.{key} is required")
    if study.get("status") not in STATUSES:
        errors.append(f"study.status must be one of {sorted(STATUSES)}")
    if not isinstance(study.get("seed"), int) or isinstance(study.get("seed"), bool):
        errors.append("study.seed must be an integer")

    objectives = data.get("objectives")
    variables = data.get("variables")
    constraints = data.get("constraints")
    noise = data.get("noise_variables")
    confirmations = data.get("confirmation_runs")
    for name, value in (("objectives", objectives), ("variables", variables), ("constraints", constraints), ("noise_variables", noise), ("confirmation_runs", confirmations)):
        if not isinstance(value, list):
            errors.append(f"{name} must be a list")
    objectives = objectives if isinstance(objectives, list) else []
    variables = variables if isinstance(variables, list) else []
    constraints = constraints if isinstance(constraints, list) else []
    noise = noise if isinstance(noise, list) else []
    confirmations = confirmations if isinstance(confirmations, list) else []
    if not objectives:
        errors.append("at least one objective is required")
    if not variables:
        errors.append("at least one design variable is required")
    if not constraints:
        errors.append("at least one requirement-linked constraint is required")

    for name, items, id_key in (("objectives", objectives, "id"), ("variables", variables, "name")):
        keys = [item.get(id_key) for item in items if isinstance(item, dict)]
        if len(keys) != len(set(keys)):
            errors.append(f"{name} {id_key} values must be unique")

    for index, objective in enumerate(objectives):
        if not isinstance(objective, dict):
            errors.append(f"objectives[{index}] must be an object")
            continue
        for key in ("id", "quantity", "direction", "unit"):
            if not present(objective.get(key)):
                errors.append(f"objectives[{index}].{key} is required")
        if objective.get("direction") not in DIRECTIONS:
            errors.append(f"objectives[{index}].direction must be one of {sorted(DIRECTIONS)}")
        if objective.get("direction") == "target" and not isinstance(objective.get("target"), (int, float)):
            errors.append(f"objectives[{index}].target is required for target direction")

    for index, variable in enumerate(variables):
        if not isinstance(variable, dict):
            errors.append(f"variables[{index}] must be an object")
            continue
        for key in ("name", "unit", "lower", "upper", "manufacturing_resolution"):
            if not present(variable.get(key)):
                errors.append(f"variables[{index}].{key} is required")
        lower, upper, resolution = variable.get("lower"), variable.get("upper"), variable.get("manufacturing_resolution")
        if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in (lower, upper, resolution)):
            errors.append(f"variables[{index}] bounds and resolution must be finite numeric")
        elif not lower < upper:
            errors.append(f"variables[{index}].lower must be less than upper")
        elif resolution <= 0 or resolution > upper - lower:
            errors.append(f"variables[{index}].manufacturing_resolution must be positive and no larger than range")

    requirement_ids = []
    for index, constraint in enumerate(constraints):
        if not isinstance(constraint, dict):
            errors.append(f"constraints[{index}] must be an object")
            continue
        for key in ("requirement_id", "quantity", "operator", "limit", "unit"):
            if not present(constraint.get(key)):
                errors.append(f"constraints[{index}].{key} is required")
        requirement_ids.append(constraint.get("requirement_id"))
        if constraint.get("operator") not in OPERATORS:
            errors.append(f"constraints[{index}].operator must be one of {sorted(OPERATORS)}")
        if not isinstance(constraint.get("limit"), (int, float)) or not math.isfinite(constraint.get("limit", math.nan)):
            errors.append(f"constraints[{index}].limit must be finite numeric")
    duplicates = sorted(str(key) for key, count in Counter(requirement_ids).items() if key and count > 1)
    if duplicates:
        warnings.append(f"multiple constraints share requirement IDs: {duplicates}; confirm this is intentional")

    for index, item in enumerate(noise):
        if not isinstance(item, dict):
            errors.append(f"noise_variables[{index}] must be an object")
            continue
        for key in ("name", "unit", "distribution", "source"):
            if not present(item.get(key)):
                errors.append(f"noise_variables[{index}].{key} is required")

    sampling = data.get("sampling")
    if not isinstance(sampling, dict):
        errors.append("sampling must be an object")
    else:
        for key in ("method", "requested_samples", "failed_design_policy", "surrogate_validation"):
            if not present(sampling.get(key)):
                errors.append(f"sampling.{key} is required")
        if not isinstance(sampling.get("requested_samples"), int) or isinstance(sampling.get("requested_samples"), bool) or sampling.get("requested_samples", 0) <= 0:
            errors.append("sampling.requested_samples must be a positive integer")

    outputs = data.get("outputs")
    if not isinstance(outputs, dict):
        errors.append("outputs must be an object")
    else:
        for key in ("run_table", "sensitivity", "pareto_candidates", "robustness"):
            if not present(outputs.get(key)):
                errors.append(f"outputs.{key} is required")

    for index, confirmation in enumerate(confirmations):
        if not isinstance(confirmation, dict):
            errors.append(f"confirmation_runs[{index}] must be an object")
            continue
        for key in ("candidate_id", "status", *sorted(CONFIRMATION_FIELDS)):
            if not present(confirmation.get(key)):
                errors.append(f"confirmation_runs[{index}].{key} is required")

    selection = data.get("selection")
    if not isinstance(selection, dict):
        errors.append("selection must be an object")
        selection = {}
    approval = selection.get("approval_status")
    if approval not in APPROVALS:
        errors.append(f"selection.approval_status must be one of {sorted(APPROVALS)}")
    if approval in {"selected_pending_confirmation", "confirmed"}:
        if not present(selection.get("candidate_id")) or not present(selection.get("rationale")):
            errors.append("selected candidate requires candidate_id and rationale")
        selected = [item for item in confirmations if isinstance(item, dict) and item.get("candidate_id") == selection.get("candidate_id")]
        if not selected:
            errors.append("selected candidate requires a matching confirmation run")
        elif approval == "confirmed":
            for index, confirmation in enumerate(selected):
                if confirmation.get("status") != "pass":
                    errors.append(f"confirmed candidate confirmation_runs[{index}].status must be pass")
                for field in CONFIRMATION_FIELDS:
                    if confirmation.get(field) != "pass":
                        errors.append(f"confirmed candidate requires {field}=pass")
    if study.get("status") == "complete" and approval == "not_selected":
        warnings.append("completed study has no selected candidate")

    if errors:
        verdict = "FAIL"
    elif approval == "confirmed":
        verdict = "PASS"
    else:
        verdict = "CONDITIONAL"
        warnings.append("study structure is valid but no candidate has completed confirmation")
    return {"verdict": verdict, "errors": errors, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    try:
        data = json.loads(args.study.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        result = {"verdict": "FAIL", "errors": [str(exc)], "warnings": []}
    else:
        result = validate(data)
    if args.as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(result["verdict"])
        for error in result["errors"]:
            print(f"ERROR: {error}")
        for warning in result["warnings"]:
            print(f"WARNING: {warning}")
    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
