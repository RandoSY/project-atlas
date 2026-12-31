# StepLab teaching edition · 31 December 2026

Start with walkthrough.html from the unpacked study pack or the [online reader](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/learn/walkthrough.html). The 21-page illustrated reading notes accompany the numbered source. These edited lessons preserve the progression of the ten programs. They are not a transcript. The Arduino and board releases remain unchanged.

Export existing walks first. Run 1 uses the separate 0.2 firmware. The annotated 0.3 path covers B2-R1 on CH32X035. Test on the intended carrier before relying on power-cycle recovery.

From docs/instruments/steplab/learn-ch32x035 in the repository, run the following desktop checks with assertions enabled.

```sh
g++ -std=c++11 -x c++ 10_StepLab/HostTest/test.cpp.txt -o walktest && ./walktest
g++ -std=c++11 walkthrough/check.cpp -o check && ./check
```

Both passed on the workstation. The additional check uses the 0.3 headers, 3,000 simulated observations and MOCK_FLASH. Two laps of 50, 39 sweep totals, 8 slots after 9 writes, rejection after a byte change and fallback to ID 8 all passed. This cannot validate real flash, timing, hardware, gait or clinical accuracy.

To rebuild the online reader, companion PDF and ZIP from a repository checkout use Python 3.10+ with reportlab and run python3 walkthrough/build.py from the course directory. The offline ZIP includes the build source for reference. It requires the repository layout to rebuild.
