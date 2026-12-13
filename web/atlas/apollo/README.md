# Apollo — From Three Inputs to the Moon

[Five investigations](https://randosy.github.io/project-atlas/atlas/apollo/) · [Wokwi simulation](https://wokwi.com/projects/483264795422781441) · [Handbook 2.17, page 36](https://randosy.github.io/project-atlas/atlas/handbook/#apollo)

Open ApolloNOR/ApolloNOR.ino with the Arduino IDE for Uno R3, or use sketch.ino and diagram.json together in a Wokwi Uno project. The hosted simulation needs no hardware.

With power disconnected, wire switches A/B/C from D2/D3/D4 to GND. The internal pull-ups give logical 1 when closed. Use the onboard LED or wire D8 through 330 ohms to the LED anode, cathode to GND. Upload and open Serial Monitor at 9600 baud. Set the requested row, then send n. Send r to reset.

At steps 2, 9 and 25 expect 7, 5 and 8 correct rows. After 25 test all eight rows. Only 000 should light the LED. The simulated AVR transcript includes an intentional wrong row and reset. Tested in AVR simulation and Wokwi. Physical wiring has not been bench-tested.

The sketch learns a Boolean function using labelled examples. Apollo used fixed gates. The DSKY activity is a classroom model of selected commands. It does not run AGC software.
