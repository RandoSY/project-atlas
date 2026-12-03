# Project Atlas — PDP-8 / FOCAL-69 Laboratory 1.0

## Run
Open `index.html` in Chrome, Edge or Firefox. All JavaScript and the archived FOCAL memory image are embedded. No server, installation, internet connection or Python is required. If a managed browser forbids local HTML, use an ordinary browser or serve the directory with `python -m http.server 8000` and open `http://localhost:8000/`.

1. The computer boots automatically at octal 0200. Answer `YES` to the startup question (retain LOG, EXP and ATN). Wait for the `*` prompt.
2. Enter `TYPE 2+2,!` and press Enter. It should print `4.0000`.
3. Open Program lab, select Squares, and click Transfer & GO. This replaces any existing numbered program. The terminal displays the squares. Save the transcript or the editor's `.foc` file.
4. For inspection, use Machine & tapes. Examine pauses execution. Single step executes one machine instruction; Set PC sets the program counter to the octal Address field. Continue resumes execution. Deposit writes one word and can corrupt software; reboot restores the original bundled image.

## Architecture
- 4096 12-bit words; octal PC, AC, IR, MQ and one-bit link; switch register defaults to zero.
- AND, TAD, ISZ, DCA, JMS, JMP, current/zero page and indirect addressing, auto-index locations 0010–0017; basic OPR groups 1 and 2 and non-EAE MQ operations.
- Instruction-level keyboard/teleprinter and basic paper tape reader/punch, interrupt enable and deferred ION. No cycle accuracy. A host-side input pacing mechanism prevents the original FOCAL interpreter from mistaking bulk pasted characters for asynchronous interrupts.
- DEC BIN and RIM loaders (4K only); BIN checksums checked. Core image format: two base64-alphabet characters per 12-bit word, high six bits first; omitted trailing words are zero. This is **not** ordinary Base64 encoding of bytes. Core export preserves memory, not all CPU registers or external devices. Loading starts at the specified address with reset registers.
- FOCAL is the historical DEC machine-code program. JavaScript executes instructions only; there is no host-side FOCAL parser or host calculator.
- Uninstalled devices do not respond to IOTs; their opcodes are reported in the Machine tab. FOCAL probes optional hardware at startup. A combined/undefined rotate is modeled as no rotate, with a diagnostic. EAE arithmetic, extended memory fields, OS/8 disk devices, other peripherals and cycle-level timing are outside scope. Do not assume all PDP-8 applications run.

## Source and verification
`core.js`: independent JavaScript CPU and loaders. `ui.html`: dashboard template. `focal69.core.txt`: historical 4K memory image, encoded as described above. `build.py`: produces the self-contained `index.html` from those files. `test.js`: Node.js regression suite. `browser_test.py`: optional Chromium/Playwright end-to-end checks (load HTML via set_content so restricted test environments need not open file URLs). `validation.txt`: actual test transcript. `browser-preview.png`: captured Chromium console.

Run `node test.js` for processor, loaders and historical FOCAL validation; `python build.py` to rebuild. Optional browser test: install Python Playwright and Chromium, adjust executable path if required, then `python browser_test.py`.

CPU regression tests and FOCAL arithmetic, floating point, variables, transcendental function, stored program, listing, run and erase were executed. Original BIN tape bytes were not available in the build environment, so the BIN loader was verified on synthetic records (including a bad checksum), not the original tape. The bundled memory image was independently checked against its archived source using a 32-bit FNV-style word hash `4c929d54` over all 4096 words (not a cryptographic integrity assertion). Browser controls were tested in Chromium. No cross-browser conformance claim.

## Historical material and provenance
- DEC, *FOCAL 1969 promotional booklet*, reproduced with permission by Douglas W. Jones: https://homepage.divms.uiowa.edu/~jones/pdp8/focal/focal69.html
- Computer History Museum, FOCAL collection: https://softwarepreservation.computerhistory.org/FOCAL/
- Bundled memory image: `Word mem[]` in Nino Ivanov's `focal69DUE.ino` (Git blob SHA `2bcacab5f2797dcc6192a9d909dfdadba9d4c485`), derived from Jean-Claude Wippler's PDP-8 emulator after loading FOCAL-69. https://github.com/KedalionDaimon/DEC-PDP-8-on-Arduino/blob/master/focal69DUE.ino
- Independent archive for historical paper tapes: https://www.pdp8online.com/ftp/images/paper_tape/ (look for `focal69.bin`).
- SIMH reference instructions: https://techtinkering.com/2009/05/26/emulating-a-dec-pdp8-with-simh/

Historical FOCAL software is attributed to Digital Equipment Corporation and is not claimed as original work of this simulator. This is a preservation/educational package, not a grant of rights to the historical code. Check original distribution terms before public redistribution. The new JavaScript CPU is independent of the Arduino emulator's source code.