// Standard ELECFREAKS CuteBot with micro:bit v2; MakeCode JavaScript.
let deadline = 0
bluetooth.startUartService()
bluetooth.onBluetoothDisconnected(function () {
    deadline = 0
    cuteBot.stopcar()
})
bluetooth.onUartDataReceived(serial.delimiters(Delimiters.NewLine), function () {
    const line = bluetooth.uartReadUntil(serial.delimiters(Delimiters.NewLine)).trim()
    if (line == "I") { bluetooth.uartWriteString("cutebot\n"); return }
    if (line == "S") {
        deadline = 0
        cuteBot.stopcar()
        bluetooth.uartWriteString("OK\n")
        return
    }
    const fields = line.split(" ")
    const l = parseInt(fields[1]), r = parseInt(fields[2]), ms = parseInt(fields[3])
    if (fields.length == 4 && fields[0] == "D" && Math.abs(l)<=100 && Math.abs(r)<=100 && ms>=1 && ms<=2000) {
        deadline = input.runningTime()+ms
        cuteBot.motors(l,r)
    } else bluetooth.uartWriteString("ERR command\n")
})
basic.forever(function () {
    if (deadline && input.runningTime() >= deadline) {
        deadline = 0
        cuteBot.stopcar()
        bluetooth.uartWriteString("OK\n")
    }
    basic.pause(10)
})
