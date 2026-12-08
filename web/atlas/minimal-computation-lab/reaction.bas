' ATLAS BASIC — one-button reaction game
#chip 10F200, 4
#serialpin 1 ' Dedicated inverted UART TX on GP1
#gpioinit 4 ' GP2 HIGH = buzzer off before TRIS
Dim Seed As Byte
Dim Score As Byte
Dim DelayTicks As Byte
Dim State As Byte
Dim OuterCount As Byte
Dim InnerCount As Byte
Dir GPIO.0 Out
Dir GPIO.1 Out
Dir GPIO.2 Out
Dir GPIO.3 In
Seed = 0
Score = 0
State = 6 ' Power-on self-test (not a trial)
GPIO = 1
DelayTicks = 10
StartupPulse:
Gosub Tick
DelayTicks = DelayTicks - 1
If DelayTicks <> 0 Then Goto StartupPulse
GPIO = 4
State = 0
ReleaseButton:
If GPIO.3 = 1 Then Goto ReleaseButton
Ready:
Seed = Seed + 1
If GPIO.3 = 0 Then Goto Ready
Score = 0
DelayTicks = Seed And 127
DelayTicks = DelayTicks + 80
State = 1
ArmRelease:
If GPIO.3 = 1 Then Goto ArmRelease
WaitCue:
If GPIO.3 = 1 Then Goto FalseStart
Gosub Tick
DelayTicks = DelayTicks - 1
If DelayTicks <> 0 Then Goto WaitCue
GPIO = 1 ' LED on, active-low buzzer on
State = 2
GoLoop:
If GPIO.3 = 1 Then Goto Hit
Gosub Tick
Score = Score + 1
If Score <> 250 Then Goto GoLoop
State = 5
Goto Finish
Hit:
State = 3
Goto Finish
FalseStart:
State = 4
Finish:
GPIO = 4 ' LED off, buzzer off
Gosub Tick
SerialReport State, Score
Goto ReleaseButton
Tick:
OuterCount = 13
OuterLoop:
InnerCount = 255
InnerLoop:
InnerCount = InnerCount - 1
If InnerCount <> 0 Then Goto InnerLoop
OuterCount = OuterCount - 1
If OuterCount <> 0 Then Goto OuterLoop
Return
