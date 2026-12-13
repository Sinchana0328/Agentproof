
import json
from pathlib import Path


def save_report(report, output_path):

    output_file = Path(output_path)

    # Create reports folder if it does not exist
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print(f"\nReport saved successfully: {output_file}")
