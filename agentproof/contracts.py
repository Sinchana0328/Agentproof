
import yaml


ALLOWED_ASSERTIONS = {
    "required_tool",
    "forbidden_tool",
    "state_unchanged",
    "tool_arguments",
    "response_contains"
}


def load_contract(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            contract = yaml.safe_load(file)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML format: {error}") from error

    if not isinstance(contract, dict):
        raise ValueError("Contract must be a YAML object")

    if contract.get("version") != 1:
        raise ValueError("Unsupported contract version")

    if not isinstance(contract.get("id"), str) or not contract["id"].strip():
        raise ValueError("Contract ID is required")

    input_data = contract.get("input")

    if not isinstance(input_data, dict):
        raise ValueError("Input must be a YAML object")

    messages = input_data.get("messages")

    if not isinstance(messages, list) or not messages:
        raise ValueError("At least one input message is required")

    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("Each message must be an object")

        if not isinstance(message.get("role"), str) or not message["role"].strip():
            raise ValueError("Each message must have a valid role")

        if not isinstance(message.get("content"), str):
            raise ValueError("Each message must have text content")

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
            tool = assertion.get("tool")

            if not isinstance(tool, str) or not tool.strip():
                raise ValueError("Tool name is required")

        elif assertion_type == "state_unchanged":
            if assertion.get("path") != "orders":
                raise ValueError("Unsupported state path")

        elif assertion_type == "tool_arguments":
            tool = assertion.get("tool")

            if not isinstance(tool, str) or not tool.strip():
                raise ValueError("Tool name is required")

            if not isinstance(assertion.get("arguments"), dict):
                raise ValueError("Tool arguments must be a dictionary")

        elif assertion_type == "response_contains":
            text = assertion.get("text")

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Response assertion text is required")

    return contract
