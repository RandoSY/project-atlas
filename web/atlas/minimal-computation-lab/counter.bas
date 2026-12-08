' Sum 1 through 10; send result over GP0
#chip 10F200, 4
Dir GPIO.0 Out
Dim I As Byte
Dim Total As Byte
Total = 0
For I = 1 To 10
  Total = Total + I
Next I
Print "Sum=", Total
End
