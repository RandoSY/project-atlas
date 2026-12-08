' Three 100 ms flashes
#chip 10F200, 4
#define LED GPIO.0
Dir LED Out
Repeat 3
  PulseOut LED, 100 ms
  Wait 100 ms
End Repeat
End
