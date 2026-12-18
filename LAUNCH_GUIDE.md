# How to Run the App Without Console Window

## Option 1: Double-click `launch_app.bat` (Easiest)
- Double-click `launch_app.bat` in the folder
- App launches with no console window
- **This is the recommended way for end users**

## Option 2: Double-click `main.pyw` directly
- In Windows File Explorer, double-click `main.pyw`
- App launches with no console window
- This is the standard Windows way to run GUI apps in Python

## Option 3: Command line with pythonw.exe
```
pythonw.exe main.pyw
```
- Uses pythonw instead of python to suppress console
- Good for scripts/automation

## Option 4: Traditional python (shows console)
```
python main.pyw
```
or
```
python main.py
```
- Shows a console window (useful for debugging)
- Keep these for troubleshooting

---

## For Nuitka Compilation

When compiling with Nuitka, the executable will automatically run without a console window. Use:

```
python -m nuitka --mode=standalone --include-data-files="Demucs\demucs.png=Demucs" --include-package-data=demucs --include-package-data=torch --include-module=tkinter main.pyw
```

The resulting `main.exe` will launch cleanly without any console window.

---

## Summary

- **Users:** Double-click `launch_app.bat` → clean GUI app launch
- **Developers:** Use `python main.py` → shows console for debugging
- **Compiled version:** `main.exe` → no console, professional appearance
