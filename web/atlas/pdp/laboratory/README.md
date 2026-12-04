# Project Atlas — PDP-8 Laboratory v1.2

Open [the laboratory](https://randosy.github.io/project-atlas/atlas/pdp/laboratory/) in a modern browser. The self-contained HTML is also the complete inspectable JavaScript source and can be downloaded for offline use.

## Getting started
- Console: step through the initial addition example or use Run / Continue.
- Assembler: select an example, Open source, then Assemble & load; run or step on Console.
- ASM / Instruction Set (F1): searchable floating guide with MRI, OPR, IOT, syntax and examples. Esc closes the guide.
- Boot FOCAL-69: answer YES at the startup question, then enter TYPE 2+2,! or TYPE FSQT(144),! at the asterisk prompt.

Seven tabs cover Console, Assembler, Debugger, Core memory, Paper tape, Experiments, and Reference & tests. The laboratory is an instruction-level 4K educational emulator; it does not implement cycle timing, OS/8, extended memory or optional EAE arithmetic. The separate [FOCAL exhibit](../focal69/) and Python/Pico ATLAS-8 archive are retained.

## Validation and provenance
Development checks for v1.2 reported 20 passing CPU diagnostics, four working ASM examples, and Chromium tests of the guide. Native FOCAL arithmetic was tested during v1.1 development. The original DEC FOCAL program is executed by the simulated CPU, not a JavaScript FOCAL parser. See [the earlier FOCAL laboratory provenance](../focal69/README.md) for the archived memory image and historical references.

The unmodified release HTML has SHA-256 `62db67c07b96cbad9bd7b0a430a40c729164dae925d540d6676a9ff194afad99` and Git blob SHA `ab4acb7ac882fc39d8d392fdc8785e55ae2d2727`. The Pages build may insert discovery metadata into the served HTML.
