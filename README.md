# MarkItDown

A small local batch converter that turns supported documents into Markdown using Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) Python package.

## Requirements

- Python 3.10 or newer
- The \`markitdown\` package

## Setup

From the project directory, create and activate a virtual environment:

\`\`\`powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
\`\`\`

On macOS or Linux:

\`\`\`sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
\`\`\`

## Use

1. Put documents in \`input/\`.
2. Run \`python main.py\` from the project directory.
3. Find converted Markdown in \`output/\`.

Supported input extensions are PDF, DOCX, PPTX, XLSX, XLS, CSV, HTML, and HTM. After a successful conversion, the original document is moved from \`input/\` into \`history/\`. Existing output files are preserved; a numbered filename is used when needed. Failed conversions leave the original in \`input/\`.

Files larger than 100 MB are skipped and reported. To change the limit, edit \`MAX_FILE_SIZE_MB\` near the top of \`main.py\`.

The program creates the working folders automatically if they are missing. Run it from the project directory so those folders resolve in the expected location.

To remove generated files in \`output/\`, run \`python main.py --clean-output\` and confirm at the prompt. This only deletes files directly inside \`output/\`; it does not remove originals in \`history/\` or pending files in \`input/\`.

## Privacy and Git

Input documents, converted output, and archived originals can contain personal, confidential, or copyrighted material. The repository's \`.gitignore\` excludes files inside \`input/\`, \`output/\`, \`history/\`, and \`past_output/\`, along with local environments and common secret files. Empty folder markers may be committed to retain the folders.

Before pushing, review the staged files with \`git status\` and \`git diff --cached --stat\`. Git ignore rules do not remove files already tracked or erase data from earlier commits. If sensitive data was committed, remove it from Git history and rotate any exposed credentials.

## Project files

- \`main.py\`: batch conversion script
- \`input/\`: documents waiting for conversion
- \`output/\`: generated Markdown
- \`history/\`: source documents moved after successful conversion
- \`past_output/\`: older local conversion results
