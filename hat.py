# this is the UI aka the Hat!

# responsible for monitoring sensors
# and converting the sensor data into useful
# music making values


from microbit import *

# convert light


# follow motion of device

# listen for changes in resistance on this pin
# as this is the chinterface
# MicroPython understands the following gesture names: 
# "up", "down", "left", "right", "face up", "face down", "freefall", "3g", "6g", "8g", "shake". Gestures are always represented as strings.
# returns a number between 0-255
def get_direction():

    if accelerometer.is_gesture("shake") :  
        display.scroll("shake", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("up") :  
        display.scroll("up", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("down") :  
        display.scroll("down", delay=150, wait=True, loop=False, monospace=False) 
        display.scroll("up", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("left") :  
        display.scroll("left", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("right") :  
        display.scroll("right", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("face up") :  
        display.scroll("face up", delay=150, wait=True, loop=False, monospace=False) 
    elif accelerometer.is_gesture("face down") :  
        display.scroll("face down", delay=150, wait=True, loop=False, monospace=False) 