# ATLAS classroom challenges

[Explore Project ATLAS](https://randosy.github.io/project-atlas/atlas/) · [Robot Mathematics and Motion Lab](https://randosy.github.io/project-atlas/atlas/cutebot-scientific-lab/)

## Choose a ten-minute challenge

- [03 · Did the voltage change while the display stood still?](voltmeter-steps.md) — Test a sensor alarm with two virtual meters.
- [02 · Would you put the first slip back?](matching-pairs.md) — Test two school fair games with four paper slips.
- [01 · Which robot gets the job?](#01--which-robot-gets-the-job) — Compare stopping distances using a dot plot.

## 01 · Which robot gets the job?

**10 minutes · Paper and pencil · Measurement, averages and engineering design**

A robot delivers a package to a line 100 cm away. It succeeds if it stops within 2 cm of the line, including the edges of the shaded band. You have five trial runs from each robot. The numbers are illustrative.

![Dot plot of five stops each. A stops at 94, 95, 95, 95 and 96 cm. B stops at 96, 98, 100, 102 and 104 cm. The accepted range is 98 through 102.](robot-stops.svg)

**Make a choice.** Which robot would you use right now? Which would you pick if you had time to adjust its motion first? Defend both choices using the drawing.

**Draw your fix.** On paper, move every blue dot 5 cm to the right. What changed about the center of the group? What happened to the spread?

<details>
<summary>Reveal the results and a question for the class</summary>

A missed all five deliveries. B made three, even though its average was exactly 100 cm. A averaged 95 cm but its stops spanned only 2 cm. Moving A’s dots gives 99, 100, 100, 100 and 101 cm. All five are now inside the band.

The picture shows what would happen under a perfect 5 cm shift. Would changing a motor command really move every stop by the same amount?

</details>

**Try it on the floor.** Mark a starting line and target with tape. Use the same point on the chassis for every measurement. Run five trials, change one setting, then collect five new readings. Compare the number of successful deliveries before and after. Change the floor surface and predict what will happen next.

[More investigations and teacher notes](https://github.com/RandoSY/project-atlas#can-a-robot-be-consistent-and-still-be-wrong) · [Explore educational robot hardware](https://randosy.github.io/project-atlas/atlas/rescuing-the-root/)
