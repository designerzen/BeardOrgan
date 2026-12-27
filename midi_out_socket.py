
# http://multiwingspan.co.uk/micro.php?page=midi
# https://github.com/edouardtheron/py-midi/blob/master/midi/midi.py

# from microbit import *
from microbit import uart

def connect_socket(baudrate=31250, bits=8, parity=None, stop=1, tx=pin0):
    uart.init(baudrate, bits, parity, stop, tx)

def send_socket_bytes(bytes):
    uart.write(bytes)