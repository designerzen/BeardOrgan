from microbit import *

MIDI_NOTE_ON  = 0x90
MIDI_NOTE_OFF = 0x80
MIDI_CHAN_MSG = 0xB0
MIDI_CHAN_BANK = 0x00
MIDI_CHAN_VOLUME = 0x07
MIDI_CHAN_PROGRAM = 0xC0

tune = [0x3C, 0x3C, 0x43, 0x43, 0x45, 0x45, 0x43, 0x41, 0x41, 0x40, 0x40, 0x3E, 0x3E, 0x3C]
beats = [1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2]
tunelength = 14
paws = 300


def midiSetInstrument(chan, inst):
    if chan>15:
        return
    inst-=1
    if inst>127:
        return
    msg = bytes([MIDI_CHAN_PROGRAM | chan, inst])
    uart.write(msg)

def midiSetChannelVolume(chan, vol):
  if chan>15:
        return
  if vol>127:
        return
  msg = bytes([MIDI_CHAN_MSG | chan, MIDI_CHAN_VOLUME, vol])
  uart.write(msg)

def midiSetChannelBank(chan, bank):
  if chan>15:
        return
  if bank>127:
        return
  msg = bytes([MIDI_CHAN_MSG | chan, MIDI_CHAN_BANK, bank])
  uart.write(msg)

def midiNoteOn(chan, n, vel):
  if chan>15:
        return
  if n>127:
        return
  if vel>127:
       return  
  msg = bytes([MIDI_NOTE_ON | chan, n, vel])
  uart.write(msg)

def midiNoteOff(chan, n, vel):
  if chan>15:
        return
  if n>127:
        return
  if vel>127:
        return  
  msg = bytes([MIDI_NOTE_OFF | chan, n, vel])
  uart.write(msg)


def Start():
    uart.init(baudrate=31250, bits=8, parity=None, stop=1, tx=pin0)
    midiSetInstrument(0,10)

Start()

while True:
    for i in range(0, tunelength):
        midiNoteOn(0, tune[i], 127)
        sleep(beats[i]*paws)
        midiNoteOff(0, tune[i], 127)
        sleep(paws/10)
    sleep(3000)