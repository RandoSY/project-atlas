# Did the voltage change while the display stood still?

**10 minutes · Electronics · Browser and pencil · No hardware needed**

A greenhouse sensor sends a voltage to a computer. You want to catch a rise of one millivolt (one thousandth of a volt). A teammate suggests sounding an alarm whenever the computer’s reading goes up. Can you find a change that the alarm would miss?

## Try to fool the alarm

1. Open [The One-Dollar Laboratory](https://randosy.github.io/project-atlas/atlas/one-dollar-laboratory/#try) at **Can you see one millivolt?** Set the slider to 1,000 mV.
2. Copy the first number on each display. Each number is a **code** the computer assigns to a small range of voltages. The number after the slash is the highest possible code.
3. Predict which codes will change. Press **+1 mV** five times, recording both codes after each press. Circle any repeated code and underline any jump larger than one.

## Compare your record

![From 1000 to 1005 mV the 10-bit codes are 310, 310, 310, 311, 311, 311. The 12-bit codes are 1241, 1242, 1243, 1244, 1246, 1247.](voltmeter-steps.svg)

How many of the five rises would each alarm catch? Why did the 12-bit display skip 1245?

<details>
<summary><strong>Check your answer and test a new prediction</strong></summary>

The 10-bit alarm catches **one of five** rises, from 1,002 to 1,003 mV. The 12-bit alarm catches **all five**. These results describe the illustrated simulation.

Imagine two rulers of equal length. One has four times as many divisions. The same small move can stay inside a wide division yet cross two narrow boundaries.

An analog-to-digital converter (ADC) does this with voltage. The simulation divides 3,300 mV into 1,024 equal intervals at 10 bits or 4,096 at 12 bits. Each interval is about 3.22 mV or 0.806 mV wide. Code 1245 occupies a narrow interval between the two settings of 1,003 and 1,004 mV. The slider steps right over it.

**Try one more press.** At 1,006 mV, both codes rise, to 312 and 1249. The starting point matters.

</details>

**Make a recommendation.** Which converter would you try first? Before trusting a real alarm, hold the voltage steady and record 20 readings. If the code wanders, what could you change about the alarm rule to avoid false alerts?

[Explore the classroom challenges](README.md) · [Project ATLAS](https://randosy.github.io/project-atlas/atlas/)
