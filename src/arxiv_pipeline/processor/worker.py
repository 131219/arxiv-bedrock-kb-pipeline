from pathlib import Path

from arxiv_pipeline.processor.downloader import (
    create_s3_client,
    download_archive,
)
from arxiv_pipeline.processor.extractor import extract_archive
from arxiv_pipeline.processor.markdown_writer import save_markdown
from arxiv_pipeline.processor.pdf_parser import extract_pdf_text
from arxiv_pipeline.processor.uploader import upload_markdown


def process_archive(
    source_bucket: str,
    source_key: str,
    output_bucket: str,
    request_payer: str = "requester",
) -> None:
    """
    Download one TAR archive, extract it, convert one test PDF to Markdown,
    and upload the Markdown to the output S3 bucket.
    """

    archive_name = Path(source_key).name
    archive_id = Path(archive_name).stem

    archive_path = Path("data/archives") / archive_name
    extraction_directory = Path("data/extracted")
    markdown_directory = Path("data/markdown")

    s3_client = create_s3_client()

    download_archive(
        s3_client=s3_client,
        source_bucket=source_bucket,
        source_key=source_key,
        destination_path=archive_path,
        request_payer=request_payer,
    )

    extract_archive(
        archive_path=archive_path,
        destination_directory=extraction_directory,
    )

    pdf_files = sorted(extraction_directory.rglob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found inside {extraction_directory}"
        )

    # POC behavior: process only the first PDF from the TAR archive.
    first_pdf = pdf_files[0]

    print(f"Processing test PDF: {first_pdf}")

    extracted_text = extract_pdf_text(first_pdf)

    markdown_path = markdown_directory / f"{first_pdf.stem}.md"

    saved_markdown_path = save_markdown(
        text=extracted_text,
        output_path=markdown_path,
        title=first_pdf.stem,
    )

    output_key = (
        f"processed/{archive_id}/{saved_markdown_path.name}"
    )

    upload_markdown(
        s3_client=s3_client,
        local_path=saved_markdown_path,
        destination_bucket=output_bucket,
        destination_key=output_key,
    )

    print("Worker finished successfully.")
