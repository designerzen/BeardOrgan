# Automated Test Suite (`tests/`)

End-to-end desktop test suite ([`test_beard_organ.py`](test_beard_organ.py)) using a faithful BBC micro:bit MicroPython runtime mock (including hardware pin-mode rules such as `read_digital()` before `set_pull()`).

## What Is Verified
- Binary radio packet framing, XOR checksum corruption rejection, MIDI byte clamping & validation, scales & diatonic chords.
- All **8 control modes** (`GAT`, `LEG`, `NOD`, `CHD`, `ARP`, `DRM`, `CC`, `DRN`) and all **6 trigger mechanisms** (`SW`, `FSR`, `INR`, `AUT`, `MIC`, `OPT`).
- Receiver 2× Note Off deduplication, 2.5s Watchdog stuck-note protection, Panic footswitch, `HAT_CHANNEL_MAP`, and `usb` / `usb_raw` framing.
- Standalone, preset, and `< 26 KB` compact flash bundles.
- Manufacturing Gerber RS-274X, Excellon `4.000 mm` drill holes, JLCPCB BOM↔CPL parity, KiCad S-expression balance, binary STL integrity, and QC fixture self-test.
- Repository hygiene (zero stray files in root; every directory contains a non-empty `README.md`).

```bash
python -m unittest discover -s tests -v
```
