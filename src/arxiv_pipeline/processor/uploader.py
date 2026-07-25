from pathlib import Path
from typing import Any


def upload_markdown(
    s3_client: Any,
    local_path: Path,
    destination_bucket: str,
    destination_key: str,
) -> None:
    """
    Upload one Markdown file to the output S3 bucket.
    """
    if not local_path.exists():
        raise FileNotFoundError(f"Markdown file does not exist: {local_path}")

    print(
        f"Uploading Markdown to "
        f"s3://{destination_bucket}/{destination_key}"
    )

    s3_client.upload_file(
        Filename=str(local_path),
        Bucket=destination_bucket,
        Key=destination_key,
        ExtraArgs={
            "ContentType": "text/markdown",
        },
    )

    print(
        f"Markdown uploaded successfully: "
        f"s3://{destination_bucket}/{destination_key}"
    )
