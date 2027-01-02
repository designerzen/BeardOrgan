// Beard Organ Interactive Web Simulator, WebMIDI Bridge & Firmware Configurator

const SCALES = [
  { name: "MAJ", steps: [0, 2, 4, 5, 7, 9, 11, 12] },
  { name: "MIN", steps: [0, 2, 3, 5, 7, 8, 10, 12] },
  { name: "PMA", steps: [0, 2, 4, 7, 9, 12, 14, 16] },
  { name: "PMI", steps: [0, 3, 5, 7, 10, 12, 15, 17] },
  { name: "BLU", steps: [0, 3, 5, 6, 7, 10, 12, 15] },
  { name: "DOR", steps: [0, 2, 3, 5, 7, 9, 10, 12] },
  { name: "CHR", steps: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] },
];

const NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const midiToFreq = (n) => 440 * Math.pow(2, (n - 69) / 12);
const noteName = (n) => `${NOTE_NAMES[n % 12]}${Math.floor(n / 12) - 1}`;

class HysteresisQuantizer {
  constructor(lo, hi, count, hystRatio = 0.22) {
    this.lo = lo;
    this.hi = hi;
    this.count = count;
    this.hystRatio = hystRatio;
    this.current = Math.floor(count / 2);
  }
  configure(count) {
    if (count !== this.count) {
      this.count = count;
      this.current = clamp(this.current, 0, count - 1);
    }
  }
  update(val) {
    const span = this.hi - this.lo;
    const stepW = span / this.count;
    const hyst = stepW * this.hystRatio;
    const idx = clamp(Math.floor((val - this.lo) / stepW), 0, this.count - 1);
    if (idx > this.current && val >= this.lo + (this.current + 1) * stepW + hyst) {
      this.current = idx;
    } else if (idx < this.current && val <= this.lo + this.current * stepW - hyst) {
      this.current = idx;
    }
    return this.current;
  }
}

