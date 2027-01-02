# Beard Organ demo

Open **Play** and drag the bowler hat. Move sideways to choose a note and vertically to change octave. The arrow keys move the bowler, Space holds a note and Enter plays a short note.

Choose Organ, Piano, Lead or Pad. The display shows a sample waveform at rest and the browser's audio signal during playback. The volume slider affects the browser synth only.

- **Connect device** opens USB receiver and MIDI output options.
- **MIDI monitor** shows the simulated boards, tilt angles, chin pressure and MIDI messages.
- **Build** includes wiring diagrams and a parts calculator.
- **Guides** links to playing instructions, the stage card, MIDI and classroom resources.
- **Downloads** includes firmware, custom settings and manufacturing files.

## Local preview

From the repository root, run

```bash
python tools/build_artifacts.py
python -m http.server 8000 --directory _site
```

Open [localhost:8000](http://localhost:8000/). The [Pages workflow](../.github/workflows/pages.yml) builds the firmware and publishes the site on pushes to master or main.

## Artwork

The nav, favicon and playing pad use [hat.svg](hat.svg). The [Awesomething logo](awesomething-logo.svg) links to [Awesomething](https://awesomething.co.uk/) alongside [designerzen.com](https://designerzen.com/). Run `python tools/brand_diagrams.py` from the repository root after changing either mark or the dusk landscape.
