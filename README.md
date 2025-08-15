# AI Resume Generator (Desktop)

A simple, sellable desktop app that turns raw candidate details into an ATS-friendly resume using OpenAI and exports it to PDF.

## Features
- Tkinter GUI (runs offline except for the AI call)
- OpenAI-powered resume writing (structured JSON → clean PDF)
- Themes: Professional, Minimalist, Creative
- Optional LinkedIn summary & Cover Letter
- Save/Load input JSON
- Package as an .exe with PyInstaller

## Quick Start

1) **Python 3.10+** recommended.

2) Create a virtual environment and install deps:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

3) Set your OpenAI API key:
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="sk-..."
# macOS/Linux
export OPENAI_API_KEY="sk-..."
```

4) Run the app:
```bash
python main.py
```

## Build a distributable (EXE / App)
Install PyInstaller and build:
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --add-data "sun-valley.tcl;." main.py
```
The executable will be in `dist/`.

> Tip: You can bundle fonts, a nicer ttk theme, and your own icon with PyInstaller flags.

## How to Use (Service Workflow)

1. On the **Input** tab, paste the candidate details:
   - Links, Skills (comma-separated)
   - Experience / Projects / Education (one item per line with helpful delimiters)
2. Go to **Settings**, ensure your **API key** and **model** are set.
3. Click **Generate with AI** → check the **Preview** tab.
4. Choose a style and **Export PDF**.
5. Deliver the PDF (and optionally LinkedIn summary / cover letter) to your client.

## Notes
- The app never sends files or personal data anywhere except to OpenAI for text generation.
- Output quality improves with specific, quantifiable achievements in the input.
- Models tested: `gpt-4o-mini`, `gpt-4o`. You can change via Settings.

## License
MIT


## New Feature: Multiple Resume Templates
You can now select from **Professional**, **Minimalist**, or **Creative** style when exporting the PDF.
