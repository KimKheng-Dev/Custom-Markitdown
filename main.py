"""Convert supported documents from input/ to Markdown in output/."""

from __future__ import annotations

import logging
import argparse
import shutil
from pathlib import Path

from markitdown import MarkItDown

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
HISTORY_DIR = BASE_DIR / "history"
MAX_FILE_SIZE_MB = 100

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".xls",
    ".csv",
    ".html",
    ".htm",
}

LOGGER = logging.getLogger(__name__)


def get_unique_path(directory: Path, filename: str) -> Path:
    """Return a non-existing path, adding a numeric suffix when necessary."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate

    suffix = candidate.suffix
    stem = candidate.stem
    counter = 1
    while True:
        candidate = directory / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def process_document(file_path: Path, converter: MarkItDown) -> str | None:
    """Convert one document and archive its source after a successful conversion."""
    output_path = get_unique_path(OUTPUT_DIR, f"{file_path.stem}.md")
    temp_path: Path | None = None

    try:
        result = converter.convert(str(file_path))
        temp_path = get_unique_path(OUTPUT_DIR, f".{file_path.stem}.tmp.md")
        temp_path.write_text(result.markdown, encoding="utf-8")
        temp_path.replace(output_path)
        temp_path = None

        history_path = get_unique_path(HISTORY_DIR, file_path.name)
        try:
            shutil.move(str(file_path), str(history_path))
        except OSError:
            LOGGER.exception(
                "Converted %s to %s, but could not archive the source; "
                "the source remains in input and the Markdown output was kept",
                file_path.name,
                output_path.name,
            )
            return "archive failed: source could not be moved to history"
    except Exception as error:
        LOGGER.exception("Failed to process %s; source remains in input", file_path.name)
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        return f"conversion failed: {error}"

    LOGGER.info("Converted %s to %s and archived source", file_path.name, output_path.name)
    return None


def clean_output(confirm: bool | None = None) -> int:
    """Remove files directly inside output/ after confirmation."""
    files = [path for path in OUTPUT_DIR.iterdir() if path.is_file()]
    if not files:
        LOGGER.info("Output folder is already empty.")
        return 0

    if confirm is None:
        answer = input(f"Delete {len(files)} generated file(s) from {OUTPUT_DIR}? [y/N] ")
        confirm = answer.strip().lower() in {"y", "yes"}
    if not confirm:
        LOGGER.info("Cleanup cancelled.")
        return 0

    for path in files:
        path.unlink()
    LOGGER.info("Removed %d file(s) from output.", len(files))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Process supported files and return a nonzero status if any conversion fails."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--clean-output",
        action="store_true",
        help="delete generated files in output/ after confirmation",
    )
    args = parser.parse_args([] if argv is None else argv)

    for directory in (INPUT_DIR, OUTPUT_DIR, HISTORY_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    if args.clean_output:
        return clean_output()

    files = sorted(path for path in INPUT_DIR.iterdir() if path.is_file())
    if not files:
        LOGGER.info("Input folder is empty.")
        return 0

    supported_files = [
        file_path for file_path in files
        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        and file_path.stat().st_size <= MAX_FILE_SIZE_MB * 1024 * 1024
    ]
    converter = MarkItDown() if supported_files else None
    processed = 0
    failures: list[tuple[str, str]] = []
    skipped = 0
    oversized = 0

    for file_path in files:
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            LOGGER.warning("Skipping unsupported file: %s", file_path.name)
            skipped += 1
        elif file_path.stat().st_size > MAX_FILE_SIZE_MB * 1024 * 1024:
            reason = f"file exceeds the {MAX_FILE_SIZE_MB} MB size limit"
            LOGGER.warning("Skipping %s: %s", file_path.name, reason)
            failures.append((file_path.name, reason))
            oversized += 1
        else:
            assert converter is not None
            failure_reason = process_document(file_path, converter)
            if failure_reason is None:
                processed += 1
            else:
                failures.append((file_path.name, failure_reason))

    LOGGER.info(
        "Summary: %d converted, %d failed (%d oversized), %d unsupported, %d files found",
        processed,
        len(failures),
        oversized,
        skipped,
        len(files),
    )
    for filename, reason in failures:
        LOGGER.error("Failed: %s — %s", filename, reason)
    return int(bool(failures))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    raise SystemExit(main(__import__("sys").argv[1:]))
