# Phrase Master Pro

Phrase Master Pro is a PyQt6 desktop app for learning English phrases with a flashcard workflow, spaced repetition, fast filtering, and a polished study dashboard. It is designed for focused daily review and can be packaged into a single-file Windows `.exe`.

## Highlights
- Flashcard-style study flow with hidden meanings by default
- Spaced repetition states: `New`, `Learning`, `Review`, `Mastered`
- Search and filter by phrase status or due-today queue
- Keyboard shortcuts for fast review sessions
- Persistent local learning progress
- Single-file Windows build with embedded app icon

## Tech Stack
- Python 3
- PyQt6
- PyInstaller for Windows packaging

## Keyboard Shortcuts
- `Space`: reveal phrase details
- `Left Arrow`: previous phrase
- `Right Arrow`: next phrase
- `K`: mark as known
- `R`: mark for review later

## Run Locally
Install dependencies:

```bash
pip install -r requirements.txt
```

Start the desktop app:

```bash
python -m src.main
```

## Build Windows EXE
Install PyInstaller:

```powershell
python -m pip install pyinstaller
```

Build the single-file executable:

```powershell
.\build_exe.ps1
```

Output:

```text
dist/onefile/PhraseMasterPro.exe
```

## Data Format
Add phrase files to the `data/` folder using this structure:

```json
[
  {
    "phrase": "a bit",
    "translation_vi": "một chút",
    "meaning_en": "A small amount or degree.",
    "usage": "Used to describe a small quantity or to soften the meaning of an adjective or adverb.",
    "examples": [
      "I am feeling a bit tired today.",
      "Could you turn the volume down a bit?"
    ]
  }
]
```

## Project Structure
```text
phrase-master-pro/
|- data/                    Phrase JSON files
|- src/                     Application source
|- tools/                   Build helper scripts
|- build_exe.ps1            Windows build script
|- phrase_master_pro.spec   PyInstaller spec
|- requirements.txt         Python dependencies
|- run.py                   App entry point
```

## Notes
- Learning progress is stored locally in `progress.json`.
- The build script regenerates the Windows icon from `src/icon.svg`.
- The app can run from source or as a packaged Windows executable.