// --- WebAudio Synth + Synthesized Drumkit ---
class BeardSynth {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.filter = null;
    this.voices = new Map();
    this.patch = "organ";
    this.midiOut = null;
  }

  enable() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AC();
      this.filter = this.ctx.createBiquadFilter();
      this.filter.type = "lowpass";
      this.filter.frequency.value = 3800;
      this.filter.Q.value = 2.2;
      this.master = this.ctx.createGain();
      this.master.gain.value = 0.28;
      this.filter.connect(this.master);
      this.output = this.ctx.createGain();
      this.master.connect(this.output);
      this.output.gain.value = Number(volume.value) / 100;
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 1024;
      this.output.connect(this.analyser);
      this.analyser.connect(this.ctx.destination);
    }
    if (this.ctx.state === "suspended") this.ctx.resume();
  }

  setCutoffCC(val) {
    if (!this.filter || !this.ctx) return;
    const hz = 180 * Math.pow(36, val / 127);
    this.filter.frequency.setTargetAtTime(hz, this.ctx.currentTime, 0.03);
  }

  setExpressionCC(val) {
    if (!this.master || !this.ctx) return;
    const g = 0.08 + (val / 127) * 0.28;
    this.master.gain.setTargetAtTime(g, this.ctx.currentTime, 0.03);
  }

  noteOn(chan, note, vel) {
    if (this.voices.has(`${chan}:${note}`)) this.noteOff(chan, note);
    if (this.midiOut) this.midiOut.send([0x90 | (chan & 0xf), note, vel]);
    if (!this.ctx) return;
    if (chan === 9) {
      this.playDrum(note, vel);
      return;
    }

    const now = this.ctx.currentTime;
    const freq = midiToFreq(note);
    const gain = this.ctx.createGain();
    const peak = (vel / 127) * 0.35;

    const oscs = [];
    if (this.patch === "organ") {
      // Hammond-like drawbar harmonics: 1x, 2x, 3x
      [
        [1, 0.55],
        [2, 0.3],
        [3, 0.15],
      ].forEach(([mult, amp]) => {
        const o = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        o.type = "sine";
        o.frequency.value = freq * mult;
        g.gain.value = amp;
        o.connect(g);
        g.connect(gain);
        o.start(now);
        oscs.push(o);
      });
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(peak, now + 0.015);
    } else {
      const o = this.ctx.createOscillator();
      o.type = this.patch === "saw" ? "sawtooth" : this.patch === "epiano" ? "triangle" : "sine";
      o.frequency.value = freq;
      o.connect(gain);
      o.start(now);
      oscs.push(o);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(peak, now + (this.patch === "pad" ? 0.18 : 0.012));
      if (this.patch === "epiano") {
        gain.gain.exponentialRampToValueAtTime(peak * 0.35, now + 0.45);
      }
    }

    gain.connect(this.filter);
    this.voices.set(`${chan}:${note}`, { oscs, gain });
  }

  noteOff(chan, note) {
    if (this.midiOut) this.midiOut.send([0x80 | (chan & 0xf), note, 0]);
    const key = `${chan}:${note}`;
    const v = this.voices.get(key);
    if (!v || !this.ctx) return;
    const now = this.ctx.currentTime;
    v.gain.gain.cancelScheduledValues(now);
    v.gain.gain.setTargetAtTime(0.0001, now, 0.035);
    v.oscs.forEach((o) => {
      try {
        o.stop(now + 0.16);
      } catch (_) {}
    });
    this.voices.delete(key);
  }

  playDrum(note, vel) {
    const now = this.ctx.currentTime;
    const amp = (vel / 127) * 0.65;
    if (note === 36 || note === 45 || note === 47) {
      // Kick or Toms
      const o = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      const startF = note === 36 ? 150 : note === 45 ? 190 : 250;
      const endF = note === 36 ? 42 : 85;
      o.frequency.setValueAtTime(startF, now);
      o.frequency.exponentialRampToValueAtTime(endF, now + 0.14);
      g.gain.setValueAtTime(amp, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
      o.connect(g);
      g.connect(this.master);
      o.start(now);
      o.stop(now + 0.24);
    } else {
      // Noise burst for Snare / Hi-Hat / Crash
      const dur = note === 49 ? 0.45 : note === 46 ? 0.25 : note === 38 ? 0.16 : 0.07;
      const buf = this.ctx.createBuffer(1, Math.floor(this.ctx.sampleRate * dur), this.ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      const src = this.ctx.createBufferSource();
      src.buffer = buf;
      const flt = this.ctx.createBiquadFilter();
      flt.type = note === 38 ? "bandpass" : "highpass";
      flt.frequency.value = note === 38 ? 1600 : 6200;
      const g = this.ctx.createGain();
      g.gain.setValueAtTime(amp * 0.6, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + dur);
      src.connect(flt);
      flt.connect(g);
      g.connect(this.master);
      src.start(now);
    }
  }

  panic() {
    for (const key of Array.from(this.voices.keys())) {
      const [ch, n] = key.split(":").map(Number);
      this.noteOff(ch, n);
    }
    if (this.midiOut) {
      for (let ch = 0; ch < 16; ch++) this.midiOut.send([0xb0 | ch, 123, 0]);
    }
  }
}

// --- Simulator Controller ---
const synth = new BeardSynth();
const octQ = new HysteresisQuantizer(-32, 32, 5, 0.25);
const noteQ = new HysteresisQuantizer(-40, 40, 8, 0.22);

const state = {
  roll: 0,
  pitch: 0,
  mode: 0,
  scaleIdx: 0,
  chinDown: false,
  fsr: 0,
  activeNotes: new Set(),
  lastNote: -1,
  droneLatched: false,
  droneNote: -1,
  droneMelody: -1,
  arpStep: 0,
  arpTimer: null,
  lastRxDot: { x: -1, y: -1 },
};

const elPad = document.getElementById("tilt-pad");
const elCursor = document.getElementById("hat-cursor");
const elAngle = document.getElementById("angle-readout");
const elNote = document.getElementById("note-readout");
const elLog = document.getElementById("midi-log");
const elRadio = document.getElementById("radio-pulse");
const elBtnChin = document.getElementById("btn-chin");
const elFsr = document.getElementById("fsr-slider");
const elFsrVal = document.getElementById("fsr-val");

function buildMatrix(containerId) {
  const el = document.getElementById(containerId);
  const cells = [];
  for (let y = 0; y < 5; y++) {
    for (let x = 0; x < 5; x++) {
      const d = document.createElement("div");
      d.className = "led";
      el.appendChild(d);
      cells.push(d);
    }
  }
  return cells;
}

const hatLeds = buildMatrix("hat-matrix");
const rxLeds = buildMatrix("rx-matrix");

function logMidi(bytes, label) {
  const hex = bytes.map((b) => b.toString(16).toUpperCase().padStart(2, "0")).join(" ");
  const line = `[${hex}]  ${label}`;
  const lines = elLog.textContent.split("\n").filter(Boolean);
  lines.push(line);
  if (lines.length > 30) lines.shift();
  elLog.textContent = lines.join("\n");
  elLog.scrollTop = elLog.scrollHeight;

  elRadio.classList.add("tx");
  clearTimeout(elRadio._t);
  elRadio._t = setTimeout(() => elRadio.classList.remove("tx"), 90);
}

function sendNoteOn(ch, note, vel) {
  synth.noteOn(ch, note, vel);
  state.activeNotes.add(`${ch}:${note}`);
  if (!scopeFrame) drawScope();
  state.lastRxDot = {
    x: Math.floor(((note % 12) * 5) / 12),
    y: clamp(4 - (Math.floor(note / 12) - 2), 0, 3),
  };
  logMidi([0x90 | ch, note, vel], `Note On  Ch${ch + 1} ${noteName(note)} (${note}) vel=${vel}`);
}

function sendNoteOff(ch, note) {
  if (!state.activeNotes.has(`${ch}:${note}`)) return;
  synth.noteOff(ch, note);
  state.activeNotes.delete(`${ch}:${note}`);
  logMidi([0x80 | ch, note, 0], `Note Off Ch${ch + 1} ${noteName(note)} (${note})`);
}

function releaseAll() {
  clearTimeout(strikeTimer);
  for (const key of Array.from(state.activeNotes)) {
    const [ch, n] = key.split(":").map(Number);
    sendNoteOff(ch, n);
  }
  state.lastNote = -1;
  state.droneLatched = false;
  state.droneNote = -1;
  state.droneMelody = -1;
}

function getCurrentAim() {
  const scale = SCALES[state.scaleIdx];
  noteQ.configure(scale.steps.length);
  const octIdx = octQ.update(state.pitch);
  const stepIdx = noteQ.update(state.roll);
  const octave = 2 + octIdx;
  const note = clamp((octave + 1) * 12 + scale.steps[stepIdx], 0, 127);
  return { octIdx, stepIdx, octave, note, scale };
}

function diatonicChord(scaleIdx, degree, octave, add7 = false) {
  const steps = SCALES[scaleIdx].steps;
  const baseLen = steps.length > 1 && steps[steps.length - 1] === 12 ? steps.length - 1 : steps.length;
  const ivs = add7 ? [0, 2, 4, 6] : [0, 2, 4];
  return ivs.map((iv) => {
    const raw = degree + iv;
    const octShift = Math.floor(raw / baseLen);
    return clamp((octave + 1 + octShift) * 12 + steps[raw % baseLen], 0, 127);
  });
}

function renderMatrices(stepIdx, octIdx) {
  hatLeds.forEach((d) => (d.className = "led"));
  const nSteps = Math.max(1, SCALES[state.scaleIdx].steps.length - 1);
  const hx = clamp(Math.floor((stepIdx * 4) / nSteps), 0, 4);
  const hy = clamp(4 - octIdx, 0, 4);
  const playing = state.activeNotes.size > 0;
  elPad.classList.toggle("playing", playing);
  hatLeds[hy * 5 + hx].className = playing ? "led bright" : "led dim";
  if (playing) hatLeds[0].className = "led med";

  rxLeds.forEach((d) => (d.className = "led"));
  // Bottom row: RSSI signal strength (4 bars)
  for (let x = 0; x < 4; x++) rxLeds[20 + x].className = "led rssi";
  if (playing && state.lastRxDot.x >= 0) {
    rxLeds[state.lastRxDot.y * 5 + state.lastRxDot.x].className = "led bright";
  }
}

function updateEngine(justTriggered = false) {
  const { octIdx, stepIdx, octave, note } = getCurrentAim();
  const active = dragging || state.chinDown || state.fsr >= 24;
  const vel = state.fsr >= 24 ? clamp(42 + Math.floor((state.fsr * 85) / 127), 42, 127) : 104;
  const outside = Math.abs(state.roll) >= 10 || Math.abs(state.pitch) >= 10;

  elAngle.textContent = `Roll: ${Math.round(state.roll)}° | Pitch: ${Math.round(state.pitch)}°`;
  elNote.textContent = state.mode === 5 ? drumName() : noteName(note);
  elPad.style.setProperty("--col", (100 * stepIdx) / SCALES[state.scaleIdx].steps.length + "%");
  elPad.style.setProperty("--row", 20 * (4 - octIdx) + "%");
  const labels = document.getElementById("notes");
  const scale = SCALES[state.scaleIdx];
  if (labels.dataset.scale !== scale.name) {
    labels.dataset.scale = scale.name;
    elPad.style.setProperty("--step", 100 / scale.steps.length + "%");
    labels.replaceChildren(
      ...scale.steps.map((step) => {
        const span = document.createElement("span");
        span.textContent = NOTE_NAMES[step % 12];
        return span;
      }),
    );
  }
  for (const [row, index] of [
    [labels, stepIdx],
    [document.getElementById("octaves"), 4 - octIdx],
  ]) {
    Array.from(row.children).forEach((span, i) => span.classList.toggle("current", i === index));
  }

  if (state.mode === 0) {
    // GATE
    if (active) {
      if (state.activeNotes.size === 0) {
        sendNoteOn(0, note, vel);
        state.lastNote = note;
      } else if (note !== state.lastNote) {
        const prev = state.lastNote;
        sendNoteOn(0, note, vel);
        if (prev >= 0) sendNoteOff(0, prev);
        state.lastNote = note;
      }
      if (state.fsr >= 24) synth.setExpressionCC(state.fsr);
    } else {
      releaseAll();
    }
  } else if (state.mode === 1) {
    // LEGATO
    if (outside || state.chinDown) {
      if (state.activeNotes.size === 0 || note !== state.lastNote) {
        const prev = state.lastNote;
        sendNoteOn(0, note, 98);
        if (prev >= 0 && prev !== note) sendNoteOff(0, prev);
        state.lastNote = note;
      }
    } else if (!state.chinDown) {
      releaseAll();
    }
  } else if (state.mode === 3) {
    // CHORD
    if (active) {
      const chord = diatonicChord(state.scaleIdx, stepIdx, octave, state.fsr >= 96);
      const want = chord.map((n) => `0:${n}`).join(",");
      const cur = Array.from(state.activeNotes).join(",");
      if (want !== cur) {
        releaseAll();
        chord.forEach((n) => sendNoteOn(0, n, vel));
      }
    } else {
      releaseAll();
    }
  } else if (state.mode === 6) {
    // CC 3D Controller
    const cutoff = clamp(Math.round(((state.roll + 40) * 127) / 80), 0, 127);
    const mod = clamp(Math.round(((state.pitch + 32) * 127) / 64), 0, 127);
    synth.setCutoffCC(cutoff);
    if (justTriggered || Math.random() < 0.15) {
      logMidi([0xb0, 74, cutoff], `CC#74 Filter Cutoff = ${cutoff} | CC#1 Mod = ${mod}`);
    }
  } else if (state.mode === 7) {
    // DRONE
    if (justTriggered) {
      if (state.droneLatched) {
        if (state.droneNote >= 0) sendNoteOff(0, state.droneNote);
        state.droneLatched = false;
        state.droneNote = -1;
      } else {
        const bass = clamp(octave * 12, 24, 96);
        state.droneNote = bass;
        state.droneLatched = true;
        sendNoteOn(0, bass, 84);
      }
    }
    if (state.droneLatched && outside) {
      if (note !== state.droneMelody) {
        const prev = state.droneMelody;
        sendNoteOn(0, note, vel);
        if (prev >= 0 && prev !== state.droneNote) sendNoteOff(0, prev);
        state.droneMelody = note;
      }
    } else if (state.droneMelody >= 0) {
      if (state.droneMelody !== state.droneNote) sendNoteOff(0, state.droneMelody);
      state.droneMelody = -1;
    }
  }

  if (justTriggered && [2, 5, 6].includes(state.mode)) triggerNodStrike();

  // ARP timer management
  if (state.mode === 4 && active) {
    if (!state.arpTimer) startArp();
  } else if (state.arpTimer) {
    clearTimeout(state.arpTimer);
    state.arpTimer = null;
    if (state.mode === 4) releaseAll();
  }

  renderMatrices(stepIdx, octIdx);
}

function startArp() {
  const tick = () => {
    const active = dragging || state.chinDown || state.fsr >= 24;
    if (state.mode !== 4 || !active) {
      state.arpTimer = null;
      releaseAll();
      return;
    }
    const { stepIdx, octave, octIdx } = getCurrentAim();
    const triad = diatonicChord(state.scaleIdx, stepIdx, octave, false);
    const pattern = [triad[0], triad[1], triad[2], clamp(triad[0] + 12, 0, 127), triad[2], triad[1]];
    const n = pattern[state.arpStep % pattern.length];
    state.arpStep++;
    releaseAll();
    sendNoteOn(0, n, 100);
    renderMatrices(stepIdx, octIdx);
    const stepMs = clamp(Math.round(185 - state.pitch * 2), 95, 280);
    state.arpTimer = setTimeout(tick, stepMs);
  };
  tick();
}

function drumName() {
  if (state.roll <= -18) return "Snare";
  if (state.roll >= 18) return "Hat";
  return state.pitch >= 16 ? "Crash" : "Kick";
}

let strikeTimer;
function triggerNodStrike() {
  synth.enable();
  const { octIdx, stepIdx, note } = getCurrentAim();
  if (state.mode === 5) {
    // Headbang Drumkit Ch 10
    let drum = 36;
    if (state.roll <= -18) drum = 38;
    else if (state.roll >= 18) drum = state.chinDown ? 46 : 42;
    else if (state.pitch >= 16) drum = 49;
    sendNoteOn(9, drum, 118);
    setTimeout(() => {
      sendNoteOff(9, drum);
      renderMatrices(stepIdx, octIdx);
    }, 100);
  } else {
    releaseAll();
    sendNoteOn(0, note, 116);
    strikeTimer = setTimeout(() => {
      sendNoteOff(0, note);
      renderMatrices(stepIdx, octIdx);
    }, 360);
  }
  renderMatrices(stepIdx, octIdx);
}

// Tilt Pad Pointer Handling
function setPadFromPointer(e, start = false) {
  const rect = elPad.getBoundingClientRect();
  const nx = clamp((e.clientX - rect.left) / rect.width, 0, 1);
  const ny = clamp((e.clientY - rect.top) / rect.height, 0, 1);
  state.roll = (nx - 0.5) * 80;
  state.pitch = (0.5 - ny) * 64;
  syncCursor();
  updateEngine(start);
}

let dragging = false;
elPad.addEventListener("pointerdown", (e) => {
  if (dragging || e.button !== 0) return;
  synth.enable();
  dragging = true;
  elPad.setPointerCapture(e.pointerId);
  elPad.focus({ preventScroll: true });
  setPadFromPointer(e, true);
});
elPad.addEventListener("pointermove", (e) => {
  if (dragging && elPad.hasPointerCapture(e.pointerId)) setPadFromPointer(e);
});
elPad.addEventListener("lostpointercapture", () => {
  if (!dragging) return;
  dragging = false;
  updateEngine(false);
});

// Keyboard Controls (Arrows + Space + Enter)
window.addEventListener("keydown", (e) => {
  if (play.hidden || dialog.open || e.ctrlKey || e.altKey || e.metaKey) return;
  if (e.target.closest("input,select,textarea,a,button:not(#btn-chin)")) return;
  if (e.code.startsWith("Arrow") || e.code === "Space") e.preventDefault();
  if (e.code === "Space" && !e.repeat) {
    e.preventDefault();
    synth.enable();
    state.chinDown = true;
    elBtnChin.classList.add("active");
    updateEngine(true);
  } else if (e.code === "Enter" && !e.repeat) {
    e.preventDefault();
    triggerNodStrike();
  } else if (e.code === "ArrowLeft") {
    state.roll = clamp(state.roll - 6, -40, 40);
    syncCursor();
    updateEngine(false);
  } else if (e.code === "ArrowRight") {
    state.roll = clamp(state.roll + 6, -40, 40);
    syncCursor();
    updateEngine(false);
  } else if (e.code === "ArrowUp") {
    state.pitch = clamp(state.pitch + 5, -32, 32);
    syncCursor();
    updateEngine(false);
  } else if (e.code === "ArrowDown") {
    state.pitch = clamp(state.pitch - 5, -32, 32);
    syncCursor();
    updateEngine(false);
  }
});

window.addEventListener("keyup", (e) => {
  if (e.code === "Space" && state.chinDown) {
    state.chinDown = false;
    elBtnChin.classList.remove("active");
    updateEngine(false);
  }
});

function syncCursor() {
  elCursor.style.left = clamp(50 + state.roll * 1.25, 8, 92) + "%";
  elCursor.style.top = clamp(50 - (state.pitch * 100) / 64, 12, 86) + "%";
  elCursor.style.setProperty("--angle", state.roll * 0.6 + "deg");
}

// Display a preview when idle, then follow the actual synth output while playing.
const scope = document.getElementById("scope").getContext("2d");
const samples = new Float32Array(1024);
let scopeFrame = 0;
function previewWave(x) {
  const phase = (x * Math.PI) / 50;
  switch (synth.patch) {
    case "saw":
      return ((x % 100) - 50) * 0.6;
    case "epiano":
      return Math.asin(Math.sin(phase)) * 18;
    case "pad":
      return Math.sin(phase / 2) * 21;
    default:
      return Math.sin(phase) * 23;
  }
}
function drawScope() {
  const live = synth.analyser && state.activeNotes.size;
  if (live) synth.analyser.getFloatTimeDomainData(samples);
  scope.clearRect(0, 0, 400, 96);
  scope.strokeStyle = "#ffd08a";
  scope.lineWidth = 4;
  scope.beginPath();
  for (let x = 0; x < 400; x++) {
    const y = live ? samples[2 * x] * 280 : previewWave(x);
    scope.lineTo(x, 48 - clamp(y, -45, 45));
  }
  scope.stroke();
  scopeFrame = live ? requestAnimationFrame(drawScope) : 0;
}

const volume = document.getElementById("volume");
const sound = document.getElementById("btn-audio");
let lastVolume = Number(volume.value);
function setVolume() {
  const level = Number(volume.value);
  if (level) lastVolume = level;
  if (synth.output) synth.output.gain.setTargetAtTime(level / 100, synth.ctx.currentTime, 0.01);
  sound.setAttribute("aria-pressed", String(level > 0));
  sound.title = level ? "Mute" : "Unmute";
}
volume.addEventListener("input", setVolume);
sound.addEventListener("click", () => {
  volume.value = Number(volume.value) ? 0 : lastVolume;
  setVolume();
});

elBtnChin.addEventListener("pointerdown", () => {
  synth.enable();
  state.chinDown = true;
  elBtnChin.classList.add("active");
  updateEngine(true);
});
const releaseChin = () => {
  if (!state.chinDown) return;
  state.chinDown = false;
  elBtnChin.classList.remove("active");
  updateEngine(false);
};
elBtnChin.addEventListener("pointerup", releaseChin);
elBtnChin.addEventListener("pointerleave", releaseChin);
elBtnChin.addEventListener("pointercancel", releaseChin);

document.getElementById("btn-nod").addEventListener("click", triggerNodStrike);
document.getElementById("btn-panic").addEventListener("click", () => {
  stopPlaying();
  synth.panic();
  logMidi([0xb0, 123, 0], "GLOBAL PANIC (All Notes Off)");
});
document.getElementById("btn-clear-log").addEventListener("click", () => {
  elLog.textContent = "";
});

elFsr.addEventListener("input", () => {
  synth.enable();
  const prev = state.fsr >= 24;
  state.fsr = Number(elFsr.value);
  elFsrVal.textContent = state.fsr;
  updateEngine(!prev && state.fsr >= 24);
});

document.getElementById("sim-mode").addEventListener("change", (e) => {
  stopPlaying();
  state.mode = Number(e.target.value);
  document.getElementById("sim-synth").disabled = state.mode === 5;
  document.getElementById("sim-scale").disabled = state.mode === 5;
  play.classList.toggle("drums", state.mode === 5);
  document.getElementById("hold-label").textContent = [
    "Hold note",
    "Hold note",
    "Strike",
    "Hold chord",
    "Repeat",
    "Hit drum",
    "Test filter",
    "Toggle bass",
  ][state.mode];
  document.getElementById("instruction").textContent = [2, 5].includes(state.mode)
    ? "Tap the pad to play"
    : "Drag the bowler to play";
  document.getElementById("hint").textContent = hints[state.mode];
  updateEngine(false);
});
document.getElementById("sim-scale").addEventListener("change", (e) => {
  releaseAll();
  state.scaleIdx = Number(e.target.value);
  updateEngine(false);
});
document.getElementById("sim-synth").addEventListener("change", (e) => {
  synth.patch = e.target.value;
  if (!scopeFrame) drawScope();
});

let tiltEnabled = false;
document.getElementById("btn-gyro").addEventListener("click", async (e) => {
  const button = e.currentTarget;
  if (tiltEnabled) {
    tiltEnabled = false;
    stopPlaying();
    button.lastChild.textContent = "Phone tilt";
    return;
  }
  if (typeof DeviceOrientationEvent === "undefined") {
    button.lastChild.textContent = "Tilt unavailable";
    return;
  }
  synth.enable();
  if (
    typeof DeviceOrientationEvent !== "undefined" &&
    typeof DeviceOrientationEvent.requestPermission === "function"
  ) {
    try {
      const res = await DeviceOrientationEvent.requestPermission();
      if (res !== "granted") throw new Error("Motion access denied");
    } catch (_) {
      button.lastChild.textContent = "Tilt blocked";
      return;
    }
  }
  tiltEnabled = true;
  window.ondeviceorientation = (ev) => {
    if (play.hidden || !tiltEnabled) return;
    if (ev.gamma == null || ev.beta == null) return;
    state.roll = clamp(ev.gamma, -40, 40);
    state.pitch = clamp(ev.beta - 35, -32, 32);
    syncCursor();
    updateEngine(false);
  };
  button.lastChild.textContent = "Disable tilt";
});

// Live USB micro:bit Receiver via Chrome/Edge WebSerial (supports both "usb" 0xAA-framed and "usb_raw")
function dispatchExternalMidi(bytes) {
  if (play.hidden) return;
  const [st, d1 = 0, d2 = 0] = bytes;
  const hi = st & 0xf0;
  const ch = st & 0x0f;
  if (hi === 0x90 && d2 > 0) {
    sendNoteOn(ch, d1, d2);
  } else if (hi === 0x80 || (hi === 0x90 && d2 === 0)) {
    sendNoteOff(ch, d1);
  } else if (hi === 0xb0) {
    if (synth.midiOut) synth.midiOut.send(bytes);
    if (d1 === 74) synth.setCutoffCC(d2);
    if (d1 === 11) synth.setExpressionCC(d2);
    if (d1 === 123 || d1 === 120) releaseAll();
    logMidi(bytes, `USB CC#${d1} Ch${ch + 1} = ${d2}`);
  } else {
    if (synth.midiOut) synth.midiOut.send(bytes);
    logMidi(bytes, `USB MIDI Ch${ch + 1}`);
  }
  renderMatrices(2, 2);
}

document.getElementById("btn-usb-serial").addEventListener("click", async (e) => {
  synth.enable();
  if (!("serial" in navigator)) {
    alert(
      "WebSerial requires Chrome, Edge, or Chromebook (HTTPS or localhost). Use tools/usb_midi_bridge.py for other browsers.",
    );
    return;
  }
  try {
    const port = await navigator.serial.requestPort();
    await port.open({ baudRate: 115200 });
    e.target.textContent = "USB micro:bit Live ✓";
    logMidi([0xaa], "Connected to Receiver micro:bit via WebSerial @ 115,200 baud!");
    const reader = port.readable.getReader();
    const buf = [];
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      for (const b of value) buf.push(b);
      while (buf.length > 0) {
        if (buf[0] === 0xaa) {
          // Framed OUTPUT_MODE="usb": [0xAA, len, ...midi]
          if (buf.length < 2) break;
          const mlen = buf[1];
          if (mlen !== 2 && mlen !== 3) {
            buf.shift();
            continue;
          }
          if (buf.length < 2 + mlen) break;
          const msg = buf.slice(2, 2 + mlen);
          buf.splice(0, 2 + mlen);
          dispatchExternalMidi(msg);
        } else if ((buf[0] & 0x80) !== 0) {
          // Raw OUTPUT_MODE="usb_raw"
          const hi = buf[0] & 0xf0;
          const mlen = hi === 0xc0 || hi === 0xd0 ? 2 : hi >= 0x80 && hi <= 0xe0 ? 3 : 0;
          if (mlen === 0) {
            buf.shift();
            continue;
          }
          if (buf.length < mlen) break;
          const msg = buf.splice(0, mlen);
          dispatchExternalMidi(msg);
        } else {
          buf.shift();
        }
      }
    }
  } catch (err) {
    if (err.name !== "NotFoundError") console.error(err);
  }
});

