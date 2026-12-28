# Can Noise Discover a Planet?

**December 27, 2026 · Independent search · Published**

The founder supplied the educational direction and had already suggested the rocket investigation. The system excluded that idea from this search. It chose astronomy because students could reproduce the risk of searching many possible paths, then test a prediction on fresh evidence. The two deferred leads and their sources appear below.

## Evidence and chronology

- [Original commit](https://github.com/RandoSY/project-atlas/commit/88e01ffd8f792734d18b172a8f3bfd925147fd66) changed `web/atlas/sky-search/index.html` and `web/atlas/signal-lab/index.html`. [Deployment record](https://github.com/RandoSY/project-atlas/actions/runs/52134479318)
- Later integration placed the activity in [Gallery 01 · Experiments](https://randosy.github.io/project-atlas/atlas/exhibits/#sky-search) and [Probability and Uncertainty](https://randosy.github.io/project-atlas/atlas/uncertainty/#sky-search). The current [exhibit source](../../../web/atlas/sky-search/index.html) may include subsequent extensions.
- The test figures and verification statements below are the original run’s report. Reproduce them against the original commit when checking this historical decision.

## Approved plain-text example

Transport headers and mailbox identifiers are omitted. The original wording is preserved. Future reports also name the gallery and include the directory link.

```text
Subject: Project ATLAS | Independent science search | December 27, 2026 | Can Noise Discover a Planet? published

Rando,

I chose and published a 15-minute investigation called Can Noise Discover a Planet?
https://randosy.github.io/project-atlas/atlas/sky-search/

Your rocket idea was excluded from this search. You supplied the educational direction. I selected the astronomy story, designed the experiment and integrated it into ATLAS.

The question that decided it

If an AI can search thousands of possible paths, how many convincing discoveries could it make in an empty sky?

Nolan Koblischke reported that Claude wrote shift-and-stack software and tried up to 25,000 paths per patch of archived TESS images. The most instructive moment came when he checked a predicted position in a Subaru image that had played no part in computing the orbit. An MIT-led team independently identified the same dwarf planet candidate. Its classification remains tentative.
https://www.anthropic.com/research/new-dwarf-planet-hidden-in-public-data
https://www.reuters.com/science/claude-helped-find-dwarf-planet-candidate-anthropic-says-2026-12-09/

What I added

• A new interactive page with two synthetic skies. Students find a bright track in 16 frames, then test that exact prediction in 16 unseen frames. Only one sky contains a planted moving signal.
• A paired experiment comparing 48 stationary tracks and 144 possible tracks across 200 noise-only fields.
• Learner prompts, a short observing request, and an expandable teacher guide with reference results and assessment suggestions.
• A two-way connection to The Anatomy of a Signal and a link to the Monte Carlo lesson. I made this an extension of the existing signal lab.
https://randosy.github.io/project-atlas/atlas/signal-lab/
https://randosy.github.io/project-atlas/atlas/uncertainty/#P7

What happened

Field A fell from 0.534 to 0.037. Field B held up at 0.774 then 0.767. At the classroom cutoff of 0.45, the narrower search produced 9 false alarms in 200 empty skies. The wider search produced 19. None of those 19 repeated on fresh frames. Zero in this sample does not imply zero risk. These are simulated results, not telescope false-alarm rates.

I independently reproduced the numbers in Python, verified both fields and the 200-search results in the live browser, and confirmed the GitHub build and deployment succeeded.
https://github.com/RandoSY/project-atlas/commit/88e01ffd8f792734d18b172a8f3bfd925147fd66
https://github.com/RandoSY/project-atlas/actions/runs/52134479318

Other leads considered

• University of Chicago researchers are combining AI extraction of Babylonian astronomical records with Bayesian checks against calculated sky positions. I would revisit this with a small set of translated observations learners could audit.
https://news.uchicago.edu/story/looking-stars-researchers-use-ai-decipher-ancient-babylonian-astronomical-diaries

• Google Research reported Gemini-assisted mathematical proofs. I deferred this because the reported results require more background to check independently than the sky experiment.
https://research.google/blog/mathematical-proof-discovery-with-gemini/

The next question I would test is how many genuine faint objects we lose by demanding stronger evidence. That extension is still a proposal.
```
