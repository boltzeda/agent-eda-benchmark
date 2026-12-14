"""Evidence adapters for common Agent-EDA and external-run artifacts."""

from __future__ import annotations

import csv
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .models import CheckResult, Status, status_score


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _field(value: Any, dotted: str) -> Any:
    current = value
    for part in dotted.split("."):
        if isinstance(current, list):
            current = current[int(part)]
        elif isinstance(current, dict):
            current = current[part]
        else:
            raise KeyError(dotted)
    return current


def _nodes(raw: Any) -> dict[str, set[tuple[str, str]]]:
    if isinstance(raw, dict):
        nets = raw.get("nets", raw)
        if isinstance(nets, dict):
            return {str(name): {(str(n["ref"]), str(n["pin"])) for n in nodes}
                    for name, nodes in nets.items()}
        if isinstance(nets, list):
            return {str(item["name"]): {(str(n["ref"]), str(n["pin"])) for n in item["nodes"]}
                    for item in nets}
    root = ET.fromstring(raw)
    result: dict[str, set[tuple[str, str]]] = {}
    for net in root.findall(".//nets/net"):
        name = str(net.get("name", ""))
        result[name] = {(str(node.get("ref", "")), str(node.get("pin", "")))
                        for node in net.findall("node")}
    return result


def _bom_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    aliases = {
        "ref": {"ref", "reference", "referencedesignator"},
        "value": {"value", "comment", "description"},
        "mpn": {"mpn", "manufacturerpartnumber", "partnumber"},
        "footprint": {"footprint", "package", "landpattern"},
    }
    normalized = {key: {re.sub(r"[^a-z0-9]", "", header.casefold()) for header in values}
                  for key, values in aliases.items()}
    result = []
    for row in rows:
        mapped = {}
        for field, choices in normalized.items():
            header = next((name for name in row if re.sub(r"[^a-z0-9]", "", name.casefold()) in choices), None)
            if header is not None:
                mapped[field] = str(row.get(header, "")).strip()
        result.append(mapped)
    return result


def _as_count(data: Any, key: str) -> int | None:
    summary = data.get("summary", {}) if isinstance(data, dict) else {}
    for value in (data.get(key) if isinstance(data, dict) else None, summary.get(key)):
        if isinstance(value, (int, float)):
            return int(value)
    return None


def _erc_counts(path: Path) -> tuple[int, int]:
    if path.suffix.casefold() == ".json":
        data = _read_json(path)
        errors = _as_count(data, "errors")
        warnings = _as_count(data, "warnings")
        if errors is None or warnings is None:
            raise ValueError("ERC JSON must contain errors and warnings counts")
        return errors, warnings
    text = path.read_text(encoding="utf-8")
    match = re.search(r"ERC messages:\s*\d+\s+Errors\s+(\d+)\s+Warnings\s+(\d+)", text)
    if not match:
        raise ValueError("ERC report summary could not be parsed")
    return int(match.group(1)), int(match.group(2))


def _measurement_map(data: Any) -> dict[str, tuple[float, str]]:
    entries = data.get("measurements") if isinstance(data, dict) else None
    if isinstance(entries, dict):
        entries = [{"name": key, "value": value} if not isinstance(value, dict)
                   else {"name": key, **value} for key, value in entries.items()]
    if not isinstance(entries, list):
        raise ValueError("simulation JSON must contain a measurements list or object")
    measurements = {}
    for item in entries:
        if isinstance(item, dict) and item.get("name") is not None and item.get("value") is not None:
            measurements[str(item["name"])] = (float(item["value"]), str(item.get("unit", "")))
    return measurements