// WebMIDI Output Discovery
document.getElementById("find-midi").addEventListener("click", ({ target }) => {
  if (!navigator.requestMIDIAccess) {
    target.textContent = "Web MIDI unavailable";
    return;
  }
  navigator
    .requestMIDIAccess()
    .then((access) => {
      const sel = document.getElementById("midi-out-select");
      const populate = () => {
        target.textContent = access.outputs.size ? "MIDI outputs" : "No MIDI outputs found";
        sel.innerHTML = '<option value="">WebMIDI: Built-in Synth Only</option>';
        access.outputs.forEach((out) => {
          const opt = document.createElement("option");
          opt.value = out.id;
          opt.textContent = `MIDI Out: ${out.name}`;
          sel.appendChild(opt);
        });
        sel.value = synth.midiOut?.id || "";
      };
      populate();
      access.onstatechange = populate;
      sel.onchange = () => {
        stopPlaying();
        synth.midiOut = sel.value ? access.outputs.get(sel.value) : null;
      };
    })
    .catch(() => {
      target.textContent = "Retry MIDI access";
    });
});

// --- Schematics Tab Viewer ---
const schemImg = document.getElementById("schem-img");
const schemOpen = document.getElementById("schem-open");
document.getElementById("schem-tabs").addEventListener("click", (e) => {
  const btn = e.target.closest(".tab");
  if (!btn) return;
  document.querySelectorAll("#schem-tabs .tab").forEach((t) => t.classList.remove("active"));
  btn.classList.add("active");
  schemImg.src = btn.dataset.src;
  schemOpen.href = btn.dataset.src;
  schemImg.alt = `${btn.textContent} diagram`;
});

