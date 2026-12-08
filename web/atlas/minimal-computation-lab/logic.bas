' Two-input AND gate with nested conditions
#chip 10F200, 4
Dir GPIO.0 Out
Dir GPIO.1 In
Dir GPIO.3 In
Do
  If GPIO.1 = 1 Then
    If GPIO.3 = 1 Then
      Set GPIO.0 On
    Else
      Set GPIO.0 Off
    End If
  Else
    Set GPIO.0 Off
  End If
Loop
