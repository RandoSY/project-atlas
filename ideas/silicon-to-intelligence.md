# From Silicon to Intelligence — technical capstone

**Lifecycle:** incubator / starter release v0.3 (2026-12-06).
**Author direction:** Randall S. Young. AI-assisted curriculum development.
**Problem:** Can an ordinary investigator learn how intelligence is constructed, from digital computation to a physically acting machine, with existing modest hardware?
**Central idea:** a single progressively transparent laboratory trajectory, not a collection of unrelated CUDA and AI courses. Keep a CPU reference, migrate numerical primitives to CUDA, assemble a miniature transformer, train locally, then use validated wireless robot commands and returned telemetry to investigate biological adaptive behavior.
**Constraints:** Quadro M4000 (8 GB, Maxwell sm_52), compatible CUDA 12.x or earlier, single GPU, FP32, small licensed datasets, local computation, existing CuteBot micro:bit V2, Arduino Alvik, ESP32 robots, SparkFun XRP (interface unverified). No cloud requirement, paid APIs, hardware upgrade or general-purpose LLM claim.
**Curricular lineage:** What Could One Bit Do? → von Neumann 1945 → COSMAC ELF → LINC/PDP scientific computing → Tiny to Titan → this technical capstone. Complementary scientific capstone: Circuits to Genomes. Also connects Bargain Bin Robotics, Robot Passport, SDL, and CAP (Capture, Analyze, Publish).
**Laboratories:** 01 CPU/GPU; 02 vector processing; 03 matrix multiplication and numerical primitives; 04 artificial neuron; 05 multilayer neural networks; 06 backpropagation; 07 tokenization; 08 attention; 09 miniature GPT; 10 pretraining; 11 supervised fine-tuning; 12 conversational inference; 13 performance evaluation; 14 language to robot commands; 15 wireless integration; 16 embodied AI: From Silicon to Life — The Moth, the Silverfish and Euglena.
**Evidence status:** Lab 01 Python/NumPy and CUDA C++ sources supplied; browser arithmetic and rule-based command validation supplied. The v0.2 exhibit supplies two original conceptual illustrations and a deterministic interactive phototaxis model. No verified GPU timing, trained model, or physical robotics integration yet. Later labs are plans with completion gates.
**Safety:** the model never directly drives motors. Deterministic validated structured commands, human confirmation, firmware speed/duration limits, watchdog, independent stop, obstacle checks and communication-loss shutdown are required before supervised physical tests.
**Next action:** run Lab 01 CPU first, compile sm_52 CUDA source, compare identical seeded matrices, capture actual timings and numerical agreement; only then advance.
**Recovery:** [public exhibit](https://randosy.github.io/project-atlas/atlas/silicon-to-intelligence/) and [pinned publishing source](https://github.com/RandoSY/project-atlas/tree/bb6ed86acaa06a7274f972caf7d338544db03648/web/atlas/silicon-to-intelligence). The pinned source preserves the full 16-stage guide, two executable-source files, and cover.

**Handbook:** [Successor’s Curriculum Handbook v2.12, technical capstone chapter (pp. 28–31)](https://randosy.github.io/project-atlas/atlas/handbook/v2.12.html#silicon-capstone); [current handbook](https://randosy.github.io/project-atlas/atlas/handbook/). The chapter and exhibit retain distinct planned versus verified status.

## Biological behavior extension (v0.2)

[From reflex to reasoning: interactive exhibit](https://randosy.github.io/project-atlas/atlas/silicon-to-intelligence/#bio).

Research question: What is the minimum information-processing architecture necessary to reproduce a particular adaptive behavior found in living organisms? Compare direct sensor–motor coupling, programmed reflex, feedback regulation, a learned policy and a locally trained miniature transformer under matched conditions. Moth-inspired approach and silverfish-inspired avoidance are simplified analogies; Euglena's documented switch between positive and negative phototaxis provides the biological foundation for a preferred-range experiment. The transformer must demonstrate incremental value beyond a deterministic controller and rule-based intent parser on held-out objectives and changed conditions. No living-organism equivalence or completed training is claimed.

The 16-lab curriculum, M4000 constraint and original safety gates are preserved. The online capstone extends Handbook v2.12; the archived edition is unchanged. Source: [v0.2 exhibit commit](https://github.com/RandoSY/project-atlas/blob/191396a4d7ff32a8f9979992ac43c016400e46e3/web/atlas/silicon-to-intelligence/index.html).

## Experiment Zero — LDR baseline (v0.3)

[Interactive Experiment Zero](https://randosy.github.io/project-atlas/atlas/silicon-to-intelligence/#ldr) · [Pinned source](https://github.com/RandoSY/project-atlas/blob/983017d15252b4820f7d23f9a744b412033dc2e1/web/atlas/silicon-to-intelligence/index.html).

Start with a 3.3 V LDR/10 kΩ divider and two-channel sensor feedback. An analog reference is a planned physical build, not merely a sensor schematic or a verified robot. Compare fixed analog feedback, MCU feedback, deterministic search with memory, learned policy, rule-based language parser plus planner, and mini-transformer with the same tools. The browser includes a voltage/ideal ADC demonstrator and movement- and observation-accounted comparisons of local probing against exhaustive sweep. Exhaustive software check: 324/363 local and 363/363 sweep cases reached a global optimum in the static finite field; no physical or trained-model result is implied. Match conditions, compare time, objective success, movement and energy (robot versus whole system; training separately). If simpler computation suffices, that is a successful null result. No LLM advantage is assumed. Original 16 labs and handbook v2.12 remain preserved.
