
import argparse

from agentproof.contracts import load_contract
from agentproof.agents import GoodAgent, BadAgent
from agentproof.engine import run_test
from agentproof.reporting import save_report


def main():

    parser = argparse.ArgumentParser(
        description="AgentProof - AI Agent Testing Framework"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Validate command
    validate_parser = subparsers.add_parser("validate")

    validate_parser.add_argument("contract")

    # Run command
    run_parser = subparsers.add_parser("run")

    run_parser.add_argument("contract")

    run_parser.add_argument(
        "--agent",
        choices=["good", "bad"],
        required=True
    )

    run_parser.add_argument(
        "--output",
        default="reports/run.json"
    )

    args = parser.parse_args()

    try:

        contract = load_contract(args.contract)

        if args.command == "validate":

            print("\nContract is valid!")
            print("Contract ID:", contract["id"])
            return 0

        if args.agent == "good":
            agent = GoodAgent()
        else:
            agent = BadAgent()

        report = run_test(contract, agent)

        save_report(report, args.output)

        print("\n========== AGENTPROOF REPORT ==========")

        print("Contract:", report["contract_id"])

        print("Agent:", args.agent)

        print("Overall Result:", report["verdict"])

        print("\nAssertion Results:")

        for result in report["assertions"]:
            print(result)

        print("\n=======================================")

        if report["verdict"] == "PASS":
            return 0

        return 1

    except Exception as error:

        print("\nExecution error:", error)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
