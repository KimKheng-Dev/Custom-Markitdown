# MarkItDown

Convert documents into Markdown files on your computer with Microsoft's
[MarkItDown](https://github.com/microsoft/markitdown).

## What it does

1. Reads supported documents from \`input/\`.
2. Writes converted Markdown files to \`output/\`.
3. Moves each successfully converted original to \`history/\`.

Existing files are preserved. If a filename is already in use, the converter
adds a number to the new filename. If conversion fails, the original stays in
\`input/\` and the failure is reported.

## Setup

You need Python 3.10 or newer.

### Windows (PowerShell)

\`\`\`powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
\`\`\`

### macOS or Linux

\`\`\`sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
\`\`\`

## Convert documents

1. Place documents in \`input/\`.
2. From the project folder, run:

   \`\`\`sh
   python main.py
   \`\`\`

3. Find the Markdown files in \`output/\`. Successfully converted originals are
   moved to \`history/\`.

Supported formats: PDF, DOCX, PPTX, XLSX, XLS, CSV, HTML, and HTM.

Files larger than **100 MB** are skipped and reported. To change the limit, edit
\`MAX_FILE_SIZE_MB\` near the top of \`main.py\`. Skipped and failed files remain
in \`input/\`.

The working folders are created automatically if needed. Run the command from
the project folder.

## Clear converted files

To delete generated files directly inside \`output/\`, run:

\`\`\`sh
python main.py --clean-output
\`\`\`

Confirm at the prompt to proceed. This cleanup does not delete files in
\`input/\` or \`history/\`.

## Keep your documents private

Documents and converted text may contain private or copyrighted information.
The \`.gitignore\` excludes files inside \`input/\`, \`output/\`, \`history/\`, and
\`past_output/\`, as well as local environments and common secret files.

Before pushing changes, review what Git will include:

\`\`\`sh
git status
git diff --cached --stat
\`\`\`

Ignore rules do not remove files that Git already tracks or erase data from
earlier commits. If sensitive data was committed, remove it from the repository
history and rotate any exposed credentials.
