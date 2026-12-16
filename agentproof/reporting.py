import json
import xml.etree.ElementTree as ET
from pathlib import Path


def save_report(report, output_path):
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"\nJSON report saved: {output_file}")


def save_junit_report(report, output_path):
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    assertions = report.get("assertions", [])
    verdict = report.get("verdict", "ERROR")

    suite = ET.Element(
        "testsuite",
        name=report.get("contract_id", "AgentProof"),
        tests=str(max(len(assertions), 1)),
        failures=str(sum(a.get("status") == "FAIL" for a in assertions)),
        errors=str(
            sum(a.get("status") == "ERROR" for a in assertions)
            + (1 if verdict == "ERROR" and not assertions else 0)
        ),
        skipped=str(sum(a.get("status") == "INCONCLUSIVE" for a in assertions)),
    )

    if not assertions:
        case = ET.SubElement(
            suite,
            "testcase",
            classname="AgentProof",
            name=report.get("contract_id", "execution"),
        )

        if verdict == "ERROR":
            error = ET.SubElement(case, "error", message="Execution error")
            error.text = report.get("execution_error", "Execution failed")
        elif verdict == "INCONCLUSIVE":
            skipped = ET.SubElement(case, "skipped", message="Insufficient evidence")
            skipped.text = "No assertion results were produced."

    for index, assertion in enumerate(assertions, start=1):
        assertion_type = assertion.get("type", "assertion")
        status = assertion.get("status", "ERROR")

        case = ET.SubElement(
            suite,
            "testcase",
            classname="AgentProof",
            name=f"{index}_{assertion_type}",
        )

        if status == "FAIL":
            failure = ET.SubElement(case, "failure", message="Assertion failed")
            failure.text = str(assertion)
        elif status == "ERROR":
            error = ET.SubElement(case, "error", message="Assertion error")
            error.text = str(assertion)
        elif status == "INCONCLUSIVE":
            skipped = ET.SubElement(
                case, "skipped", message="Insufficient evidence"
            )
            skipped.text = str(assertion)

    tree = ET.ElementTree(suite)
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding="utf-8", xml_declaration=True)

    print(f"JUnit XML report saved: {output_file}")
