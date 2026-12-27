from microbit import *

MIDI_NOTE_ON  = 0x90
MIDI_NOTE_OFF = 0x80
MIDI_CHAN_MSG = 0xB0
MIDI_CHAN_BANK = 0x00
MIDI_CHAN_VOLUME = 0x07
MIDI_CHAN_PROGRAM = 0xC0



def midiSetInstrument(chan, inst):
    if chan>15:
        return
    inst-=1
    if inst>127:
        return
    msg = bytes([MIDI_CHAN_PROGRAM | chan, inst])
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
  return      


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

Start()
lastA = False
lastB = False
bass = 0x24
snare = 0x26

while True:
    a = button_a.is_pressed()
    b = button_b.was_pressed()
    if a==True and lastA==False:
        midiNoteOn(9,bass,127)
    elif a==False and lastA==True:
        midiNoteOff(9,bass,127)
    if b==True and lastB==False:
        midiNoteOn(9,snare,127)
    elif b==False and lastB==True:
        midiNoteOff(9,snare,127)   
    lastA = a
    lastB = b
    sleep(10)