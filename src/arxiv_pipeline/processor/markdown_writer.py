from pathlib import Path


def save_markdown(
    text: str,
    output_path: Path,
    title: str | None = None,
) -> Path:
    """
    Save extracted PDF text as a Markdown file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    markdown_parts: list[str] = []

    if title:
        markdown_parts.append(f"# {title}")

    markdown_parts.append(text.strip())

    markdown_content = "\n\n".join(markdown_parts)

    output_path.write_text(
        markdown_content,
        encoding="utf-8",
    )

    print(f"Markdown saved: {output_path}")
    return output_path
