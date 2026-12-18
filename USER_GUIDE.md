# Demucs Audio Separation App - User-Friendly Updates

## What's New

The app now includes **helpful tooltips and descriptions** throughout the interface to guide first-time users. All descriptions are placed in dropdown menus and the Options window, keeping the main screen clean and simple.

---

## Device Selection (Click the CPU/GPU area)

### CPU (most PCs)
- Works on any computer
- Slower but reliable
- Recommended for most users

### CUDA (faster, NVIDIA GPU)
- **Only available if you have an NVIDIA graphics card**
- Much faster processing (3-10x faster depending on GPU)
- Significantly reduces processing time

**Tip:** If your computer has an NVIDIA GPU, CUDA will be enabled and shown as an option.

---

## Model Selection (Click the model dropdown)

Each model now shows a helpful description:

| Model | Description | Use Case |
|-------|-------------|----------|
| **htdemucs** (default) | Standard (recommended for most music) | General purpose, best starting point |
| **htdemucs_ft** | Fine-tuned (more accurate, slower) | When you want the highest quality |
| **htdemucs_6s** | 6 stems (separates more instruments) | For complex arrangements |
| **hdemucs_mmi** | Aggressive (better for complex mixes) | Difficult or heavily produced music |
| **mdx** | Alternative model | Try if htdemucs doesn't work well |
| **mdx_extra** | Enhanced (slower, more accurate) | High-quality requirement |
| **mdx_extra_q** | Quantized (faster variant) | Balance of speed and quality |
| **mdx_q** | Quantized (fastest, lower quality) | Speed is priority |
| **repro_mdx_a*** | Reproduction models | Experimental/advanced users |

**Beginner recommendation:** Start with `htdemucs` (the default). Switch to `htdemucs_ft` if results aren't good enough.

---

## Options Menu (Gear Icon)

Click the gear icon to open the Options window. Each setting has an explanation right next to it:

### Shifts
- **What it does:** Averages multiple predictions for better accuracy
- **Range:** 0-10
- **Default:** 0 (fastest)
- **Beginner tip:** Keep at 0. Increase to 2-4 only if quality is poor.

### Jobs
- **What it does:** How many CPU cores to use in parallel
- **Range:** 0-4 (0 = auto-detect)
- **Default:** 0 (let the system decide)
- **Beginner tip:** Leave at 0. Only increase if you want faster processing and have extra RAM.

### Overlap
- **What it does:** How much audio windows overlap during processing
- **Range:** 0.25 (fast) → 0.75 (slow but accurate)
- **Default:** 0.25
- **Beginner tip:** Try 0.5 if 0.25 gives poor results.

### Segment Length
- **What it does:** Process in time chunks to save memory
- **Example:** "30" = process 30-second chunks
- **Default:** Empty (auto - processes entire song at once)
- **Beginner tip:** Leave empty. Only set if your computer runs out of memory.

### Stem Mode
Two options:
1. **All 4 stems** (default)
   - Separates into: Vocals, Drums, Bass, Other
   - Most flexible and useful

2. **Vocals + accompaniment**
   - Just separates vocals from background music
   - Simpler output, useful if you only need vocals

### Output Format
Choose how to save the output:
1. **WAV** (default)
   - Highest quality, largest file size (~50-100MB per song)
   - No quality loss

2. **FLAC**
   - Lossless but compressed
   - Smaller than WAV (~30-50MB per song)
   - Lossless quality

3. **MP3**
   - Smallest file size (~5-10MB per song)
   - **Requires ffmpeg to be installed**
   - Some quality loss but acceptable for most uses

---

## First-Time User Workflow

1. **Install the app** - `python main.py`
2. **Choose a song** - Click the input file area
3. **Pick output folder** - Click the output folder area
4. **Device selection** - Use CPU (or CUDA if available)
5. **Model selection** - Leave as `htdemucs` (default, recommended)
6. **Options (optional)** - Click gear icon if you want to adjust settings
7. **Start** - Click the play button
8. **Wait** - Processing takes 2-10 minutes depending on song length and device
9. **Results** - Separated audio files appear in the output folder
10. **Listen** - Click on the stem buttons (Vocals, Drums, Bass, Other) to open files

---

## Tips for Best Results

- **Start simple:** Use default settings first
- **Device matters:** CUDA is 5-10x faster than CPU if available
- **Model choice:** `htdemucs` works for 90% of songs
- **Quality vs speed:** More shifts and higher overlap = better quality but slower
- **File format:** WAV is safest for quality; MP3 is fine if disk space is limited
- **Song length:** Longer songs take longer to process (usually linear)
- **First use:** Demucs models download on first run (~100MB download, one-time only)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "CUDA not found" | You don't have an NVIDIA GPU, use CPU instead |
| "ffmpeg not found" | Only needed for MP3 output. Use WAV or FLAC instead |
| "Out of memory" | Set Segment Length to 30-60 seconds in Options |
| "Poor quality" | Try `htdemucs_ft` model or increase Shifts to 2-4 |
| "Very slow" | Use CPU Shifts=0, Overlap=0.25 (defaults). Check if CUDA is available. |

---

## File Structure

After processing a song named `song.mp3`, outputs are saved as:
```
output_folder/
├── song/
│   ├── vocals.wav (or .flac/.mp3)
│   ├── drums.wav
│   ├── bass.wav
│   └── other.wav
```

Or if using "Vocals + accompaniment" mode:
```
output_folder/
├── song/
│   ├── vocals.wav
│   └── accompaniment.wav
```

---

## Updated as of: 2026-12-18

All descriptions are beginner-friendly and placed only in dropdowns and the Options menu, keeping the main UI clean and uncluttered.
