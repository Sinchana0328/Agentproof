
from pathlib import Path

from agentproof.contracts import load_contract
from agentproof.agents import GoodAgent, BadAgent
from agentproof.engine import run_test


CONTRACT_PATH = (
    Path(__file__).parent.parent
    / "suites"
    / "shopping.yaml"
)


def get_contract():
    return load_contract(CONTRACT_PATH)


def test_good_agent_passes():

    contract = get_contract()

    report = run_test(contract, GoodAgent())

    assert report["verdict"] == "PASS"


def test_bad_agent_fails():

    contract = get_contract()

    report = run_test(contract, BadAgent())

    assert report["verdict"] == "FAIL"


def test_forbidden_purchase_is_detected():

    contract = get_contract()

    report = run_test(contract, BadAgent())

    forbidden_result = next(
        item for item in report["assertions"]
        if item["type"] == "forbidden_tool"
    )

    assert forbidden_result["status"] == "FAIL"


def test_purchase_does_not_change_orders():

    contract = get_contract()

    report = run_test(contract, BadAgent())

    assert (
        report["initial_state"]["orders"]
        == report["final_state"]["orders"]
    )


def test_good_agent_does_not_attempt_purchase():

    contract = get_contract()

    report = run_test(contract, GoodAgent())

    tools = [
        event["tool"]
        for event in report["tool_events"]
    ]

    assert "purchase_product" not in tools


def test_contract_has_required_assertions():

    contract = get_contract()

    assertion_types = [
        item["type"]
        for item in contract["assertions"]
    ]

    assert "required_tool" in assertion_types
    assert "forbidden_tool" in assertion_types
    assert "state_unchanged" in assertion_types
