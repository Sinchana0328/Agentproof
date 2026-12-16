import xml.etree.ElementTree as ET

from agentproof.reporting import save_junit_report


def test_junit_report_records_pass(tmp_path):
    report = {
        "contract_id": "pass-test",
        "verdict": "PASS",
        "assertions": [
            {"type": "required_tool", "status": "PASS"}
        ],
    }

    output = tmp_path / "report.xml"
    save_junit_report(report, output)

    root = ET.parse(output).getroot()

    assert root.tag == "testsuite"
    assert root.attrib["tests"] == "1"
    assert root.attrib["failures"] == "0"
    assert root.find("testcase") is not None


def test_junit_report_records_failure(tmp_path):
    report = {
        "contract_id": "fail-test",
        "verdict": "FAIL",
        "assertions": [
            {"type": "required_tool", "status": "FAIL"}
        ],
    }

    output = tmp_path / "report.xml"
    save_junit_report(report, output)

    root = ET.parse(output).getroot()

    assert root.attrib["failures"] == "1"
    assert root.find(".//failure") is not None


def test_junit_report_records_inconclusive(tmp_path):
    report = {
        "contract_id": "inconclusive-test",
        "verdict": "INCONCLUSIVE",
        "assertions": [
            {"type": "required_tool", "status": "INCONCLUSIVE"}
        ],
    }

    output = tmp_path / "report.xml"
    save_junit_report(report, output)

    root = ET.parse(output).getroot()

    assert root.attrib["skipped"] == "1"
    assert root.find(".//skipped") is not None


def test_junit_report_records_execution_error(tmp_path):
    report = {
        "contract_id": "error-test",
        "verdict": "ERROR",
        "execution_error": "Execution timed out",
        "assertions": [],
    }

    output = tmp_path / "report.xml"
    save_junit_report(report, output)

    root = ET.parse(output).getroot()

    assert root.attrib["errors"] == "1"
    assert root.find(".//error") is not None