// --- Artifact Manifest Loader ---
async function loadManifest() {
  const list = document.getElementById("artifact-list");
  try {
    const resp = await fetch("assets/manifest.json");
    if (!resp.ok) throw new Error("No manifest yet");
    const data = await resp.json();
    document.getElementById("build-badge").textContent =
      `${data.version} • ${data.commit} • ${data.artifact_count} artifacts`;

    list.innerHTML = "";
    const priority = data.artifacts.filter(
      (a) =>
        a.category === "firmware-hex" || (a.category === "firmware-python" && !a.path.includes("v1-compact")),
    );
    priority.forEach((item) => {
      const row = document.createElement("div");
      row.className = "artifact-item";
      const isHex = item.name.endsWith(".hex");
      row.innerHTML = `
        <div class="artifact-meta">
          <strong>${item.name}</strong>
          <span class="${isHex ? "tag-hex" : ""}">
            ${isHex ? "Flashable micro:bit HEX" : "Standalone MicroPython"} • ${(item.bytes / 1024).toFixed(1)} KB • sha256:${item.sha256.slice(0, 10)}
          </span>
        </div>
        <a class="btn btn-sm ${isHex ? "btn-primary" : "btn-secondary"}" href="assets/${item.path}" download>Download</a>
      `;
      list.appendChild(row);
    });
  } catch (_) {
    list.innerHTML = `
      <div class="artifact-item">
        <div class="artifact-meta"><strong>hat_standalone.py</strong><span>Standalone MicroPython for Hat micro:bit #1</span></div>
        <a class="btn btn-sm btn-secondary" href="assets/python/hat_standalone.py" download>Download</a>
      </div>
      <div class="artifact-item">
        <div class="artifact-meta"><strong>receiver_standalone.py</strong><span>Standalone MicroPython for Receiver micro:bit #2</span></div>
        <a class="btn btn-sm btn-secondary" href="assets/python/receiver_standalone.py" download>Download</a>
      </div>`;
  }
}

