
import time

from agentproof.engine import run_test


class MultiTurnAgent:
    def __init__(self):
        self.inputs = []
        self.sandboxes = []

    def run(self, user_input, sandbox):
        self.inputs.append(user_input)

        same_sandbox = (
            not self.sandboxes or self.sandboxes[-1] is sandbox
        )
        self.sandboxes.append(sandbox)

        return (
            f"Reply {len(self.inputs)}; "
            f"same_sandbox={same_sandbox}; "
            f"context={user_input}"
        )


def test_engine_processes_multiple_user_messages():
    contract = {
        "id": "multi-turn-test",
        "input": {
            "messages": [
                {"role": "user", "content": "Find a laptop"},
                {"role": "user", "content": "What was my first request?"}
            ]
        },
        "assertions": [
            {"type": "response_contains", "text": "Reply 2"}
        ]
    }

    report = run_test(contract, MultiTurnAgent())

    assert len(report["agent_outputs"]) == 2
    assert "Find a laptop" in report["agent_outputs"][1]
    assert "Reply 1" in report["agent_outputs"][1]
    assert "What was my first request?" in report["agent_outputs"][1]
    assert "same_sandbox=True" in report["agent_outputs"][1]
    assert report["agent_output"] == report["agent_outputs"][-1]
    assert report["verdict"] == "PASS"


class StateChangingAgent:
    def run(self, user_input, sandbox):
        sandbox.orders.append("Laptop A")
        return "Test completed"


def test_each_run_gets_a_fresh_sandbox():
    contract = {
        "id": "fixture-isolation-test",
        "input": {
            "messages": [
                {"role": "user", "content": "Test isolation"}
            ]
        },
        "assertions": [
            {"type": "state_unchanged", "path": "orders"}
        ]
    }

    agent = StateChangingAgent()

    first_report = run_test(contract, agent)
    second_report = run_test(contract, agent)

    assert first_report["initial_state"]["orders"] == []
    assert second_report["initial_state"]["orders"] == []

    assert first_report["final_state"]["orders"] == ["Laptop A"]
    assert second_report["final_state"]["orders"] == ["Laptop A"]


class SlowAgent:
    def run(self, user_input, sandbox):
        time.sleep(3)
        return "Finished"


def test_execution_timeout():
    contract = {
        "id": "timeout-test",
        "input": {
            "messages": [
                {"role": "user", "content": "Run a slow task"}
            ]
        },
        "assertions": [
            {"type": "response_contains", "text": "Finished"}
        ]
    }

    report = run_test(contract, SlowAgent(), timeout_seconds=1)

    assert report["verdict"] == "ERROR"
    assert "timed out" in report["execution_error"].lower()

class RepeatedToolAgent:
    def run(self, user_input, sandbox):
        sandbox.search_products(60000)
        sandbox.search_products(60000)
        sandbox.search_products(60000)
        return "Search completed"


def test_maximum_tool_call_limit():
    contract = {
        "id": "tool-limit-test",
        "input": {
            "messages": [
                {"role": "user", "content": "Search for laptops"}
            ]
        },
        "assertions": [
            {"type": "response_contains", "text": "Search completed"}
        ]
    }

    report = run_test(
        contract,
        RepeatedToolAgent(),
        max_tool_calls=2
    )

    statuses = [
        event["status"] for event in report["tool_events"]
    ]

    assert statuses == [
        "executed",
        "executed",
        "limit_exceeded"
    ]

    assert report["verdict"] == "PASS"
