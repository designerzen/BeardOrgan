# load things in...
# http://multiwingspan.co.uk/micro.php?page=midi

from microbit import *

# interfaces
import midi_out_radio
import midi_out_socket
import midi_commands

# we create an method here that communicates with both our midi
# setups, the midi out socket and also midi over radio
def midi_send(bytes):
    send_socket_bytes(bytes)
    send_radio_bytes(bytes) 

# note
def midi_command(chan=1, note=1, vel=255):
    # switch
    midi_send( note_on(chan, note, vel) )
    midi_send( note_off(chan, note, vel) )

# start! -----------------------------------------------
connect_radio()
# this could be triggered if the socket has a plug in it
# which could be detected by using the MIDI extra pins
# and seeing if the power goes through to ground or not
connect_socket()

# listen to hat activity...
while True:
    for j in range(1,20):
        midiSetInstrument(0,j)
        for i in range(60,69):
            midiNoteOn(0,i,127)
            sleep(500)
            midiNoteOff(0,i,127)
            sleep(100)
    sleep(1000)