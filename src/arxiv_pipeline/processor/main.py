import argparse
from pathlib import Path


def process_archive(archive_path: Path, output_dir: Path) -> None:
    """POC entry point. TAR streaming and PDF parsing are implemented next."""
    if not archive_path.exists():
        raise FileNotFoundError(f"Archive not found: {archive_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Ready to process {archive_path} into {output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process one arXiv TAR archive")
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    process_archive(args.archive, args.output)
