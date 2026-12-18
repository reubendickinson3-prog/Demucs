# Demucs Audio Separation App - Final Setup

---

## Files Overview

### Main Files
- **`main.pyw`** - App launcher (no console window) - **USE THIS**
- **`main.py`** - App launcher with console (for debugging)
- **`launch_app.bat`** - Easy batch file launcher for Windows users
- **`Demucs/demucs_app.py`** - Main application code
- **`Demucs/demucs.png`** - UI artwork

### Documentation
- **`USER_GUIDE.md`** - Complete user manual for first-time users
- **`FRIENDLY_UI_CHANGES.md`** - Quick reference of UI improvements
- **`LAUNCH_GUIDE.md`** - How to run the app different ways

---

## Quick Start for Users

### Method 1: Double-click (Recommended)
1. Double-click **`launch_app.bat`**
2. App opens with no console window
3. Done!

### Method 2: Direct launch
1. Double-click **`main.pyw`**
2. App opens with no console window
3. Done!

---

## Key Features

✓ **No console window** - Clean GUI launch  
✓ **Friendly UI** - Helpful descriptions in dropdowns and options  
✓ **Beginner-friendly** - Default settings work great  
✓ **Advanced options** - Power users can tweak everything  
✓ **Multiple output formats** - WAV, FLAC, MP3  
✓ **GPU support** - Automatic CUDA detection  
✓ **Multiple models** - 11 different separation models to choose from  
✓ **Easy file browser** - Select input/output with native dialogs  

---

## System Requirements

- **Python 3.14+** (or 3.11+ if already installed)
- **PyTorch 2.11+** (included in requirements.txt)
- **Pillow 12.3+** (included in requirements.txt)
- **Tkinter** (usually included with Python)
- **Optional:** NVIDIA GPU with CUDA support for faster processing
- **Optional:** FFmpeg (only needed for MP3 output)

---

**First time only:**
- Demucs models download automatically (~100MB)
- Takes a few minutes on first run
- Subsequent runs are fast (models cached)

---


---

Created: 2026-12-18
