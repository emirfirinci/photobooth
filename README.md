# Digital Photobooth (Analog & Silent Hill Edition)

A desktop digital photobooth built with Python, OpenCV, Pillow, and Tkinter. It brings analog camera aesthetics, 35mm film strips, Polaroid developing effects, and an iconic *Silent Hill 2*-inspired red monochrome save-screen filter together in a single interface.

![Screenshot](screenshots/silent_hill_demo.jpg)

## Features

* **Capture Modes:** Single Photo, 4-Photo Vertical Strip, 2×2 Grid, and Double Exposure.
* **Framing & Camera Controls:** 4:3, 1:1 (Square/Polaroid), and 16:9 aspect ratios, digital zoom, mirror mode, and a rule-of-thirds alignment grid.
* **Filters:** Normal, Black & White, Noir, Sepia, Cool, High Contrast, Kodak Gold, Fuji Green, Faded, and **Silent Hill** (a dark red monochrome portrait filter that responds directly to brightness and contrast sliders).
* **Vintage & Analog Effects:**
  * Halation (red film glow around highlights)
  * Chromatic Aberration (retro lens color fringing)
  * Random Light Leaks
  * Film Grain & Soft Vignette
  * Time Machine (custom orange analog date stamp)
  * Soft portrait smoothing
* **Frames & Export:** Classic White, Polaroid, Minimal Black, Film Strip, 35mm Negative, Custom Color, or Frameless options; automatic camera/filter settings stamp; export directly to **PNG** or **PDF**.
* **Extras:** "Surprise Me" randomizer (`Şansımı Dene`), session gallery, individual photo retake, light/dark theme toggle, and keyboard shortcuts (`Space`, `R`, `Ctrl+S`).

## Installation & Usage

1. Clone the repository:
   ```bash
   git clone [https://github.com/emirfirinci/photobooth-pro.git](https://github.com/emirfirinci/photobooth-pro.git)
   cd photobooth-pro
