# very basic midi implementation
# has two pulic methods like webAPI
# noteOn
# noeOff
from microbit import *

# MIDI COMMANDS =======================

MIDI_TEMPO = 0x51
# MIDI_TIME_SIGNATURE = 0x58
# MIDI_KEY_SIGNATURE = 0x59

# turn note off
MIDI_NOTE_OFF = 0x80
# turn on note
MIDI_NOTE_ON  = 0x90
# make the note alter after triggering
MIDI_NOTE_AFTER_TOUCH = 0xA0

# specific channel message
MIDI_CHANNEL_CONTROL_CHANGE = 0xB0

# MIDI_CHANNEL_BANK = 0x00
# MIDI_CHANNEL_VOLUME = 0x07

MIDI_CHANNEL_PROGRAM_CHANGE = 0xC0
MIDI_CHANNEL_AFTER_TOUCH = 0xD0
MIDI_CHANNEL_PITCH_BEND = 0xE0
MIDI_SYSEX = 0xF0


MIDI_CHANNEL_PITCH_BEND = 0x0e

def set_instrument(chan, inst):
    if chan>15: 
        return
    # zero based index
    inst-=1
    if inst>127: 
        return
    return bytes([MIDI_CHANNEL_CONTROL_CHANGE | chan, inst])


def note(chan, n, vel, command):
    # outside boundaries
    if chan>15: 
        return
    if n>127: 
        return
    if vel>127: 
         return  
    # good data -> serialise to bytes
    return bytes([command | chan, n, vel])

def note_off(chan, n, vel):
    return note( chan, n, vel, MIDI_NOTE_OFF )

def note_on(chan, n, vel):
    return note(chan, n, vel, MIDI_NOTE_ON)