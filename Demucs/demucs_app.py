import os
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from PIL import Image, ImageDraw, ImageTk

try:
    import torch
except ImportError:
    torch = None


HOTSPOTS = (
    ("file_field", 318, 181, 1319, 236, "choose_file"),
    ("output_field", 318, 257, 1319, 312, "choose_output"),
    ("device_dropdown", 291, 352, 540, 405, "choose_device"),
    ("model_dropdown", 668, 352, 870, 405, "choose_model"),
    ("play", 910, 345, 1076, 413, "start_separation"),
    ("stop", 1093, 345, 1205, 413, "stop_separation"),
    ("gear", 1222, 345, 1334, 413, "open_options"),
    ("progress_trough", 205, 430, 1242, 464, "progress"),
    ("percent_text", 1238, 425, 1355, 469, "draw_percent"),
    ("status_text", 205, 466, 1320, 507, "draw_status"),
    ("vocals", 355, 628, 592, 744, "open_vocals"),
    ("drums", 612, 628, 848, 744, "open_drums"),
    ("bass", 866, 628, 1086, 744, "open_bass"),
    ("other", 1106, 628, 1328, 744, "open_other"),
)

DEBUG_COLORS = ("#ff3030", "#00e5ff", "#ffe600", "#ff35ce", "#55ff55", "#ff8c00")


class DemucsApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Demucs Stereo Deck")
        self.root.configure(bg="black")

        self.messages: queue.Queue[tuple[str, object]] = queue.Queue()
        self.process: subprocess.Popen[str] | None = None
        self.cancel_requested = threading.Event()
        self.worker: threading.Thread | None = None
        self.running = False
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar(value=str(Path.home() / "Music" / "Demucs"))
        self.model = tk.StringVar(value="htdemucs")
        self.device = tk.StringVar(value="CPU")
        self.status_text = tk.StringVar(value="Ready")
        self.percent_text = tk.StringVar(value="0%")
        self.cuda_available = bool(torch is not None and torch.cuda.is_available())
        self.models = (
            "htdemucs", "htdemucs_ft", "htdemucs_6s", "hdemucs_mmi",
            "mdx", "mdx_extra", "mdx_extra_q", "mdx_q",
            "repro_mdx_a", "repro_mdx_a_hybrid_only", "repro_mdx_a_time_only",
        )
        self.options = {
            "shifts": 0,
            "overlap": 0.25,
            "segment": "",
            "jobs": 0,
            "stem_mode": "All 4 stems",
            "format": "wav",
        }
        self.stem_paths: dict[str, Path] = {}
        self.debug_enabled = False
        self.debug_items: list[int] = []
        self.text_items: dict[str, int] = {}
        self.progress_item: int | None = None
        self._build_ui()
        self.root.after(100, self._drain_messages)

    def _build_ui(self) -> None:
        image_path = Path(__file__).with_name("demucs.png")

        with Image.open(image_path).convert("RGB") as source:
            self.image_width, self.image_height = source.size
            draw = ImageDraw.Draw(source)

            def patch(box: tuple[int, int, int, int], sample: tuple[int, int]) -> None:
                color = source.getpixel(sample)
                draw.rectangle(box, fill=color)

            patch((318, 181, 1319, 236), (300, 170))
            patch((318, 257, 1319, 312), (300, 250))
            patch((291, 352, 540, 405), (270, 420))
            patch((668, 352, 870, 405), (650, 420))
            patch((205, 430, 1242, 464), (190, 420))
            patch((1238, 425, 1355, 469), (1360, 420))
            patch((205, 466, 1320, 507), (190, 520))

            available_width = max(1, self.root.winfo_screenwidth() - 40)
            available_height = max(1, self.root.winfo_screenheight() - 80)
            self.scale = min(1.0, available_width / self.image_width,
                             available_height / self.image_height)
            self.canvas_width = round(self.image_width * self.scale)
            self.canvas_height = round(self.image_height * self.scale)
            resized = source.resize(
                (self.canvas_width, self.canvas_height), Image.Resampling.LANCZOS
            )
            self.background_image = ImageTk.PhotoImage(resized, master=self.root)

        window_x = max(0, (self.root.winfo_screenwidth() - self.canvas_width) // 2)
        window_y = max(0, (self.root.winfo_screenheight() - self.canvas_height) // 2)
        self.root.geometry(
            f"{self.canvas_width}x{self.canvas_height}+{window_x}+{window_y}"
        )
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(
            self.root, width=self.canvas_width, height=self.canvas_height,
            highlightthickness=0, borderwidth=0, cursor="arrow",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, image=self.background_image, anchor="nw")
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)
        self.root.bind("<F2>", self._toggle_debug)

        font_size = max(8, round(12 * self.scale))
        small_font = ("Consolas", max(8, round(10 * self.scale)), "bold")
        field_font = ("Consolas", font_size, "bold")
        self.text_items["file"] = self.canvas.create_text(
            round(328 * self.scale), round(208 * self.scale), text="Click to choose a song file",
            anchor="w", fill="#d9ecff", font=field_font,
        )
        self.text_items["output"] = self.canvas.create_text(
            round(328 * self.scale), round(284 * self.scale), text=str(self.output_path.get()),
            anchor="w", fill="#d9ecff", font=field_font,
        )
        self.text_items["device"] = self.canvas.create_text(
            round(415 * self.scale), round(378 * self.scale), text="CPU",
            anchor="center", fill="#67c8ff", font=small_font,
        )
        self.text_items["model"] = self.canvas.create_text(
            round(769 * self.scale), round(378 * self.scale), text="htdemucs",
            anchor="center", fill="#67c8ff", font=small_font,
        )
        self.progress_item = self.canvas.create_rectangle(
            round(205 * self.scale), round(430 * self.scale),
            round(205 * self.scale), round(464 * self.scale), fill="#2a9cff", outline="",
        )
        self.text_items["percent"] = self.canvas.create_text(
            round(1289 * self.scale), round(447 * self.scale), text="0%",
            anchor="center", fill="#d9ecff", font=small_font,
        )
        self.text_items["status"] = self.canvas.create_text(
            round(212 * self.scale), round(486 * self.scale), text="Ready",
            anchor="w", fill="#67c8ff", font=small_font,
        )

    def _image_coordinate(self, coordinate: int) -> float:
        return coordinate / self.scale

    def _hit_test(self, x: int, y: int) -> tuple | None:
        image_x = self._image_coordinate(x)
        image_y = self._image_coordinate(y)
        for hotspot in HOTSPOTS:
            _, x1, y1, x2, y2, _ = hotspot
            if x1 <= image_x <= x2 and y1 <= image_y <= y2:
                return hotspot
        return None

    def _on_click(self, event: tk.Event) -> None:
        hotspot = self._hit_test(event.x, event.y)
        if hotspot is None:
            return
        action = hotspot[5]
        actions = {
            "choose_file": self._choose_input,
            "choose_output": self._choose_output,
            "choose_device": self._choose_device,
            "choose_model": self._choose_model,
            "start_separation": self._start,
            "stop_separation": self._stop,
            "open_options": self._open_options,
            "open_vocals": lambda: self._open_stem("vocals"),
            "open_drums": lambda: self._open_stem("drums"),
            "open_bass": lambda: self._open_stem("bass"),
            "open_other": lambda: self._open_stem("other"),
            "progress": lambda: None,
            "draw_percent": lambda: None,
            "draw_status": lambda: None,
        }
        actions[action]()

    def _on_motion(self, event: tk.Event) -> None:
        self.canvas.configure(cursor="hand2" if self._hit_test(event.x, event.y) else "arrow")

    def _toggle_debug(self, _event: tk.Event | None = None) -> str:
        self.debug_enabled = not self.debug_enabled
        self._draw_debug_overlay()
        return "break"

    def _draw_debug_overlay(self) -> None:
        for item in self.debug_items:
            self.canvas.delete(item)
        self.debug_items.clear()
        if not self.debug_enabled:
            return

        for index, (name, x1, y1, x2, y2, _action) in enumerate(HOTSPOTS):
            color = DEBUG_COLORS[index % len(DEBUG_COLORS)]
            coordinates = tuple(round(value * self.scale) for value in (x1, y1, x2, y2))
            outline = self.canvas.create_rectangle(
                *coordinates, outline=color, width=2, fill=""
            )
            label_y = max(0, coordinates[1] - 15)
            label = self.canvas.create_text(
                coordinates[0] + 3, label_y, text=name, fill=color,
                anchor="nw", font=("Consolas", 9, "bold"),
            )
            self.debug_items.extend((outline, label))

    def _choose_input(self) -> None:
        if self.running:
            return
        selected = filedialog.askopenfilename(
            title="Choose an audio file",
            filetypes=(("Audio files", "*.mp3 *.wav *.flac *.m4a *.aac *.ogg *.opus *.wma"),
                       ("All files", "*.*")),
        )
        if selected:
            self.input_path.set(selected)
            name = Path(selected).name
            self.canvas.itemconfigure(self.text_items["file"], text=self._fit_text(name, 95))
            self._set_status(f"Loaded: {name}")

    def _choose_output(self) -> None:
        if self.running:
            return
        selected = filedialog.askdirectory(title="Choose an output folder")
        if selected:
            self.output_path.set(selected)
            self.canvas.itemconfigure(self.text_items["output"], text=self._fit_text(selected, 95))

    def _choose_device(self) -> None:
        if self.running:
            return
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="CPU (most PCs)", command=lambda: self._set_device("CPU"))
        menu.add_command(
            label="CUDA (faster, NVIDIA GPU)",
            command=lambda: self._set_device("CUDA") if self.cuda_available else None,
            state="normal" if self.cuda_available else "disabled",
        )
        x = self.root.winfo_rootx() + round(415 * self.scale)
        y = self.root.winfo_rooty() + round(405 * self.scale)
        menu.tk_popup(x, y)

    def _set_device(self, device: str) -> None:
        self.device.set(device)
        self.canvas.itemconfigure(self.text_items["device"], text=device)

    def _choose_model(self) -> None:
        if self.running:
            return
        menu = tk.Menu(self.root, tearoff=0)

        model_descriptions = {
            "htdemucs": "htdemucs - Standard (recommended for most music)",
            "htdemucs_ft": "htdemucs_ft - Fine-tuned (more accurate, slower)",
            "htdemucs_6s": "htdemucs_6s - 6 stems (separates more instruments)",
            "hdemucs_mmi": "hdemucs_mmi - Aggressive (better for complex mixes)",
            "mdx": "mdx - Alternative model (may work better on certain genres)",
            "mdx_extra": "mdx_extra - Enhanced MDX (slower, more accurate)",
            "mdx_extra_q": "mdx_extra_q - Quantized (faster variant of extra)",
            "mdx_q": "mdx_q - Quantized MDX (fastest, lower quality)",
            "repro_mdx_a": "repro_mdx_a - Reproduction model A",
            "repro_mdx_a_hybrid_only": "repro_mdx_a_hybrid_only - Hybrid only variant",
            "repro_mdx_a_time_only": "repro_mdx_a_time_only - Time only variant",
        }

        for model in self.models:
            menu.add_command(
                label=model_descriptions.get(model, model),
                command=lambda value=model: self._set_model(value)
            )
        x = self.root.winfo_rootx() + round(769 * self.scale)
        y = self.root.winfo_rooty() + round(405 * self.scale)
        menu.tk_popup(x, y)

    def _set_model(self, model: str) -> None:
        self.model.set(model)
        self.canvas.itemconfigure(self.text_items["model"], text=model)

    def _fit_text(self, text: str, limit: int) -> str:
        return text if len(text) <= limit else "..." + text[-(limit - 3):]

    def _open_options(self) -> None:
        if self.running:
            return
        popup = tk.Toplevel(self.root)
        popup.title("Demucs Options")
        popup.transient(self.root)
        popup.resizable(False, False)

        ttk.Label(popup, text="Shifts", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="Number of predictions to average. Higher = more accurate but slower. (0 = fastest)", font=("Arial", 8), foreground="gray").grid(row=0, column=2, padx=6, sticky="w")
        shifts = tk.StringVar(value=str(self.options["shifts"]))
        ttk.Combobox(popup, textvariable=shifts, values=("0", "1", "2", "4", "10"), state="readonly", width=12).grid(row=0, column=1, padx=12, pady=6)

        ttk.Label(popup, text="Jobs", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="Parallel jobs (0 = auto-detect, higher uses more CPU). Faster but uses more RAM.", font=("Arial", 8), foreground="gray").grid(row=1, column=2, padx=6, sticky="w")
        jobs = tk.StringVar(value=str(self.options["jobs"]))
        ttk.Combobox(popup, textvariable=jobs, values=("0", "1", "2", "3", "4"), state="readonly", width=12).grid(row=1, column=1, padx=12, pady=6)

        ttk.Label(popup, text="Overlap", font=("Arial", 10, "bold")).grid(row=2, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="Window overlap (0.25 = fast, 0.75 = slow but more accurate).", font=("Arial", 8), foreground="gray").grid(row=2, column=2, padx=6, sticky="w")
        overlap = tk.StringVar(value=str(self.options["overlap"]))
        ttk.Combobox(popup, textvariable=overlap, values=("0.25", "0.5", "0.75"), state="readonly", width=12).grid(row=2, column=1, padx=12, pady=6)

        ttk.Label(popup, text="Segment Length", font=("Arial", 10, "bold")).grid(row=3, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="Process songs in chunks (empty = auto). Lower uses less RAM but slower. e.g., '30' for 30s chunks.", font=("Arial", 8), foreground="gray").grid(row=3, column=2, padx=6, sticky="w")
        segment = tk.StringVar(value=self.options["segment"])
        ttk.Entry(popup, textvariable=segment, width=15).grid(row=3, column=1, padx=12, pady=6)

        ttk.Label(popup, text="Stem Mode", font=("Arial", 10, "bold")).grid(row=4, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="All 4: vocals, drums, bass, other  |  Vocals+acc: just vocals and everything else combined.", font=("Arial", 8), foreground="gray").grid(row=4, column=2, padx=6, sticky="w")
        stem_mode = tk.StringVar(value=self.options["stem_mode"])
        ttk.Combobox(popup, textvariable=stem_mode, values=("All 4 stems", "Vocals + accompaniment"), state="readonly", width=22).grid(row=4, column=1, padx=12, pady=6)

        ttk.Label(popup, text="Output Format", font=("Arial", 10, "bold")).grid(row=5, column=0, padx=12, pady=6, sticky="w")
        ttk.Label(popup, text="WAV: highest quality, largest files  |  FLAC: lossless, compressed  |  MP3: smallest, requires ffmpeg.", font=("Arial", 8), foreground="gray").grid(row=5, column=2, padx=6, sticky="w")
        output_format = tk.StringVar(value=self.options["format"])
        ttk.Combobox(popup, textvariable=output_format, values=("wav", "flac", "mp3"), state="readonly", width=12).grid(row=5, column=1, padx=12, pady=6)

        def apply() -> None:
            self.options.update({
                "shifts": int(shifts.get()),
                "jobs": int(jobs.get()),
                "overlap": float(overlap.get()),
                "segment": segment.get().strip(),
                "stem_mode": stem_mode.get(),
                "format": output_format.get(),
            })
            popup.destroy()

        ttk.Button(popup, text="Apply", command=apply).grid(row=6, column=0, columnspan=3, pady=12)

    def _set_status(self, text: str) -> None:
        self.status_text.set(text)
        self.canvas.itemconfigure(self.text_items["status"], text=self._fit_text(text, 105))

    def _set_progress(self, percent: int | None) -> None:
        if percent is None:
            self.canvas.itemconfigure(self.text_items["percent"], text="Working...")
            self.canvas.coords(
                self.progress_item,
                round(205 * self.scale), round(430 * self.scale),
                round(205 * self.scale), round(464 * self.scale),
            )
            return
        percent = max(0, min(100, percent))
        self.canvas.itemconfigure(self.text_items["percent"], text=f"{percent}%")
        width = round((1242 - 205) * self.scale * percent / 100)
        self.canvas.coords(
            self.progress_item,
            round(205 * self.scale), round(430 * self.scale),
            round(205 * self.scale) + width, round(464 * self.scale),
        )

    def _start(self) -> None:
        if self.running:
            return
        audio = Path(self.input_path.get())
        output = Path(self.output_path.get())
        if not audio.is_file():
            self._set_status("Error: choose a song file")
            return
        if not self.output_path.get().strip():
            self._set_status("Error: choose an output folder")
            return
        try:
            output.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self._set_status(f"Error: {exc}")
            return

        command = [sys.executable, "-m", "demucs", "-n", self.model.get(),
                   "-o", str(output), "--overlap", str(self.options["overlap"]),
                   "--shifts", str(self.options["shifts"]), "-j", str(self.options["jobs"])]
        if self.options["segment"]:
            command.extend(("--segment", self.options["segment"]))
        if self.device.get() == "CUDA":
            if not self.cuda_available:
                self._set_status("Error: CUDA is unavailable")
                return
            command.extend(("--device", "cuda"))
        else:
            command.extend(("--device", "cpu"))
        if self.options["stem_mode"] == "Vocals + accompaniment":
            command.extend(("--two-stems", "vocals"))
        if self.options["format"] == "flac":
            command.append("--flac")
        elif self.options["format"] == "mp3":
            command.append("--mp3")
        command.append(str(audio))

        self.stem_paths.clear()
        self.cancel_requested.clear()
        self._set_progress(0)
        self._set_status("Separating")
        self._set_running(True)
        self.worker = threading.Thread(target=self._run_demucs, args=(command,), daemon=True)
        self.worker.start()

    def _run_demucs(self, command: list[str]) -> None:
        try:
            process = subprocess.Popen(
                command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", bufsize=1,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self.process = process
            if self.cancel_requested.is_set():
                process.terminate()
            if process.stdout is not None:
                for line in process.stdout:
                    self.messages.put(("output", line.rstrip()))
            return_code = process.wait()
            self.messages.put(("done", return_code))
        except OSError as exc:
            self.messages.put(("error", str(exc)))

    def _stop(self) -> None:
        if not self.running:
            return
        self.cancel_requested.set()
        process = self.process
        if process is not None and process.poll() is None:
            self._set_status("Stopping")
            try:
                process.terminate()
            except OSError as exc:
                self._set_status(f"Error: could not stop - {exc}")

    def _drain_messages(self) -> None:
        try:
            while True:
                kind, payload = self.messages.get_nowait()
                if kind == "output":
                    line = str(payload)
                    if line:
                        match = re.search(r"(?:^|[^0-9])(100|[0-9]{1,2})%", line)
                        if match:
                            self._set_progress(int(match.group(1)))
                        elif "Separating track" in line or "Separated" in line:
                            self._set_progress(None)
                        if "error" in line.lower():
                            self._set_status("Error: Demucs reported a problem")
                elif kind == "done":
                    code = int(payload)
                    self._set_running(False)
                    self.process = None
                    if code == 0:
                        self._set_progress(100)
                        self._set_status("Done")
                        self._find_stem_outputs()
                    elif self.cancel_requested.is_set():
                        self._set_progress(0)
                        self._set_status("Stopped")
                    else:
                        self._set_progress(0)
                        self._set_status("Error: separation failed")
                elif kind == "error":
                    self._set_running(False)
                    self._set_progress(0)
                    self._set_status(f"Error: {payload}")
        except queue.Empty:
            pass
        self.root.after(100, self._drain_messages)

    def _set_running(self, running: bool) -> None:
        self.running = running

    def _find_stem_outputs(self) -> None:
        output = Path(self.output_path.get())
        stem_names = ("vocals", "drums", "bass", "other")
        for stem in stem_names:
            matches: list[Path] = []
            if output.is_dir():
                matches = sorted(
                    (path for path in output.rglob("*")
                     if path.is_file() and path.stem.lower() in (stem, f"{stem}_vocals")
                     and path.suffix.lower() in (".wav", ".flac", ".mp3")),
                    key=lambda path: path.stat().st_mtime,
                    reverse=True,
                )
            if matches:
                self.stem_paths[stem] = matches[0]

    def _open_stem(self, stem: str) -> None:
        path = self.stem_paths.get(stem)
        if path is not None and path.is_file():
            os.startfile(str(path))


def main() -> None:
    root = tk.Tk()
    DemucsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
