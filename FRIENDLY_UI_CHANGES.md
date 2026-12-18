# Friendly UI Improvements for First-Time Users

## Device Dropdown (CPU / CUDA)
- **CPU (most PCs)** - Standard processor, works on any computer
- **CUDA (faster, NVIDIA GPU)** - Only available if you have an NVIDIA graphics card. Much faster if available.

## Model Selection Dropdown
Each model has a brief description to help users choose:
- **htdemucs** - Standard (recommended for most music)
- **htdemucs_ft** - Fine-tuned (more accurate, slower)
- **htdemucs_6s** - 6 stems (separates more instruments)
- **hdemucs_mmi** - Aggressive (better for complex mixes)
- **mdx** - Alternative model (may work better on certain genres)
- **mdx_extra** - Enhanced MDX (slower, more accurate)
- **mdx_extra_q** - Quantized (faster variant of extra)
- **mdx_q** - Quantized MDX (fastest, lower quality)
- Plus reproduction models (mdx variants)

**Recommendation for beginners:** Start with `htdemucs` (the default). It's the best balance of quality and speed for most music.

## Options Menu (Gear Icon)
Each setting now has a helpful description explaining what it does and when to adjust it:

### Shifts
- **Description:** Number of predictions to average. Higher = more accurate but slower.
- **Default:** 0 (fastest)
- **For beginners:** Keep at 0 unless you need better quality

### Jobs
- **Description:** Parallel jobs (0 = auto-detect, higher uses more CPU). Faster but uses more RAM.
- **Default:** 0 (auto-detect - recommended)
- **For beginners:** Keep at 0 to let the system decide

### Overlap
- **Description:** Window overlap (0.25 = fast, 0.75 = slow but more accurate)
- **Default:** 0.25 (fastest)
- **For beginners:** Keep at 0.25 unless results are poor

### Segment Length
- **Description:** Process songs in chunks (empty = auto). Lower uses less RAM but slower. e.g., '30' for 30s chunks.
- **Default:** Empty (auto - recommended)
- **For beginners:** Only change if you run out of memory

### Stem Mode
- **Description:** 
  - **All 4 stems:** Separates into vocals, drums, bass, and other (default, most useful)
  - **Vocals + accompaniment:** Just separates vocals from everything else
- **Default:** All 4 stems

### Output Format
- **Description:**
  - **WAV:** Highest quality, largest files
  - **FLAC:** Lossless, compressed (good middle ground)
  - **MP3:** Smallest files, requires ffmpeg (lossy quality)
- **Default:** WAV (best quality)
- **For beginners:** Keep WAV unless file size is a problem

---

All descriptions appear in the Options menu (gear icon), not on the main screen, keeping the main UI clean and uncluttered.