// --- In-Browser Custom Firmware Generator ---
const cfgTarget = document.getElementById("cfg-target");
cfgTarget.addEventListener("change", () => {
  const isHat = cfgTarget.value === "hat";
  document.querySelectorAll(".hat-only").forEach((el) => el.classList.toggle("hidden", !isHat));
  document.querySelectorAll(".rx-only").forEach((el) => el.classList.toggle("hidden", isHat));
});

function patchPy(src, overrides) {
  let out = src;
  for (const [k, v] of Object.entries(overrides)) {
    const lit =
      typeof v === "boolean" ? (v ? "True" : "False") : typeof v === "string" ? JSON.stringify(v) : String(v);
    out = out.replace(new RegExp(`^(${k}\\s*=\\s*)([^#\\n]+)(.*)$`, "m"), `$1${lit}$3`);
  }
  return out;
}

document.getElementById("cfg-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const isHat = cfgTarget.value === "hat";
  const srcUrl = isHat ? "assets/python/hat_standalone.py" : "assets/python/receiver_standalone.py";
  const resp = await fetch(srcUrl);
  if (!resp.ok) {
    alert("Could not load base firmware script. Run python tools/build_artifacts.py first.");
    return;
  }
  const base = await resp.text();
  const overrides = {
    RADIO_CHANNEL: Number(document.getElementById("cfg-rchan").value),
    RADIO_GROUP: Number(document.getElementById("cfg-rgroup").value),
  };
  if (isHat) {
    overrides.MOUNT_ORIENTATION = document.getElementById("cfg-mount").value;
    overrides.DEFAULT_MODE = Number(document.getElementById("cfg-mode").value);
    overrides.DEFAULT_TRIGGER = Number(document.getElementById("cfg-trig").value);
    overrides.HAT_ID = Number(document.getElementById("cfg-hatid").value);
    overrides.MIDI_CHANNEL = Number(document.getElementById("cfg-chan").value) - 1;
    overrides.ENABLE_NEOPIXEL = document.getElementById("cfg-neopixel").checked;
    overrides.ENABLE_LOCAL_AUDIO = document.getElementById("cfg-localaudio").checked;
  } else {
    overrides.OUTPUT_MODE = document.getElementById("cfg-outmode").value;
    overrides.MAP_HAT_ID_TO_CHANNEL = document.getElementById("cfg-mapid").value === "true";
  }

  const customized = patchPy(base, overrides);
  const blob = new Blob([customized], { type: "text/x-python" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = isHat
    ? `beard-organ-hat-id${overrides.HAT_ID}.py`
    : `beard-organ-receiver-${overrides.OUTPUT_MODE}.py`;
  a.click();
  URL.revokeObjectURL(a.href);
});

// --- Interactive BOM Calculator ---
const BOMS = {
  starter: [
    [2, "BBC micro:bit (V2 recommended)", "Bowler transmitter + USB Receiver", 36],
    [1, "2×AAA Battery Pack w/ JST-PH & Switch", "Bowler battery pack", 2],
    [2, "AAA Alkaline or NiMH Batteries", "~15–20 hr runtime", 2],
    [1, "Micro-USB Data Cable", "Flashing + USB-MIDI Bridge to DAW", 3],
  ],
  classic: [
    [2, "BBC micro:bit (V1 or V2)", "Bowler transmitter + MIDI Receiver", 36],
    [1, "2×AAA Battery Pack w/ JST-PH & Switch", "Bowler battery pack", 2],
    [1, "micro:bit Edge Breakout Board", "Clean access to P0, P1, P2, 3V, GND", 4],
    [1, "5-Pin DIN 180° Socket or 3.5mm TRS Jack", "Hardware MIDI OUT port", 2],
    [1, "33 Ω + 10 Ω 1/4W Resistors", "CA-033 3.3V MIDI current loop", 1],
    [1, "Momentary Tactile or Magnetic Reed Switch", "Chin-strap trigger (SW)", 2],
    [1, "60cm 2-Core Silicone Wire + Felt", "Crown-to-chin flexible lead", 2],
  ],
  stage: [
    [2, "BBC micro:bit (V1 or V2)", "Bowler transmitter + Stage Receiver", 36],
    [1, "2×AAA Battery Pack + Edge Breakout", "Power + clean interconnections", 6],
    [
      1,
      "Velostat Sheet (4×4cm) + Copper Tape (or FSR 402)",
      "Expressive chin pressure pad (Velocity + Aftertouch)",
      6,
    ],
    [1, "10 kΩ Resistor + 100 nF Ceramic Capacitor", "FSR voltage divider + smoothing", 1],
    [
      1,
      "74HC14 DIP-14 IC + 100 nF Decoupling Cap",
      "Stage-grade 24 mA MIDI OUT buffer (V1 & vintage synths)",
      1,
    ],
    [1, "DIN-5 + 3.5mm TRS-A + 33 Ω + 10 Ω", "Dual hardware MIDI outputs", 3],
    [1, "Green 5mm LED + 220 Ω + Stomp Footswitch", "P1 TX Activity LED + P2 Panic Stomp", 5],
    [1, "ABS / 3D-Printed Stompbox Enclosure (110×65×35mm)", "Road-ready Receiver housing", 8],
  ],
  ensemble: [
    [5, "BBC micro:bit V2 (4 Hats + 1 Shared Receiver)", "4-piece wireless Hat Band", 90],
    [4, "2×AAA Battery Packs + 8× AAA Batteries", "Power for 4 hats", 14],
    [2, "Chin Switches + 1× Velostat FSR + 1× Piezo/Zener", "Mixed trigger rigs across 4 hats", 14],
    [1, "Stage-Grade Buffered Receiver Kit (74HC14 + DIN + TRS + Box)", "Shared 16-ch MIDI Base Station", 24],
  ],
};

function renderBom(tier) {
  const rows = BOMS[tier];
  const body = document.getElementById("bom-body");
  let total = 0;
  body.innerHTML = rows
    .map(([qty, name, purpose, cost]) => {
      total += cost;
      return `<tr><td><strong>${qty}</strong></td><td>${name}</td><td>${purpose}</td><td>$${cost}</td></tr>`;
    })
    .join("");
  document.getElementById("bom-cost").textContent = `$${total}`;
}

document.getElementById("bom-tabs").addEventListener("click", (e) => {
  const btn = e.target.closest(".tab");
  if (!btn) return;
  document.querySelectorAll("#bom-tabs .tab").forEach((t) => t.classList.remove("active"));
  btn.classList.add("active");
  renderBom(btn.dataset.tier);
});

// Keep existing bookmarks and browser history working across views.
const play = document.getElementById("simulator");
const dialog = document.querySelector("dialog");
const hints = [
  document.getElementById("hint").textContent,
  "Move away from the centre to play. Return to the centre to stop.",
  "Each tap plays one short note.",
  "Drag to play chords instead of single notes.",
  "Drag up to speed up the pattern or down to slow it down.",
  "Left for snare, right for hi-hat, top for crash and centre for kick.",
  "Move right for a brighter sound. Tap to hear it.",
  "Drag to play over a bass note. Tap again to stop.",
];

function stopPlaying() {
  dragging = state.chinDown = false;
  elBtnChin.classList.remove("active");
  clearTimeout(state.arpTimer);
  state.arpTimer = null;
  releaseAll();
  state.roll = state.pitch = state.fsr = 0;
  elFsr.value = elFsrVal.textContent = "0";
  syncCursor();
  updateEngine(false);
}

function showView() {
  const sections = [...document.querySelectorAll("main > section")];
  const view = sections.find((section) => "#" + section.id === location.hash) || play;
  if (view !== play && !play.hidden) stopPlaying();
  dialog.close();
  for (const section of sections) section.hidden = section !== view;
  const group = { bom: "schematics", cheatsheet: "schools" }[view.id] || view.id;
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + group) {
      link.setAttribute("aria-current", "page");
      document.title = "Beard Organ · " + link.textContent;
    } else link.removeAttribute("aria-current");
  }
  window.scrollTo(0, 0);
}

window.addEventListener("hashchange", showView);
window.addEventListener("blur", () => {
  if (dragging || state.chinDown || state.arpTimer || state.droneLatched || state.mode === 1) stopPlaying();
});
document.getElementById("connect").onclick = () => dialog.showModal();
document.getElementById("monitor-toggle").onclick = (e) => {
  const panel = document.getElementById("monitor");
  panel.hidden = !panel.hidden;
  e.currentTarget.setAttribute("aria-expanded", String(!panel.hidden));
  if (!panel.hidden) panel.scrollIntoView({ block: "nearest" });
};

drawScope();
showView();
renderBom("starter");
updateEngine(false);
loadManifest();
