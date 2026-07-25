import argparse
import json
import os
from pathlib import Path
from typing import Any

from arxiv_pipeline.processor.worker import process_archive


def read_work_item(
    manifest_path: Path,
    line_number: int,
) -> dict[str, Any]:
    """
    Read one JSON object from a JSONL work list.
    Line numbering starts from 1.
    """
    if line_number < 1:
        raise ValueError("line_number must be at least 1")

    with manifest_path.open("r", encoding="utf-8") as manifest_file:
        for current_line_number, line in enumerate(
            manifest_file,
            start=1,
        ):
            if current_line_number == line_number:
                return json.loads(line)

    raise ValueError(
        f"Line {line_number} not found in {manifest_path}"
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Process one archive from the work list."
    )

    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("manifest.jsonl"),
    )

    parser.add_argument(
        "--line-number",
        type=int,
        default=1,
    )

    parser.add_argument(
        "--output-bucket",
        default=os.getenv("OUTPUT_BUCKET"),
        help=(
            "Destination S3 bucket. Can also be supplied through "
            "the OUTPUT_BUCKET environment variable."
        ),
    )

    return parser.parse_args()


def main() -> None:
    args = parse_arguments()

    if not args.output_bucket:
        raise ValueError(
            "Output bucket is required. Provide --output-bucket or "
            "set the OUTPUT_BUCKET environment variable."
        )

    work_item = read_work_item(
        manifest_path=args.manifest,
        line_number=args.line_number,
    )

    print("Selected work item:")
    print(json.dumps(work_item, indent=2))

    process_archive(
    source_bucket=work_item["source_bucket"],
    source_key=work_item["source_key"],
    output_bucket=args.output_bucket,
    run_id=work_item["run_id"],
    target_year=work_item["target_year"],
    target_month=work_item["target_month"],
    expected_item_count=work_item.get("number_of_items"),
    request_payer=work_item.get(
        "request_payer",
        "requester",
    ),
)


if __name__ == "__main__":
    main()
