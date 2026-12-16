const cars=[[4,2],[4,10],[7,4],[7,22],[8,16],[9,10],[10,18],[10,26],[10,34],[11,17],[11,28],[12,14],[12,20],[12,24],[12,28],[13,26],[13,34],[13,34],[13,46],[14,26],[14,36],[14,60],[14,80],[15,20],[15,26],[15,54],[16,32],[16,40],[17,32],[17,40],[17,50],[18,42],[18,56],[18,76],[18,84],[19,36],[19,46],[19,68],[20,32],[20,48],[20,52],[20,56],[20,64],[22,66],[23,54],[24,70],[24,92],[24,93],[24,120],[25,85]], topics=[
  {
    "id": "sampling",
    "label": "Sampling",
    "title": "Can averaging fix a bad clock?",
    "q": "A light is on for one quarter of every cycle. Can 64 readings get you closer than four? Predict what happens if the clock always catches the same instant.",
    "buttons": "Random phase · 4|Random phase · 64|Locked HIGH · 64",
    "more": "Each batch estimates the fraction of time the light is on. Compare the spread of 2,000 batch estimates. Then lock the clock to the HIGH phase. A perfectly repeatable result can be completely wrong.",
    "math": "For independent readings, SE = √[p(1 − p)/n]. The central limit theorem describes the approach of standardized sample means to a normal distribution for independent, identically distributed readings with finite positive variance. Small samples may still be lopsided. A locked clock violates the sampling model.",
    "transfer": "Replace a synchronized sampling clock with independent random delays. Record the timing method alongside each estimate.",
    "inputs": ""
  },
  {
    "id": "bootstrap",
    "label": "Resampling",
    "title": "How stable is a typical response?",
    "q": "One trial took 600 ms. Should it change the reported response time? Try both summaries, then use your own independent observations.",
    "buttons": "Resample means|Resample medians",
    "more": "The bootstrap draws from the observed list with replacement. Each new list has the original length. The middle 95% of 4,000 summaries gives a rough interval. Compare its width for the two summaries.",
    "math": "Sort the bootstrap estimates and take the 2.5th and 97.5th percentiles. A percentile interval can perform poorly with small samples, tied values or a skewed statistic. It cannot recreate a missing population. Repeated taps by one person do not represent independent people.",
    "transfer": "Choose the quantity that matters. A typical delay and total time lost answer different questions.",
    "inputs": "<label>Times in ms <input id=\"values\" size=\"34\" value=\"210,220,230,240,600\"></label>"
  },
  {
    "id": "prediction",
    "label": "Prediction",
    "title": "Which model earns your trust?",
    "q": "At 14 mph, recorded distances range from 26 to 80 feet. Can a single curve predict a fresh observation? Choose a model before opening either test set.",
    "buttons": "Test every fifth row|Test speeds above 19 mph",
    "more": "Both models use the same training rows. Teal dots show training data. Rust diamonds show held-out observations. The solid line uses speed. The dashed curve uses speed squared. Compare their average misses.",
    "math": "Fit y = a + bz, with z equal to speed or speed squared. Least squares minimizes the sum of squared training errors. Pearson r measures linear association between z and distance. Test MAE = sum of absolute prediction errors divided by test count. A high r alone cannot validate a prediction.",
    "transfer": "Keep a final independent dataset untouched after model selection. These historical measurements are for statistical study only.",
    "inputs": "<small>R cars · 50 historical observations from the 1920s. For statistics education only.</small>"
  },
  {
    "id": "confounding",
    "label": "Confounding",
    "title": "Which robot should the school buy?",
    "q": "Robot A succeeds on 90 of 110 runs. B succeeds on 98 of 110. Would you buy B? Open the route logs before deciding.",
    "buttons": "Pool the runs|Separate routes|Equal route mix",
    "more": "The school assigned more difficult routes to A. Reweighting both robots to the same mix lets you compare performance under a common schedule. The reversal is an example of Simpson’s paradox.",
    "math": "Within a route, rate = successes divided by trials. A standardized rate is a weighted average of those rates with identical weights for each robot. A causal interpretation needs a defensible assignment process. Other differences could still explain the result.",
    "transfer": "Randomize robot order within matched routes. Keep battery charge, payload and scoring rules comparable.",
    "inputs": ""
  },
  {
    "id": "experiment",
    "label": "Experiment",
    "title": "Did the new controller help?",
    "q": "In six matched trials the robot saved 2, 3, 1, 4, 2 and 3 seconds. Could random assignment alone produce a difference this large? Swap the labels within each pair.",
    "buttons": "One label shuffle|All 64 assignments|Reverse the last pair",
    "more": "Each pair had a randomized order. Positive values favor the new controller. Under a sharp null of no effect on any run, reversing a pair changes only its sign. Count both unusually positive and unusually negative averages.",
    "math": "For six independent fair assignments there are 2⁶ = 64 equally likely sign patterns. The two-sided exact p-value is the fraction with an absolute mean at least as large as observed. The paired mean estimates the size of the saving.",
    "transfer": "Ask whether the time saved is useful. A test of zero effect cannot answer that engineering question.",
    "inputs": ""
  },
  {
    "id": "discovery",
    "label": "Discovery",
    "title": "How many surprises should you expect?",
    "q": "Imagine screening many positions for unusual differences. All simulated null hypotheses are true. Predict how often at least one position will look interesting.",
    "buttons": "Test one|Screen 527|Adjust for 527",
    "more": "Each screen uses independent, uniform null p-values. The bars count how many flags appear per screen. All flags here are false. Compare an unadjusted cutoff with a cutoff that shares one error budget across positions.",
    "math": "With m independent tests and cutoff a, the probability of at least one false flag is 1 − (1 − a)ᵐ. Bonferroni uses a = 0.05/m to bound that probability by 5% even under dependence, given valid individual p-values. This can reduce power.",
    "transfer": "This is a hypothetical screen. Real sequence positions can be dependent. This exercise makes no finding about catalase.",
    "inputs": ""
  },
  {
    "id": "decision",
    "label": "Decision",
    "title": "How much evidence is enough?",
    "q": "A batch contains 100 draws with replacement. The source is either fair or 65% red. Only one source in ten is biased. How many reds should trigger review?",
    "buttons": "Score my rule|Find lowest cost|Check on fresh batches",
    "more": "Set the cost of missing a biased source relative to a false alarm. Compare your rule with every threshold from 0 to 101. Zero flags every source. A threshold of 101 never flags one.",
    "math": "Expected cost = (1 − prevalence) × false alarm rate + prevalence × miss cost × miss rate. Power = 1 − miss rate. Exact binomial tails give the rates for each threshold. The graph shows expected cost per batch, with a false alarm worth one cost unit.",
    "transfer": "Report the model assumptions, decision, estimated error rates and one observation that would change your recommendation.",
    "inputs": "<label>Cutoff <input type=\"number\" min=\"0\" max=\"101\" value=\"59\" id=\"cut\"></label> <label>Biased sources <select id=\"base\"><option>1</option><option selected>10</option><option>50</option></select>%</label> <label>Miss cost <select id=\"cost\"><option>1</option><option>5</option><option>10</option><option>20</option></select></label>"
  }
];