# Interactive Web App & Hat Simulator (`web/`)

Zero-build static HTML5/CSS3/ES-module web application deployed automatically to **GitHub Pages** by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml).

## Features
- **Live Browser Hat Simulator:** Drag tilt pad, Arrow keys, or smartphone gyroscope (`DeviceOrientationEvent`) with built-in polyphonic **WebAudio** synth + Ch 10 drumkit + real **WebMIDI** output.
- **Zero-Install USB micro:bit (WebSerial):** Connect a real Receiver micro:bit over USB in Chrome/Edge/Chromebook to play live Hat radio notes right in the browser!
- **Schematics Explorer:** Interactive tabbed viewer for all 9 SVG schematics, posters, and factory harness drawings.
- **Browser Firmware Configurator & Artifact Hub:** Loads CI-built Universal `.hex` & `.py` manifests and generates custom `.py` downloads on the fly.
- **Interactive 4-Tier BOM Calculator & Printable Stage Pocket Cheat-Sheet.**

## Local Preview
```bash
python tools/build_artifacts.py
python -m http.server 8000 --directory _site
```
