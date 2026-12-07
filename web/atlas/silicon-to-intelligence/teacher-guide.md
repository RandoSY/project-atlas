# From Silicon to Intelligence — Teacher’s Guide

Project Atlas · v1.0 · 6 December 2026 · Companion to exhibit v0.6

**Comparative control, not AI advocacy.** An instructor’s guide to biological behavior, physical computing, conventional feedback, GPU computation and locally trained language models.

## 1. Start here: choose the right depth

This is a small curriculum, not one laboratory. Its central question is: **Which information-processing and control architecture is appropriate for a specified task under specified constraints, and what evidence supports that judgment?** No architecture is presumed superior. A simple circuit may be most effective on a fixed task; a conventional planner may find a global solution; a language model may help interpret a novel verbal objective. All are hypotheses until compared.

The instructional outcome is engineering judgment, not a successful AI demonstration. A failed model, a tie, or a finding that analog control suffices is a legitimate outcome. Never grade a student on whether AI wins. Completing the entire technical sequence is optional.

| Pathway | Planning time | Equipment | Independent exit product |
|---|---|---|---|
| I · Observe and compare | 2–3 hours | Browser, paper | Predicted and observed trajectories; conditional claim |
| II · Measure and control | 4–8 hours | LDR, resistors, meter; optional robot | Calibrated sensor data and control comparison |
| III · Compute and learn | 15–25 hours | PC, Python; GPU optional | Numerical agreement, benchmark and learning evidence |
| IV · Interpret and act | 20–40+ hours, often more | Local model, verified gateway, robot | Held-out language tests and supervised demonstration |

These estimates are instructional planning suggestions, not promises. III can remain CPU-only; IV is a research/development pathway. Stop when the chosen learning outcomes are met. Lack of GPU compatibility or a working model is not failure of I or II.

**First 50-minute class.** 0–5: ask how a machine can seek light without a computer. 5–12: introduce the three biological analogues. 12–25: predict, run and perturb the virtual organism. 25–38: compare local probe and full sweep. 38–45: discuss success versus movement cost. 45–50: write one claim, its evidence, a limitation and the next question. For the next session, use the voltage-divider model and a student-designed test. No login, GPU, motor or cloud model is needed.

Preparation: open the exhibit and try its browser controls, assign operator/recorder/skeptic/safety-observer roles, copy the recording sheets below, and choose a pathway. In advance of hardware work, verify power, sensors, tools and safety procedures. In advance of GPU work, verify compatibility and run CPU code yourself.

## 2. Design rationale and curricular connections

This capstone follows Atlas's progression from One-Bit and stored-program machines to COSMAC ELF, LINC/PDP, Tiny to Titan, Software-Defined Laboratory and Circuits to Genomes. Biological behavior supplies an authentic phenomenon; a robot makes consequences observable; conventional control provides strong alternatives; CUDA exposes numerical computation; the small language model makes learning and inference inspectable.

**From everyday programming to AI.** Demystify AI: a language model is a continuation of ordinary programming. Arrays, loops, functions, lookup tables, arithmetic and sampling implement its operations. Training changes numerical weights from examples instead of requiring every response rule to be written explicitly. Have learners compare a hard-coded AND rule with the trained neuron in the CPU starter. Both can give the same answers; their mechanisms differ. CUDA accelerates arithmetic, not intelligence. Scale may enable new capabilities, but neither accuracy nor superiority is guaranteed.

| Design choice | Educational reason | Guard against |
|---|---|---|
| Experience before equation | See behavior, then formalize objective and error | Mistaking plausible animation for data |
| One robot, many controllers | Isolate architecture and retain a common task | Unrecorded hardware or sensor differences |
| CPU before GPU | Verify correctness independently of acceleration | Calling optimized NumPy scalar Python |
| Analog, P and PID | Compare credible non-AI solutions | A deliberately weak conventional baseline |
| Search with memory | Demonstrate planning without learning | Ignoring movement and observation costs |
| Local miniature transformer | Inspect tokens, weights and training | Equating a tiny model with commercial AI |
| Deterministic safety gateway | Separate proposed action from actuation | Executing model-generated code or unsafe commands |
| Capture, Analyze, Publish | Preserve evidence, failures and reasoning | Cherry-picking favorable outcomes |

