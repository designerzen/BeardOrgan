"""Embed local artwork so that diagrams also work in GitHub, PNGs and offline ZIPs."""

import argparse
from pathlib import Path
import re
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DIAGRAMS = ROOT / "docs" / "diagrams"

# Keep the original dimensions and all drawing coordinates below the title block.
SHEETS = {
    "system-architecture": ("How the bowler works", "The bowler sends head movements by radio. The receiver passes MIDI to a computer or synth."),
    "hat-ergonomics-axes": ("Fitting and playing the bowler", "Tilt sideways to choose a note. Look up or down to change octave. Nod to strike a note."),
    "hat-schematic": ("Bowler wiring", "micro:bit 1   /   Battery, optional trigger on P0 and optional brim light on P1"),
    "receiver-schematic": ("Receiver wiring", "micro:bit 2   /   MIDI output, activity light and stop switch"),
    "chin-mechanisms": ("Choosing a trigger", "Use a chin switch, pressure pad, magnet, piezo sensor, microphone or the bowler’s motion and light sensors."),
    "enclosure-and-wiring-harness": ("Case and cable routing", "Receiver panel, inside the bowler and optional MIDI input"),
    "midi-explained": ("How MIDI works", "A MIDI message tells a synth which note to play and how hard to play it."),
    "integrations-and-harmoneasy": ("Connecting the receiver", "Play through HarmonEasy, the browser, music software or a hardware synth."),
    "harness-drawing": ("Cable and chin sensor harnesses   /   BO-HAR-001, 002, 004", "Dimensions in mm   •   Length ±10 mm   •   Pad ±1.0 mm   •   RoHS / REACH / latex-free"),
}


def artwork(filename, size, x, y):
    """Scale an SVG into the page without a file or network dependency."""
    source = (WEB / filename).read_text(encoding="utf-8")
    svg = ElementTree.fromstring(source)
    width = float(svg.get("viewBox").split()[2])
    body = source.split(">", 1)[1].split("</svg>")[0].strip()
    return f'<g transform="translate({x} {y}) scale({size / width:.9f})" fill-rule="evenodd" stroke-linejoin="round">{body}</g>'


def header(name, width):
    title, hint = map(escape, SHEETS[name])
    return f"""<!-- Brand header -->
  <title>Beard Organ · {title}</title>
  <desc>{hint}</desc>
  <path fill="#252337" d="M0 60V12Q0 0 12 0H{width-12}Q{width} 0 {width} 12V60Z"/>
  <circle cx="36" cy="30" r="22" fill="#ffcf84"/>
  <g fill="#16151e">{artwork("hat.svg", 44, 14, 8)}</g>
  <text x="70" y="26" font-size="19" font-weight="700" fill="#fff9eb">Beard Organ  <tspan fill="#ff986c">/</tspan>  {title}</text>
  <text x="70" y="46" font-size="12.5" fill="#e0dced">{hint}</text>
  <a href="https://designerzen.com/">
    <text x="{width-68}" y="35" text-anchor="end" fill="#fff9eb" font-size="14" font-weight="600">designerzen.com</text>
  </a>
  <a href="https://awesomething.co.uk/" fill="#ffcf84" aria-label="Awesomething">
    <title>Awesomething</title>
    {artwork("awesomething-logo.svg", 32, width-50, 14)}
  </a>
  <!-- End brand header -->"""


def banner():
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="230" viewBox="0 0 1100 230">
  <title>Beard Organ · A musical bowler hat</title>
  <defs>
    <linearGradient id="fade"><stop stop-color="#252143" offset=".48"/><stop stop-color="#252143" stop-opacity="0" offset=".71"/></linearGradient>
    <linearGradient id="sun" x2="0" y2="1"><stop stop-color="#ffeb9e"/><stop stop-color="#ff9961" offset="1"/></linearGradient>
  </defs>
  {artwork("dusk.svg", 590, 510, -24)}
  <rect width="1100" height="230" fill="url(#fade)"/>
  <circle cx="805" cy="108" r="81" fill="url(#sun)"/>
  {artwork("hat.svg", 152, 729, 32)}
  <g font-family="Segoe UI, Arial, sans-serif" fill="#fff9eb">
    <text x="54" y="115" font-size="80" font-weight="700" letter-spacing="-4">Beard Organ<tspan fill="#ff895c">.</tspan></text>
    <text x="58" y="165" font-size="28">A wireless MIDI bowler hat</text>
  </g>
</svg>
"""


def generate():
    yield WEB / "beard-organ.svg", banner()
    for name in SHEETS:
        folder = ROOT / "manufacturing" / "harness" if name == "harness-drawing" else DIAGRAMS
        path = folder / (name + ".svg")
        source = path.read_text(encoding="utf-8")
        width = int(ElementTree.fromstring(source).get("width"))
        result, count = re.subn(r"<!-- Brand header -->.*?<!-- End brand header -->",
                                header(name, width), source, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one brand header in {path}")
        yield path, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale artwork without changing it")
    args = parser.parse_args()
    for file, content in generate():
        ElementTree.fromstring(content)
        if file.exists() and file.read_text(encoding="utf-8") == content:
            continue
        if args.check:
            raise SystemExit(f"Run python tools/brand_diagrams.py to refresh {file.name}")
        file.write_text(content, encoding="utf-8", newline="\n")
        print(file.relative_to(ROOT))
