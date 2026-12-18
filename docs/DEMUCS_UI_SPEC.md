# DEMUCS – Native Vector Interface Implementation

I have a generated faceplate design reference for this application. Use it as the visual design reference for rebuilding the interface.

The objective is to recreate the design as a detailed, native vector-based desktop application.

Do NOT simply use the generated image as a background and place arbitrary buttons over it.

## 1. First inspect the existing project

Before making changes:

- Identify the GUI framework currently in use.
- Inspect the existing application structure.
- Identify how Demucs is called.
- Identify existing file import, processing and export functionality.
- Preserve all working functionality.

Do not rewrite the audio-processing implementation unnecessarily.

## 2. Use the faceplate image with invisible hotspots

Use `demucs.png` as the complete interface artwork. Do not redraw it as vectors and do not place visible boxes, buttons, frames, sliders, dropdowns or strips over it.

Use one Tkinter Canvas with the image as its background. Put invisible clickable hotspot rectangles over the pictured controls. Keep the hotspot coordinates in one table in the original image's pixel coordinates, and use that same image scale for both the artwork and hotspot positions.

Bind mouse clicks and movement to the Canvas and use the hotspot table for hit testing; do not use invisible Canvas rectangle items as the actual click targets. Show a hand cursor over hotspots. F2 toggles a debug overlay that outlines and names every hotspot. Outside debug mode, show only the image, plain text, and the specified progress fill.

## 3. Image dimensions and scaling

Read the image's actual dimensions. Fit the image inside the available screen area using one uniform scale factor, and apply that same factor to every hotspot coordinate. Keep the window fixed at the resulting image size so the artwork and hotspots cannot drift apart.

## 4. Central display functionality

The main display must contain actual interactive application controls.

Provide the following:

SOURCE AUDIO:
- Display the selected filename.
- Include a LOAD/BROWSE button.
- Display audio duration where available.
- Support appropriate audio file formats.

OUTPUT DIRECTORY:
- Display the selected output path.
- Include a BROWSE button.
- Allow the user to change the destination.

MODEL:
- Provide a model selector.
- Include available Demucs models.
- Clearly indicate the selected model.

PROCESSING DEVICE:
- Provide CPU and CUDA selection.
- Detect whether CUDA is actually available.
- Do not allow unavailable hardware to be selected.
- Clearly display the active processing device.

PROCESSING:
- Provide a prominent SEPARATE button.
- Display processing status.
- Show progress where reliable progress information is available.
- Provide a STOP/CANCEL control.

## 5. Physical controls

Map actual functionality to the physical controls in the design.

Suggested assignments:

- Main rotary encoder: master playback volume.
- SRC: input source selection.
- MODE: CPU/CUDA selection.
- MODEL: Demucs model selection.
- LOAD: source audio selection.
- OUTPUT: destination directory selection.
- SEPARATE: begin separation.
- STOP: cancel processing.
- EQ: audio playback settings.
- DISP: display information.
- Four stem buttons: select Vocals, Drums, Bass and Other.

If a control does not yet have working functionality, leave it disabled or clearly mark it as unimplemented. Do not create fake functionality.

## 6. Stem output functionality

After successful separation, display four independent outputs:

- Vocals
- Drums
- Bass
- Other

Each should have:
- A selectable channel.
- Playback controls.
- A volume control.
- A mute control.
- An export/open-file option.

Only enable these controls when their respective audio files are available.

## 7. Visual behaviour

Implement:
- Blue illumination for active controls.
- Subtle button-press animations.
- Processing indicators.
- A spectrum analyser where technically practical.
- A clear idle state.
- A completed state.
- An error state.

Keep animations lightweight.

## 8. Code quality and implementation

- Separate visual components from audio-processing logic.
- Keep file paths and settings out of the graphical artwork.
- Use reusable components for physical buttons and rotary controls.
- Maintain consistent spacing and positioning.
- Ensure all interactive controls are keyboard accessible where practical.
- Avoid unnecessary dependencies.

## 9. Testing

Implement incrementally.

First complete the static vector faceplate.

Then implement file selection and output selection.

Then connect the processing device and model selectors.

Then connect the SEPARATE button to the existing Demucs implementation.

Finally implement stem playback and export.

Test the application after each major stage.

Do not report a feature as functional until it has actually been tested.

The final objective is a genuinely usable Demucs audio-processing application that feels like operating a premium piece of early-2000s Japanese audio hardware.