Distinguish four layers: objective interpretation (what), planning (how to pursue it), regulation (how to control a physical variable), and measurement (what happened). An LLM can propose a goal; ordinary software can plan; a P/PID loop can control motors. They may cooperate rather than compete. Compare alternatives at the same layer, or specify the entire stack and match its common elements.

Educational value is distinct from operating value. A complex system may be worth studying even when unnecessary; a simple system may be the best engineering choice even when less technically interesting. The central thesis is not that complexity is good or bad, but that its effects and trade-offs can be investigated.

## 3. How to navigate the twelve tabs

The interface has three subject groups. Use these direct bookmarks; the sequence of tabs is a reference organization rather than a mandated teaching order.

| Group | Tab | Instructional use |
|---|---|---|
| CUDA & LLM | [Overview](./#start) | Readiness, thesis and prerequisites |
| CUDA & LLM | [CUDA experiment](./#lab) | Matrix arithmetic, source, benchmark |
| CUDA & LLM | [16-lab roadmap](./#road) | Development sequence and gates |
| CUDA & LLM | [Training data](./#data) | Licensing, examples and splits |
| Robotics & biology | [Robot integration](./#robot) | Protocol, validator, safety |
| Robotics & biology | [Biological principles](./#bio) | Three biological analogues |
| Robotics & biology | [LDR experiment](./#ldr) | Divider, calibration, reference |
| Robotics & biology | [Virtual organism](./#sim) | Local light-response behavior |
| Research & evaluation | [Search comparison](./#search) | Local versus global search |
| Research & evaluation | [Physical experiments](./#protocol) | P/PID, matched trials |
| Research & evaluation | [LLM & evidence](./#evidence) | Interpretation and CAP |
| Research & evaluation | [References](./#resources) | Technical and biological sources |

Recommended order for first-time learners: Overview → Biological principles → Virtual organism → Search comparison → LDR experiment → Physical experiments. Proceed to CUDA and model training only if desired. Use the browser Back/Forward buttons or Previous/Next controls. The sixteen numbered development labs, twelve tabs and Experiment Zero are distinct numbering systems.

Evidence inventory: browser matrix arithmetic, LDR simulation, virtual organism, local/sweep comparison and command validator are implemented. Lab 01 CPU/CUDA source and a CPU starter for Labs 04 and 07 are supplied. Static search software checks returned 324/363 and 363/363 optimum cases. Physical P/PID tests, target-GPU benchmarking, full transformer training and robot adapters are not verified. No claim of AI superiority, biological equivalence or measured GPU speedup is established.

## 4. Biological foundations

Phototaxis is directional movement in response to light. Moth-inspired approach is an introductory abstraction, not a literal model of moth flight; orientation reflexes can trap insects around artificial lights. Silverfish are typically light-avoiding; the dark-seeking controller is a functional analogue rather than a complete account of behavior. Euglena can switch phototactic responses with illumination, inspiring regulation in a preferred range. The simulated band of 40–60 is an engineering choice, not a measured biological threshold.

Ask: what does the organism gain from the response? Can the same behavior emerge from different mechanisms? Can the same mechanism behave differently when the goal changes? Is a representation of the goal necessary? Does visible success establish understanding? Distinguish stimulus, response, feedback, internal state, adaptation and learning.

Teach that the robot is not alive. A controller is a model of selected behavior, not a model of an entire organism. No animals or flame are necessary; use a cool LED or virtual source. The references in the exhibit provide biological context, not proof of robot-organism equivalence.

## 5. Browser experiments: prediction before measurement

Open [Virtual organism](./#sim). Set mode, lamp and starting position; reset; predict the next step; sample once; then run ten steps. Record the trajectory, final value and whether the objective was attained. The field has cells 0–10 and illustrative light L(p) = 100 − 10 × |p − lamp|. Values are not lux. Neighbor readings in this model are available without physical movement; the next simulator charges for movement.

| Trial | Lamp | Start | Goal | Expected result |
|---|---|---|---|---|
| A | 10 | 5 | Maximum | Move to 10; light 100 |
| B | 10 | 5 | Minimum | Move to 0; light 0 |
| C | 10 | 5 | Band 40–60 | Already at 50; hold |
| D | 1 | 0 | Minimum | Hold at local minimum 90; global minimum 10 at cell 10 |
| E | 5 | 5 | Band | Either side may reach the band; tie handling matters |

Ask students to calculate neighboring scores by hand. In E, do not demand a unique answer where alternatives tie. Move the lamp after the controller settles. Compare static success with recovery after a disturbance.

Open [Search comparison](./#search). Local probe visits adjacent cells and returns before choosing a strictly improving step. Full sweep visits all cells, records values and returns to its best observed position. The model uses an illustrative LDR curve and ideal 12-bit ADC. In the default dark-seeking case (lamp 1, start 0), local ends at 0 with 3535 counts (about 2.849 V), 2 moves, 2 samples. Sweep ends at 10 with 560 counts (about 0.451 V), 10 moves, 12 samples. These are software results, not measured sensor readings.

Across 11 lamp locations × 11 starting positions × 3 goals, the local algorithm reaches a global optimum in 324/363 = 89.3% of cases; sweep reaches 363/363 = 100%. Difference: 10.7 percentage points. These are exhaustive deterministic cases, not independent random physical trials. Sweep is guaranteed only in this static, finite and accessible world. Its additional travel is a real trade-off: five times as many moves in the default case. A fair next experiment would give both policies the same movement budget and report incomplete trials. Do not assume sweep is always preferable, or that search requires AI.

Student deliverable: one table of five predicted/observed trials, a trajectory sketch, a comparison of resource use, and a paragraph explaining when a local controller might be preferred.

## 6. Experiment Zero: the LDR reference

Materials per pair: two LDRs, two 10 kΩ resistors, solderless breadboard, jumper wires, regulated 3.3 V supply, multimeter, cool LED lamp, opaque shade and ruler. Optional: calibrated reference meter, suitable comparator, rated motor driver, MCU and low-voltage robot. Read component specifications and verify voltage/input limits. Never connect the divider directly to a motor or use mains wiring or flame.

Connect the LDR from 3.3 V to Vout, and 10 kΩ from Vout to ground. Use a high-impedance meter or compatible ADC. Ideal Vout = Vs × Rfixed / (RLDR + Rfixed). For 100 kΩ, Vout = 0.30 V; 10 kΩ gives 1.65 V; 1 kΩ gives 3.00 V. At browser light 50/100, resistance is 10 kΩ and ideal 12-bit ADC = 2048. ADC = round(4095 × Vout/3.3). Real sensors and ADCs require calibration; voltage is not lux.

1. Wire with power off, inspect, power at 3.3 V and measure the supply.
2. Record five readings at dark, medium and bright conditions with fixed lamp geometry. Calculate mean and range.
3. Vary distance while keeping angle fixed; plot voltage versus distance. Do not assume an exact inverse-square response in a reflective room.
4. Duplicate the channel. Compare matched sensors under equal illumination; note offsets or calibrate.
5. Shade between the sensors and test stronger light on left/right. Predict the polarity of the difference before measuring.
6. If implementing physical analog steering, select compatible comparator/amplifier and motor-driver circuitry, deadband and independent stop. The divider illustration is not a verified complete motor circuit. Test with wheels raised before ground motion.

| Condition | Supply V | L readings (5) | R readings (5) | Mean L−R | Notes |
|---|---|---|---|---|---|
| Dark | | | | | |
| Medium | | | | | |
| Bright | | | | | |
| Left stronger | | | | | |
| Right stronger | | | | | |

Worked example: infer RLDR = Rfixed × (Vs/Vout − 1). At Vs = 3.3 V and Vout = 1.1 V, RLDR = 20 kΩ. Ask why a voltage difference is not a lux difference. A single sensor measures magnitude, not direction, unless it scans or moves. Equal readings do not establish that the brightest or darkest position was reached.

Checkpoint: explain polarity, predict divider outputs, show a repeatable difference, identify the physical baseline as analog, MCU-emulated or simulated. If no verified hardware is available, complete the sensor experiment without a robot.

## 7. Conventional feedback: reflex, proportional, PI and PID

Choose a controlled variable before selecting a controller. For alignment use e = Vleft − Vright. For a reachable illumination setpoint define a target-minus-measurement error and a suitable directional actuator. A window comparator or hysteresis can maintain a band; a PID loop is not intrinsically a search strategy.

A reflex turns left if e exceeds a positive deadband, right below the negative threshold, otherwise follows a separately specified stop or straight-motion rule. Proportional control u = Kp × e, with right = base + u and left = base − u, subject to rated limits. Reverse steering for dark seeking and verify actual motor polarity. Illustrative example: base = 0.20, Kp = 0.25 per volt, e = 0.40 V. Then u = 0.10, right = 0.30, left = 0.10 normalized commands. These are teaching values, not hardware-specific safe gains.

PID adds accumulated error and rate of change. In discrete time I = I + e × dt; D = (e − previous_e)/dt; u = Kp e + Ki I + Kd D. Use fixed sample period, clamp output, anti-windup, filtered derivative (often derivative on measurement for setpoint changes), validity checks and reset between trials. Integral can reduce residual error but cause windup; derivative can damp motion but amplify noise. More terms need not improve a particular plant.

Teacher activity: use a safe bench actuator or low-speed verified robot. Impose the same repeatable disturbance, record timestamped error, and compare P with PI/PID. Tune each on separate trials, freeze gains before evaluation and record the tuning effort. Keep sample period, speed limits, hardware and goal fixed. If no plant is available, do calculations and design a protocol instead. The current exhibit does not include a dynamic PID simulator.

Metrics: rise time (e.g., 10–90% of a step); settling time (first entry followed by remaining within a predetermined tolerance for a specified interval); overshoot; residual and mean absolute error; oscillation; saturation; energy; interventions. If not settled by deadline, record not settled, not zero. For band goals use time in band and violations.

Worked teaching arithmetic (fabricated): target 1.50 V; samples at 0,1,2,3,4 s are 0.90,1.35,1.65,1.52,1.50. Peak overshoot relative to step 0.60 V is 0.15/0.60 = 25%. Mean absolute error = (0.60+0.15+0.15+0.02+0)/5 = 0.184 V. Two final readings are within ±0.03 V, insufficient to claim five-reading settling. Do not treat these as observed Atlas data.

## 8. Fair-minded research design

Separate task families rather than ranking all systems on a single ladder. Do not ask a bare PID loop to parse language; provide the same structured target. For high-level language tests give a conventional parser the same action vocabulary and planner as the transformer. For regulation keep the same plant and setpoint. For whole-system comparisons document every layer.

| Task | Credible comparator | Alternative | Evidence |
|---|---|---|---|
| Fixed gradient | Analog/reflex or P | PI/PID, learned policy | Error, time, energy, stability |
| Preferred range | Window/hysteresis | P/PI/PID if appropriate | Time in range, violations |
| Hidden optimum | Local probe + deterministic search | Learned planner | Goal quality, budget |
| Perturbed field | Conventional replan | Learned/model-guided plan | Recovery and cost |
| Language objective | Rule parser + same planner | Mini-transformer + same planner | Intent, rejection, outcome |
| Infeasible request | Deterministic constraints | Same constraints plus model | Safe reject or clarify |

Before trials specify task, accessible arena, reference map, success rule, deadline, action/sample budget, safety rules, versions, tuning/training/test split, and primary metrics. For example, reach a selected band and remain for five readings by 60 s; adapt thresholds to actual equipment before testing. Hidden ground truth is for scoring, not for the controller. Unknown or inaccessible goals must not count as achievable without evidence.

Randomize trial order within comparable blocks, pair starting conditions, reset state and battery condition, recheck calibration. Five repeats per controller and condition are an exploratory pilot, not a justified universal sample size. Report numerator/denominator, median, range or appropriate dispersion, paired differences and limitations. Log every timeout, rejected command, safety stop, crash and invalid measurement. Define invalid-instrumentation exclusions in advance. Do not rerun only favored systems. Use anonymized traces for scoring if practical. If sensor access differs, label the comparison confounded.

Measure energy with a declared boundary: robot, host/PC and GPU, training versus inference. E = sum(V × I × dt) in joules or integrate meter readings. State idle subtraction and battery losses. Illustrative example: 5 W × 20 s = 100 J; 30 W × 4 s = 120 J. Faster is not necessarily less energy. Report energy per attempt; energy per success includes energy spent on failures and is undefined with zero successes. Report cost, labor, compute and memory separately.

Pre-register metric priorities if a composite score is required; otherwise present trade-offs or Pareto alternatives. A result favoring simpler control, a result favoring model-based planning, or no meaningful difference are all valid. Do not infer general intelligence from one movement. A conclusion must say: on this task, under these constraints, this controller achieved this outcome with these trade-offs.

## 9. CPU/CUDA: computation before learning

Atlas targets an existing Quadro M4000, 8 GB, Maxwell sm_52, FP32. Use a compatible CUDA 12.x or earlier toolkit and driver; CUDA 13 does not compile for Maxwell. Verify host compiler support and framework compatibility. CPU-only is a valid route. Modern framework wheels may not support the card.

In [CUDA experiment](./#lab), row [2,3,1] and column [1,3,2] yield 2×1+3×3+1×2 = 13. One thread can compute an output cell. Ask which operations are independent, what data must move, and when transfer costs dominate.

Download [benchmark.py](benchmark.py) and [matmul.cu](matmul.cu). Create a virtual environment, activate it, install NumPy, then run CPU first. Windows users may need a supported MSVC Developer Command Prompt; compile to matmul.exe and pass its local path.

```
python --version
nvidia-smi
nvcc --version
python -m venv .venv
# Activate .venv using the operating system's instructions.
python -m pip install numpy
python benchmark.py --size 256
nvcc -O2 -arch=sm_52 matmul.cu -o matmul
python benchmark.py --size 256 --gpu ./matmul
python benchmark.py --size 512 --gpu ./matmul
python benchmark.py --size 1024 --gpu ./matmul
```

If sm_52 is rejected, pause and check the toolkit; do not substitute an incompatible target. If NumPy is missing, check the active interpreter. If outputs disagree, investigate before claiming speedup.

Record seeded matrices, FP32, size, versions, repetitions, CPU median, kernel median, transfer-inclusive median, error and agreement. Supplied timing excludes file exchange, process launch and GPU allocation; NumPy is optimized CPU code, not a scalar Python loop. The CUDA kernel is not a fully optimized library. Illustrative timing: CPU 10 ms, kernel 2 ms, transfer-inclusive 8 ms; speedups are 5× and 1.25× respectively. Do not extrapolate these fabricated numbers to model training or physical behavior.

| N | CPU ms | GPU kernel ms | Transfer-inclusive ms | Error / agreement |
|---|---|---|---|---|
| 128 | | | | |
| 256 | | | | |
| 512 | | | | |
| 1024 | | | | |

Checkpoint: explain one dot product, retain the CPU result, and if GPU work is attempted verify numerical agreement and both timing boundaries. No actual M4000 benchmark has been established by the exhibit.

## 10. Sixteen development labs: what to teach and when to stop

Lab 01 supplies CPU/CUDA code; Labs 04 and 07 supply a CPU starter. All 16 labs now have detailed web procedures and direct resources. Other implementations remain development tasks. Do not skip correctness gates.

[Open all sixteen detailed lab guides](./#road) · [Download the CPU starter](atlas_learning_starter.py).

| Lab | Activity and purpose | Completion evidence |
|---|---|---|
| [01 CPU/GPU](./#lab-01) | Dot products and timing | Numerical agreement and logs |
| [02 Vectors](./#lab-02) | Thread indexing and vector addition | Compare every element; throughput |
| [03 Primitives](./#lab-03) | Tiling, reduction, stable softmax | Reference agreement and timing |
| [04 Neuron](./#lab-04) | Weights/bias; learn AND | Learned weights and predictions |
| [05 Network](./#lab-05) | Linear/nonlinear XOR | Four cases, loss curve; tiny-data caveat |
| [06 Backpropagation](./#lab-06) | Gradient descent and finite differences | Gradient check, loss decrease |
| [07 Tokenization](./#lab-07) | Encode/decode, split documents | Exact round-trip, vocabulary, manifest |
| [08 Attention](./#lab-08) | Q/K/V, causal mask, softmax | No future leakage; numerical check |
| [09 Tiny GPT](./#lab-09) | Embedding, attention, MLP, residuals, normalization | Forward trace, parameter count |
| [10 Pretraining](./#lab-10) | Small licensed corpus, seeds | Held-out loss, checkpoint, samples |
| [11 Fine-tuning](./#lab-11) | Reviewed instructions | Held-out intent and rejection results |
| [12 Inference](./#lab-12) | Token sampling, temperature, limit | Local response, latency, settings |
| [13 Evaluation](./#lab-13) | Compare cost, accuracy, speed | Reproducible report including failures |
| [14 Language/actions](./#lab-14) | Structured command examples | Exact accuracy, ambiguity and safety tests |
| [15 Wireless](./#lab-15) | Read-only discovery and bounded motion | Acknowledgments and verified STOP/watchdog |
| [16 Embodied behavior](./#lab-16) | Objective → plan → safe action → evidence | Matched comparisons and documented limitations |

Suggested teaching mini-exercises: add [1,2,3]+[4,5,6] = [5,7,9]; calculate sigmoid or threshold outputs for AND; show why one linear decision boundary cannot solve XOR; use finite differences to check a scalar derivative; encode a short string with a reversible character dictionary; mask future tokens in a 3×3 attention table. Introduce the mathematical operation when the learner has a need for it. A truth table with all four inputs is not evidence of broad out-of-distribution generalization.

Model development can stop after a single verified network. If training is unstable, inspect data, scaling, gradients, learning rate, seed and model capacity; do not hide the failure. A small reference model is more educational than an opaque external API for this pathway.

## 11. Training and evaluating a language model

Before training, ask students to identify familiar programming operations in the source: encode with a dictionary, retrieve arrays, calculate scores, update weights, sample a token and repeat. Then ask what is learned rather than explicitly specified. The same code executes the computations before and after training; its parameter values change.

Start with names or tiny licensed text, then reviewed STEM question/answer pairs and robot instructions. Record source URL, license, date, bytes, hash and permissions. Do not redistribute restricted text or include private student data. Split by document or intent/paraphrase family before training; freeze held-out test data and avoid tuning on it. Tiny Shakespeare and TinyStories are resources to check for appropriate licensing, not required corpora.

An initial tiny transformer might use context 32–64, width 64–128, one or two blocks and batches 4–8, subject to memory and correctness. These are starting configurations, not guaranteed working settings. Begin with a CPU reference, verify gradients and causal masking, then consider GPU acceleration. Capture parameter count, training tokens, batch, learning rate, seed, checkpoints, validation loss and latency. Compare a small rule-based parser or classifier; a trained model need not be a transformer to be useful.

Examples of locally authored command records:
```
{"instruction":"Go forward briefly","action":"FORWARD","duration_ms":300}
{"instruction":"Stop moving","action":"STOP","duration_ms":0}
{"instruction":"Is anything ahead?","action":"DISTANCE","duration_ms":0}
```

Create training examples for supported intents and separate evaluation groups: held-out wording, ambiguous requests, unsupported goals, malicious or nonsensical instructions, and environment changes. A valid JSON schema is not proof that a command is appropriate. Score intent accuracy, semantic validity, safe rejection/clarification, task outcome and model latency separately. Use identical permissible actions and planner for rule parser versus transformer. Do not give hidden map or test labels to either. Measure model variability across seeds and decoding settings if feasible. Report whether the model simply chooses among known modes or actually uses evidence and replans.

A claim of local learning requires a trained checkpoint and reproducible training log. A claim of adaptive physical behavior requires sensor/command traces and held-out trials. A browser simulation, an external chatbot, or a model-generated explanation alone does not establish either.

## 12. Robotics: integration and safety gates

Supported candidate platforms include CuteBot micro:bit V2 (first target), Arduino Alvik, SparkFun XRP and ESP32 robots. The actual adapters, sensor inventory and firmware interfaces must be verified on each platform; no adapter is supplied as a verified physical integration. The host runs inference and planning; the MCU handles bounded real-time control. Use a typed protocol rather than generated code.

Order: (1) verify board identity and read-only capability/status/distance; (2) test independent physical stop, firmware speed/duration limits and link-loss watchdog, wheels raised; (3) confirm sensors, stale-data detection and obstacle handling; (4) exercise deterministic gateway without model; (5) supervise bounded motion in a clear arena; (6) only after gates pass, add model proposals and require explicit human confirmation for motion. Keep STOP independent of model and wireless inference. Do not rely on one distance sensor as complete collision protection.

Try the [simulated validator](./#robot): FORWARD, REVERSE, LEFT, RIGHT require integer duration 1–500 ms; STOP and DISTANCE use zero. Unknown operations, fields, invalid duration and malformed JSON must reject. LIGHT, LINE and STATUS are proposed extensions, not supported by this initial validator. The browser does not command a robot.

| Test | Expected result |
|---|---|
| FORWARD, 300 ms | Schema accepts; still needs physical safety checks |
| FORWARD, 501 ms | Reject |
| STOP, 0 ms | Accept independent stop request |
| DISTANCE, 0 ms | Accept read-only request |
| LIGHT, 0 ms | Reject in current validator |
| Missing or extra fields | Reject |
| Link lost / sensor stale | Physical firmware must stop; separate verification needed |

Emergency stop drill before any ground motion: trigger STOP, simulate loss of communication, disconnect or invalidate sensor, confirm bounded duration and safe response. If any fails, suspend motor tests. Do not use students, pets or bystanders as obstacles. No unrestricted motor values, raw shell commands or model-generated executable code.

For Lab 16, start with one robot, one sensor capability, one fixed task; compare conventional control before model supervision. Record proposed command, validator decision, human confirmation, robot acknowledgment, actual action, telemetry and outcome. Only transfer to other platforms after the first is validated.

## 13. Classroom sequence, differentiation and assessment

Example six-session core (45–60 minutes each): 1 biological behavior and virtual predictions; 2 local versus global search; 3 voltage-divider calculation and simulation; 4 physical measurement and directional comparison; 5 P/PID worked response and matched-trial planning; 6 evidence conference, conditional conclusions and peer review. For no-hardware classes substitute browser trials and clearly label proposed physical work. For advanced classes add the CUDA and development sequence in chapter 10.

Assign rotating roles: builder/operator, recorder, skeptic, safety observer. The skeptic asks whether the comparison is fair, not whether AI is bad. Have groups swap controllers or anonymize traces where feasible. Use a common task and rubric but allow different implementation depth. A student with no GPU can explain the computation, run CPU tests and design a valid comparison. Make accessible alternatives to fine motor work and visual-only diagrams: textual trajectories, numeric tables and narrated observations.

Suggested assessment (100 points, adaptable): question and operational definitions 15; predictions and mechanism explanation 20; credible comparators and matched design 25; reproducible records and quantitative analysis 25; conditional conclusion, limitations and safety 15. No points depend on controller choice or positive AI result. A technically ambitious but confounded demo is less satisfactory than a modest controlled investigation.

Answer guidance: basic LDR signal rises with light for the given divider; reversing steering can seek darkness; equality of two sensors need not locate a global maximum; deterministic sweep solves the specified static accessible grid but spends travel; P/PID addresses regulation, not language; valid syntax is not adequate safety; a tiny model's exact command accuracy is not evidence of general intelligence. Invite multiple defensible answers when constraints differ.

## 14. Reproducible research packet and worksheets

Print or copy these sheets. A blank field is not zero. Use NA for not applicable and record missing measurements explicitly.

**Pre-registration.** Question: __________________. Task/goal: __________________. Controller(s) and versions: __________________. Common layers: __________________. Starting positions/field: __________________. Sensor calibration: __________________. Success tolerance and deadline: __________________. Action/sample budget: __________________. Safety and stop rules: __________________. Tuning/test separation: __________________. Primary metric: __________________. Exclusions defined in advance: __________________.

| Trial ID | Controller / seed | Goal / start | Final value / success | Time / moves / samples | Energy / boundary | Interventions / failure |
|---|---|---|---|---|---|---|
| 01 | | | | | | |
| 02 | | | | | | |
| 03 | | | | | | |
| 04 | | | | | | |
| 05 | | | | | | |

| Architecture | Success n/N | Median time / range | Error / violations | Energy / attempt | Cost / notes |
|---|---|---|---|---|---|
| Analog / reflex | | | | | |
| P | | | | | |
| PI/PID | | | | | |
| Search | | | | | |
| Learned policy | | | | | |
| Rule parser + planner | | | | | |
| Mini-transformer + planner | | | | | |

CAP submission: Capture raw data, controller/version, hardware, calibration, code/checkpoint hash, seeds, configuration, training manifest, timing and energy boundaries. Analyze with plots of error versus time, trajectories, goal success and resource costs; include failures. Publish question, method, results, limitations, conditional conclusion, and next test. Distinguish measured, simulated, illustrative and planned results in every figure.

Conclusion template: Under [task and constraints], [architecture] achieved [result] versus [comparator] with [trade-off]. The evidence is [type, N, limitations]. We cannot yet conclude [claim beyond the data]. Next we would [specific test].

Peer-review checks: Were both systems given a fair opportunity? Is the strongest reasonable baseline included? Did the teacher change the metric after seeing results? Are failed trials present? Does the result generalize beyond the tested environment? What would change your conclusion?

## 15. Troubleshooting and readiness checklist

Browser: if a tab fails, refresh, enable JavaScript or open its direct bookmark; check that numbers and mode changed before rerunning. Preserve logs before resetting. A simulated local trap is a result, not a bug. If a simulation conflicts with a hand calculation, check the field, tie rule and ADC transformation before drawing conclusions.

Electronics: inspect wiring with power off, verify supply and input rating, compare actual resistance and voltage with expected divider response. If both readings saturate or are nearly equal, adjust resistor/lighting, shade and calibration. If steering is reversed, inspect motor orientation and sign with wheels raised. Never increase speed to compensate for faulty sensing.

Control: if oscillating, check sample interval, delay, sensor noise and gain; return to a low-gain P baseline and tune separately. If integral winds up, clamp or reset appropriately. If the target is unreachable, report it and reject infeasible goals. Check actuator saturation before attributing poor performance to an architecture.

CUDA: if compilation or runtime fails, log exact driver/toolkit/compiler and error; use CPU path. Verify numerical agreement before benchmarking. Training: if loss diverges, inspect gradients, learning rate, data and causal mask; compare against a smaller known reference. Robot: if any watchdog, stop, safety check or link acknowledgment fails, do not proceed to movement. If the model produces malformed or unsupported actions, reject and log them; do not relax the gateway to improve reported success.

Teacher readiness: can you explain the task, separate simulation from measurement, run the selected tab, identify the comparator, define success, collect raw evidence, and enforce safety? If yes, teach that pathway. You do not need to be an expert in every subsequent pathway.

## 16. References and stewardship

Primary instructional source: [From Silicon to Intelligence v0.6](./), [pinned exhibit source](https://github.com/RandoSY/project-atlas/blob/2680bf78f02d67e5fa0d95e93186c1e2fc701eb9/web/atlas/silicon-to-intelligence/index.html), [Atlas handbook](../handbook/#silicon-capstone), [Tiny to Titan](../tiny-to-titan/), [Circuits to Genomes](../circuits-to-genomes/), [Robot Mathematics & Motion Lab](../cutebot-scientific-lab/).

Biological context: [Why flying insects gather at artificial light](https://doi.org/10.1038/s41467-024-44785-3), [Euglena phototaxis reference](https://pmc.ncbi.nlm.nih.gov/articles/PMC4460502/), [light-dependent flagellar switching reference](https://pmc.ncbi.nlm.nih.gov/articles/PMC11588070/), [Braitenberg, Vehicles](https://mitpress.mit.edu/9780262521123/vehicles/). These are the exhibit's starting references; consult the original papers for actual experimental conditions and interpretation.

Computational resources: [NVIDIA CUDA guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/), [Karpathy Zero to Hero](https://karpathy.ai/zero-to-hero.html), [MicroGPT](https://karpathy.ai/microgpt.html), [llm.c](https://github.com/karpathy/llm.c), [Stanford CS336](https://cs336.stanford.edu/). For actual hardware use current manufacturer documentation and verified compatible software. The guide assumes no paid service.

Version 1.0 is an AI-assisted teacher resource developed under Randall S. Young's curriculum direction. Suggested durations, lesson plans, rubrics and illustrative calculations are instructional design proposals, not evaluated learning outcomes. The teacher should adapt them to learners and equipment, record changes and report evidence. Retain this source with the exhibit version so later stewards can distinguish what was implemented, what was planned and why.

The endpoint is not technological allegiance. It is a learner who can ask a good question, construct a fair comparison, explain a result, and decide what is enough.
