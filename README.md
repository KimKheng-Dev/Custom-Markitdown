# MarkItDown

A simple Python utility that converts documents into Markdown files using
Microsoft's [MarkItDown](https://github.com/microsoft/markitdown).

## Features

- Converts supported documents from `input/` into Markdown files in `output/`.
- Moves successfully converted original files to `history/`.
- Preserves existing files by adding a number when a destination filename already exists.
- Leaves failed or skipped files in `input/` and reports the issue.
- Skips files larger than the configured size limit (100 MB by default).
- Creates the working folders automatically when needed.
- Includes an option to clean generated files from `output/`.

## Requirements

- Python 3.10 or newer
- Dependencies listed in `requirements.txt`

## Installation

### Windows (PowerShell)

Run these commands from the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell prevents activation, you can run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS or Linux

Run these commands from the project folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Usage

1. Place the documents you want to convert in the `input/` folder.
2. Open a terminal in the project folder.
3. Run:

   ```sh
   python main.py
   ```

4. Find the converted Markdown files in `output/`.

After a successful conversion, the original file is moved to `history/`.
If conversion fails or the file is skipped, it remains in `input/`.

## Supported file formats

- PDF
- DOCX
- PPTX
- XLSX
- XLS
- CSV
- HTML
- HTM

## File size limit

Files larger than **100 MB** are skipped and reported. To change this limit,
edit `MAX_FILE_SIZE_MB` near the top of `main.py`.

Skipped and failed files remain in `input/`, so you can address the issue and
try again.

## Clean the output folder

To delete generated files directly inside `output/`, run:

```sh
python main.py --clean-output
```

Confirm at the prompt to continue. This command does not delete files in
`input/` or `history/`.

## Privacy and Git

Documents may contain private, confidential, or copyrighted information.
The project's `.gitignore` excludes files inside `input/`, `output/`, `history/`,
and `past_output/`, along with local environments and common secret files.

Before committing or pushing, review the files Git will include:

```sh
git status
git diff --cached --stat
```

**Important:** `.gitignore` does not remove files that Git already tracks or
erase them from earlier commits. If sensitive information was committed, remove
it from the repository history and rotate any exposed credentials.
