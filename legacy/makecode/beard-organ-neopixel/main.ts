let z = 0
let level = 0
let y = 0
let item = 0
let direction = 0
let x = 0
let isPlaying: boolean = false

// 3 here represents the quantity of neopixels.
// the micro:bit can handle upto 8, but we need as
// much juice as possible to drive MIDI
const strip: neopixel.Strip = neopixel.create(DigitalPin.P1, 1, NeoPixelMode.RGBW)

// see http://www.reuk.co.uk/wordpress/testing-accuracy-of-microbit-internal-clock/
const tenseconds: number = 601490

// Events & Interactions
input.onButtonPressed(Button.A, () => {
    isPlaying = true
    basic.showString("Playing", 100)

})
input.onButtonPressed(Button.B, () => {
    isPlaying = false
    basic.showString("Stopped", 100)

})
// A part of the headband has been touched!
input.onPinPressed(TouchPin.P0, () => {

})


// Here we intercept the midi data and send it to the
// gpio pin we set up above
const sendMIDI = (data: Buffer): void => {
    // waiting for beta
    //const buf = pins.createBuffer(data.length);
    //for (let i = 0; i < data.length; ++i)
    //    buf[i] = data[i];
    // serial.writeBuffer(buf);
    serial.writeString("midi:")
    for (let i = 0; i < data.length; ++i) {
        if (i > 0) serial.writeString(",")
        serial.writeNumber(data[i])
    }
    serial.writeLine("")
}
midi.setTransport(sendMIDI)


const determineColour = () => {

    direction = input.compassHeading()
    level = input.lightLevel()

    x = input.acceleration(Dimension.X) / 2
    y = input.acceleration(Dimension.Y) / 2
    z = input.acceleration(Dimension.Z) / 2
    return neopixel.rgb(x, y, 0 - z)
}

basic.forever(() => {
    if (isPlaying) {

        // set pixel colors strip.setPixelColor(0,
        // NeoPixelColors.Blue) strip.setPixelColor(1,
        // 0xff0000) strip.setPixelColor(2, 0x00ff00) 

        // rotate the previous into next
        //strip.shift(1)

        strip.setPixelColor(0, 0x00ff00)
        //strip.setPixelColor(0, determineColour())
        // send the data to the strip
        strip.show()

        // create some rythm
        basic.pause(100)

    } else {

    }
})


midi.playTone(0, 0)

//basic.showString("BEARD ORGAN " + direction + " LEVEL:" + level)
basic.showString("BeardOrgan", 100)

// now we are ready to auto begin!
isPlaying = true