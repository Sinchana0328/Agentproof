import multiprocessing
from copy import deepcopy
from agentproof.sandbox import ShoppingSandbox


def _run_test(contract, agent, max_tool_calls=None):
    sandbox = ShoppingSandbox(max_tool_calls=max_tool_calls)
    initial_state = deepcopy({"orders": sandbox.orders})

    conversation_history = []
    outputs = []

    # Process every message in the contract in order.
    for message in contract["input"]["messages"]:
        role = message["role"]
        content = message["content"]

        if role.lower() == "user":
            # Preserve the original input format for the first turn.
            # Subsequent turns receive the conversation history.
            if not conversation_history:
                user_input = content
            else:
                user_input = "\n".join(conversation_history)
                user_input += f"\nUser: {content}"

            output = agent.run(user_input, sandbox)
            outputs.append(output)

            conversation_history.append(f"User: {content}")
            conversation_history.append(f"Assistant: {output}")

        else:
            conversation_history.append(f"{role.capitalize()}: {content}")

    final_output = outputs[-1] if outputs else None

    final_state = deepcopy({"orders": sandbox.orders})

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

            unchanged = initial_state[path] == final_state[path]

            results.append({
                "type": assertion_type,
                "path": path,
                "status": "PASS" if unchanged else "FAIL"
            })

        elif assertion_type == "tool_arguments":
            tool = assertion["tool"]
            expected_arguments = assertion["arguments"]

            passed = any(
                event["tool"] == tool
                and event.get("arguments") == expected_arguments
                for event in sandbox.events
            )

            results.append({
                "type": assertion_type,
                "tool": tool,
                "expected_arguments": expected_arguments,
                "status": "PASS" if passed else "FAIL"
            })

        elif assertion_type == "response_contains":
            expected_text = assertion["text"]

            passed = any(
                isinstance(output, str)
                and expected_text.lower() in output.lower()
                for output in outputs
            )

            results.append({
                "type": assertion_type,
                "expected_text": expected_text,
                "status": "PASS" if passed else "FAIL"
            })

    if not results:
        verdict = "INCONCLUSIVE"
    elif any(item["status"] == "ERROR" for item in results):
        verdict = "ERROR"
    elif any(item["status"] == "INCONCLUSIVE" for item in results):
        verdict = "INCONCLUSIVE"
    elif all(item["status"] == "PASS" for item in results):
        verdict = "PASS"
    else:
        verdict = "FAIL"

    return {
        "contract_id": contract["id"],
        "verdict": verdict,
        "agent_output": final_output,
        "agent_outputs": outputs,
        "tool_events": sandbox.events,
        "initial_state": initial_state,
        "final_state": final_state,
        "assertions": results
    }


def _run_test_worker(connection, contract, agent, max_tool_calls):
    try:
        report = _run_test(contract, agent, max_tool_calls)
        connection.send(report)
    except BaseException as error:
        connection.send({
            "worker_error": str(error)
        })
    finally:
        connection.close()


def run_test(contract, agent, timeout_seconds=5, max_tool_calls=None):
    context = multiprocessing.get_context("spawn")
    parent_connection, child_connection = context.Pipe(duplex=False)

    process = context.Process(
        target=_run_test_worker,
        args=(child_connection, contract, agent, max_tool_calls)
    )

    try:
        process.start()
        child_connection.close()

        if parent_connection.poll(timeout_seconds):
            report = parent_connection.recv()
            process.join()

            if "worker_error" in report:
                return {
                    "contract_id": contract["id"],
                    "verdict": "ERROR",
                    "execution_error": report["worker_error"],
                    "assertions": []
                }

            return report

        process.terminate()
        process.join()

        return {
            "contract_id": contract["id"],
            "verdict": "ERROR",
            "execution_error": (
                f"Execution timed out after {timeout_seconds} seconds"
            ),
            "agent_output": None,
            "agent_outputs": [],
            "tool_events": [],
            "initial_state": {"orders": []},
            "final_state": {"orders": []},
            "assertions": []
        }

    finally:
        parent_connection.close()

        if process.is_alive():
            process.terminate()
            process.join()
