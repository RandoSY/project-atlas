' ATLAS BASIC — reactive logic
#chip 10F200, 4
Dir GPIO.0 Out
Dir GPIO.1 In
Do
If GPIO.1 = 1 Then Goto LedOn
Set GPIO.0 Off
Goto RepeatLoop
LedOn:
Set GPIO.0 On
RepeatLoop:
Loop
