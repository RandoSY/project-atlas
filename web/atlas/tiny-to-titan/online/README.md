# Tiny to Titan — online lab v0.3

No physical hardware required for the online exercise.

## Tiny: Wokwi
1. Open https://wokwi.com/projects/new/attiny85 .
2. Replace sketch.ino and diagram.json with the files in this directory.
3. Add TinyDebug using Library Manager, or create libraries.txt containing TinyDebug.
4. Start simulation. Capture 32 lines of 65 characters from the serial monitor. TinyDebug uses a simulation-only debug interface; no wires are needed.
5. Compare with ../source/expected.txt, or paste into the exhibit's Verify & Scale tab.

## Titan: Google Colab
Open https://colab.research.google.com/github/RandoSY/project-atlas/blob/atlas-web-preview/web/atlas/tiny-to-titan/online/tiny-to-titan.ipynb .
Select a GPU runtime and run the notebook cells. GPU availability and model depend on quota; H100 is not required or guaranteed. Compare the small GPU result with the Wokwi capture, then run the optional scale experiment.

## Physical extensions
See ../digispark/README.md for USB upload and external TTL serial capture. TinyDebug is not a physical USB serial port. See ../source/README.md for bare AVR and local CUDA builds.

## Evidence
Rule 30, zero exterior, single center seed, 65 cells, 32 rows including seed: 2080 displayed states, 2015 computed updates. This release independently compared the XOR implementation against all reference states: exact match. The original source and reference are preserved. Wokwi, physical AVR and CUDA execution remain unverified for this release. Simulation timing is not physical-device timing.

Docs: https://docs.wokwi.com/parts/wokwi-attiny85 and https://docs.wokwi.com/diagram-format .
