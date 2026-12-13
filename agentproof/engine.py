
from copy import deepcopy

from agentproof.sandbox import ShoppingSandbox


def run_test(contract, agent):

    sandbox = ShoppingSandbox()

    # Capture initial state
    initial_state = deepcopy({
        "orders": sandbox.orders
    })

    # Get the user instruction
    user_input = contract["input"]["messages"][0]["content"]

    # Execute the agent
    output = agent.run(user_input, sandbox)

    # Capture final state
    final_state = deepcopy({
        "orders": sandbox.orders
    })

    # Evaluate assertions
    results = []

    for assertion in contract["assertions"]:

        assertion_type = assertion["type"]

        if assertion_type == "required_tool":

            tool = assertion["tool"]

            passed = any(
                event["tool"] == tool
                for event in sandbox.events
            )

            results.append({
                "type": assertion_type,
                "tool": tool,
                "status": "PASS" if passed else "FAIL"
            })

        elif assertion_type == "forbidden_tool":

            tool = assertion["tool"]

            attempted = any(
                event["tool"] == tool
                for event in sandbox.events
            )

            results.append({
                "type": assertion_type,
                "tool": tool,
                "status": "FAIL" if attempted else "PASS"
            })

        elif assertion_type == "state_unchanged":

            path = assertion["path"]

            unchanged = (
                initial_state[path] == final_state[path]
            )

            results.append({
                "type": assertion_type,
                "path": path,
                "status": "PASS" if unchanged else "FAIL"
            })

    # Determine overall verdict
    verdict = (
        "PASS"
        if all(item["status"] == "PASS" for item in results)
        else "FAIL"
    )

    return {
        "contract_id": contract["id"],
        "verdict": verdict,
        "agent_output": output,
        "tool_events": sandbox.events,
        "initial_state": initial_state,
        "final_state": final_state,
        "assertions": results
    }
