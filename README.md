# File Organizer

A Python forensic file scanner and smart sorter. Recursively scans a directory for documents (`.txt`, `.pdf`, `.docx`), detects which course or subject each file belongs to using keyword pattern matching, and generates a structured organization report — without moving a single file until you approve.

## Features

- **Read-only scan** — Nothing is moved or deleted until you decide
- **Multi-format support** — Reads `.txt` natively, `.pdf` via pypdf, `.docx` via pandoc
- **Smart course detection** — Pattern-matches filenames and content against configurable subject categories
- **Confidence scoring** — Each file rated high / medium / low / unknown detection confidence
- **JSON export** — Full analysis saved to `file_analysis.json` for review or scripting
- **Folder structure preview** — Shows exactly how files would be reorganized before any action

## Detected Categories (configurable)

| Category | Keywords |
|----------|----------|
| AC_Circuits | ac, circuit, transformer, voltage, impedance... |
| Safety_Industrial | safety, hazard, PPE, lockout, confined space... |
| Instrumentation_Controls | instrument, PLC, sensor, calibration... |
| Energy_Systems | energy, HVAC, efficiency, renewable... |
| General_Technical | chapter, formula, exam, quiz... |

## Requirements

```bash
pip install pypdf
# Optional but recommended:
# pandoc (for .docx reading) — https://pandoc.org/installing.html
```

## Usage

```bash
python file_organizer.py
```

Follow the prompts to select which folder to scan (Documents, Downloads, Desktop, or custom path). The script will:

1. Scan all supported files recursively
2. Print a full organization report to the terminal
3. Save `file_analysis.json` with detailed metadata

## Output Example

```
📁 SUGGESTED FOLDER STRUCTURE
├── AC_Circuits/        (12 files, 4.2 MB)
├── General_Technical/  (7 files, 1.8 MB)
└── Uncategorized/      (3 files, 0.5 MB)
```

## License

MIT