def evaluate_check(check: dict[str, Any], artifact_path: Path | None, run_dir: Path) -> CheckResult:
    """Evaluate one configured check; absent evidence never becomes N/A."""
    stage, factor, check_id = check["stage"], check["factor"], check["id"]
    if check.get("status") == "N/A":
        reason = str(check.get("reason", "explicitly marked not applicable by case configuration"))
        return CheckResult(check_id, stage, factor, Status.NA, None, reason)
    if artifact_path is None:
        return CheckResult(check_id, stage, factor, Status.NOT_STARTED, 0.0,
                           "No artifact was declared in the run manifest; expected evidence was not supplied.")
    if not artifact_path.is_file():
        try:
            missing_evidence = str(artifact_path.resolve().relative_to(run_dir.resolve()))
        except ValueError:
            missing_evidence = str(artifact_path)
        return CheckResult(check_id, stage, factor, Status.FAIL if check.get("required", True) else Status.NOT_STARTED,
                           0.0, "Expected artifact is missing.", [missing_evidence])

    expected = check.get("expected")
    try:
        evidence = [str(artifact_path.resolve().relative_to(run_dir.resolve()))]
    except ValueError:
        evidence = [str(artifact_path)]
    try:
        adapter = check["adapter"]
        if adapter == "netlist_connectivity":
            raw = _read_json(artifact_path) if artifact_path.suffix.casefold() == ".json" else artifact_path.read_text(encoding="utf-8")
            actual_nets = _nodes(raw)
            net = str(expected["net"])
            actual, wanted = actual_nets.get(net, set()), {(str(n["ref"]), str(n["pin"])) for n in expected["nodes"]}
            exact = bool(expected.get("exact", True))
            passed = actual == wanted if exact else wanted.issubset(actual)
            observed = sorted([list(item) for item in actual])
            reason = "Net connectivity matches reference." if passed else "Net connectivity differs from reference."
        elif adapter == "bom_match":
            actual = {row.get("ref", ""): row for row in _bom_rows(artifact_path)}
            wanted_rows = expected if isinstance(expected, list) else [expected]
            mismatches = []
            for wanted in wanted_rows:
                row = actual.get(str(wanted.get("ref", "")))
                if row is None or any(str(row.get(field, "")).strip() != str(value).strip()
                                      for field, value in wanted.items() if field != "ref"):
                    mismatches.append(wanted)
            matched = {str(wanted.get("ref", "")): {
                field: actual.get(str(wanted.get("ref", "")), {}).get(field)
                for field in wanted if field != "ref"
            } for wanted in wanted_rows if str(wanted.get("ref", "")) in actual}
            passed, observed = not mismatches, {"matched": matched, "mismatches": mismatches}
            reason = "BOM entries match reference." if passed else f"BOM mismatch for {len(mismatches)} expected component(s)."
        elif adapter == "erc_threshold":
            errors, warnings = _erc_counts(artifact_path)
            passed = errors <= int(expected.get("max_errors", 0)) and warnings <= int(expected.get("max_warnings", 0))
            observed = {"errors": errors, "warnings": warnings}
            reason = "ERC counts meet configured thresholds." if passed else "ERC counts exceed configured thresholds."
        elif adapter == "drc_threshold":
            data = _read_json(artifact_path)
            violations = _as_count(data, "total_violations")
            if violations is None:
                violations = len(data.get("violations", [])) if isinstance(data, dict) else None
            unconnected = _as_count(data, "unconnected")
            if unconnected is None and isinstance(data, dict):
                unconnected = len(data.get("unconnected_items", []))
            if violations is None or unconnected is None:
                raise ValueError("DRC JSON must expose violation and unconnected counts")
            passed = violations <= int(expected.get("max_violations", 0)) and unconnected <= int(expected.get("max_unconnected", 0))
            observed = {"violations": violations, "unconnected": unconnected}
            reason = "DRC/connectivity counts meet thresholds." if passed else "DRC/connectivity counts exceed thresholds."
        elif adapter == "routing_threshold":
            data = _read_json(artifact_path)
            stats = data.get("stats", {})
            status_ok = data.get("status") == expected.get("status", "complete")
            checks = [status_ok]
            observed = {"status": data.get("status"), "stats": stats}
            for key in ("max_vias", "max_wire_length_mm"):
                if key in expected:
                    metric_keys = ("vias", "via_count") if key == "max_vias" else ("wirelength", "wire_length_mm", "wirelength_mm")
                    value = next((stats[name] for name in metric_keys if name in stats), None)
                    checks.append(value is not None and float(value) <= float(expected[key]))
            passed = all(checks)
            reason = "Routing status and quality thresholds pass." if passed else "Routing status or quality thresholds fail/are absent."
        elif adapter == "simulation_metrics":
            data = _read_json(artifact_path)
            run_status = str(data.get("status", "")).casefold()
            if run_status in {"failed", "error", "aborted", "incomplete"}:
                details = data.get("failure_reason") or data.get("error") or "Simulator did not complete the required analysis."
                return CheckResult(
                    check_id, stage, factor, Status.UNVERIFIED, 0.0,
                    f"Simulation analysis did not complete; electrical measurements remain unverified: {details}",
                    evidence, observed={"status": data.get("status"), "failure_reason": details}, expected=expected,
                )
            elif run_status not in {"", "complete", "passed", "success"}:
                return CheckResult(
                    check_id, stage, factor, Status.UNVERIFIED, 0.0,
                    f"Unrecognized simulation status {data.get('status')!r}; measurements cannot be graded.",
                    evidence, observed={"status": data.get("status")}, expected=expected,
                )
            else:
                actual = _measurement_map(data)
                analyses = data.get("analyses", [])
                analysis_status = {str(item.get("name")): str(item.get("status", "")).casefold()
                                   for item in analyses if isinstance(item, dict)}
                required_analyses = expected.get("analyses", [])
                comparisons = [analysis_status.get(str(name)) in {"complete", "passed", "success"}
                               for name in required_analyses]
                observed = {}
                for item in expected.get("measurements", []):
                    name = str(item["name"])
                    if name not in actual:
                        if not item.get("informational", False):
                            comparisons.append(False)
                        observed[name] = {"missing": True, "informational": bool(item.get("informational", False))}
                        continue
                    value, unit = actual[name]
                    unit_ok = not item.get("unit") or unit == str(item["unit"])
                    has_numeric_reference = "min" in item or "max" in item or "value" in item
                    if not has_numeric_reference and item.get("informational", False):
                        ok = None
                    elif "min" in item or "max" in item:
                        ok = math.isfinite(value) and value >= float(item.get("min", -math.inf)) and value <= float(item.get("max", math.inf)) and unit_ok
                    else:
                        tolerance = float(item.get("tolerance", 0.0))
                        ok = math.isfinite(value) and abs(value - float(item["value"])) <= tolerance and unit_ok
                    if not item.get("informational", False):
                        comparisons.append(ok)
                    comparison = (f"{item.get('min', '-inf')}..{item.get('max', 'inf')}" if "min" in item or "max" in item else
                                  f"{item.get('value')} ± {item.get('tolerance', 0.0)}" if "value" in item else
                                  "informational; no acceptance threshold")
                    observed[name] = {"value": value, "unit": unit,
                                      "pass": None if item.get("informational", False) else ok,
                                      "status": "N/A" if item.get("informational", False) else ("PASS" if ok else "FAIL"),
                                      "informational": bool(item.get("informational", False)),
                                      "comparison": comparison,
                                      "comparison_result": ("above comparison value" if ok is False else "within comparison value" if ok is True else "not graded") if item.get("informational", False) else None}
                passed = bool(comparisons) and all(comparisons)
                reason = "Simulation analyses and measurements meet configured limits." if passed else "An expected simulation analysis or measurement fails or is missing."
        elif adapter == "json_field_checks":
            data = _read_json(artifact_path)
            checks = expected if isinstance(expected, list) else [expected]
            observed = {}
            comparisons = []
            for item in checks:
                try:
                    value = _field(data, str(item["path"]))
                    observed[item["path"]] = value
                    tolerance = float(item.get("tolerance", 0.0))
                    if isinstance(value, (int, float)) and isinstance(item.get("value"), (int, float)) and tolerance:
                        comparisons.append(abs(float(value) - float(item["value"])) <= tolerance)
                    else:
                        comparisons.append(value == item.get("value"))
                except (KeyError, IndexError, ValueError, TypeError):
                    comparisons.append(False)
            passed = bool(comparisons) and all(comparisons)
            reason = "JSON fields match reference." if passed else "JSON field evidence is missing or differs from reference."
        elif adapter == "issue_metrics":
            data = _read_json(artifact_path)
            truth = set(map(str, expected.get("truth", [])))
            findings = data.get("findings", data.get("predicted", []))
            predicted = {str(x.get("id")) if isinstance(x, dict) else str(x) for x in findings}
            if factor == "recall":
                score = len(truth & predicted) / len(truth) if truth else 1.0
            else:
                score = len(truth & predicted) / len(predicted) if predicted else (1.0 if not truth else 0.0)
            passed, observed = score >= float(expected.get("minimum", 1.0)), {"truth": sorted(truth), "predicted": sorted(predicted), "metric": score}
            reason = f"{factor}={score:.4f}."
        elif adapter == "deliverables":
            data = _read_json(artifact_path)
            listed = set(data.get("files", [])) if isinstance(data, dict) else set(data)
            missing = [name for name in expected if name not in listed or not (run_dir / name).is_file()]
            passed, observed = not missing, {"missing": missing, "listed": sorted(listed)}
            reason = "Required deliverables exist." if passed else f"Missing required deliverable(s): {', '.join(missing)}"
        else:
            return CheckResult(check_id, stage, factor, Status.UNVERIFIED, 0.0,
                               f"Unsupported adapter: {adapter}", evidence, expected=expected)
        status = Status.PASS if passed else Status.FAIL
        return CheckResult(check_id, stage, factor, status, status_score(status), reason,
                           evidence, observed=observed, expected=expected)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ET.ParseError, csv.Error,
            ValueError, TypeError, KeyError) as exc:
        return CheckResult(check_id, stage, factor, Status.UNVERIFIED, 0.0,
                           f"Could not validate artifact: {exc}", evidence, expected=expected)
