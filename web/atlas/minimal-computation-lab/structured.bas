' Switch drives LED — structured BASIC
#chip 10F200, 4
#define LED GPIO.0
#define Button GPIO.1
Dir LED Out
Dir Button In
Do
  If Button = On Then
    Set LED On
  Else
    Set LED Off
  End If
Loop
