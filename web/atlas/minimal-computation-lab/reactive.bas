' Project ATLAS - GC BASIC reactive logic example
' External compiler example; compile and inspect on your installed GCStudio.
#chip 10F200, 4
Dir GPIO.0 Out
Dir GPIO.1 In
Do
  If GPIO.1 = 1 Then
    Set GPIO.0 On
  Else
    Set GPIO.0 Off
  End If
Loop
