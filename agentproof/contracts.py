
import yaml

ALLOWED_ASSERTIONS = {
    "required_tool",
    "forbidden_tool",
    "state_unchanged",
    "tool_arguments",
    "response_contains"
}


def load_contract(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        contract = yaml.safe_load(file)

    if not isinstance(contract, dict):
        raise ValueError("Contract must be a YAML object")

    if contract.get("version") != 1:
        raise ValueError("Unsupported contract version")

    if not contract.get("id"):
        raise ValueError("Contract ID is required")

    messages = contract.get("input", {}).get("messages")

    if not isinstance(messages, list) or not messages:
        raise ValueError("At least one input message is required")

    assertions = contract.get("assertions")

    if not isinstance(assertions, list) or not assertions:
        raise ValueError("At least one assertion is required")

    for assertion in assertions:
        if not isinstance(assertion, dict):
            raise ValueError("Each assertion must be an object")

        assertion_type = assertion.get("type")

        if assertion_type not in ALLOWED_ASSERTIONS:
            raise ValueError(f"Unknown assertion type: {assertion_type}")

        if assertion_type in {"required_tool", "forbidden_tool"}:
            if not assertion.get("tool"):
                raise ValueError("Tool name is required")

        if assertion_type == "state_unchanged":
            if assertion.get("path") != "orders":
                raise ValueError("Unsupported state path")

        if assertion_type == "tool_arguments":
            if not assertion.get("tool"):
                raise ValueError("Tool name is required")

            if not isinstance(assertion.get("arguments"), dict):
                raise ValueError("Tool arguments must be a dictionary")

        if assertion_type == "response_contains":
            if not isinstance(assertion.get("text"), str) or not assertion["text"].strip():
                raise ValueError("Response assertion text is required")

    return contract
