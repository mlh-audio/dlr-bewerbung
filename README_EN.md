<p align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/"><img src="docs/bilder/vorschau.jpg" alt="Open the project page" width="900"></a></p>
<h3 align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/">▶ Open the project page: five-minute overview, live map, game in the browser (German)</a></h3>

# Population behaviour in a blackout: from survey to agent-based model

> **All behavioural data in this project are simulated.** This is a learning and demonstration
> project. The numbers show how the method works, not how real people behave. All "true" values
> of the simulation and all scenario values are assumptions. Only the locations (OpenStreetMap, the
> town's list of emergency contact points), the population distribution and household structure of
> Sankt Augustin (Census 2022) and the household sample of the Microcensus 2010 Campus File, from
> which the synthetic population is built, are real. *Version 2, 20 December 2026 (version 1: tag `v1.0`).*

**Project page:** [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) (five-minute overview, live map, game in the browser) · Deutsche Version: [README.md](README.md) · Full report with all figures (German): [report/report.md](projekt/report/report.md)

*Built with AI assistance (Claude Code); research question, design and checking: Marvin Hannas.*

## Motivation

Crises change how people behave, and that behaviour changes the demand on critical
infrastructure: queues at petrol stations, crowded pharmacies, traffic. To assess how well a
region is supplied during a hazard, a demand model needs behaviour as an input, not as an
afterthought.

This project walks through the whole chain on one scenario, a 72-hour large-scale power outage,
combined with a mobile network outage, a cold wave and failing backup power (compound and
cascading events):

1. **Collect** behaviour with an online survey (factorial vignettes, Protection Motivation Theory
   and Protective Action Decision Model scales; set up as a SoSci Survey project) and a serious
   game with a randomised cold wave. A participation code links each person's survey answers to
   their game log.
2. **Analyse** the data with a confirmatory factor analysis, a discrete-time hazard model with a
   random intercept and two multinomial logits, and check with parameter recovery that the method
   finds the true values.
3. **Model** the 56,060 residents of Sankt Augustin as a synthetic population of agents whose
   decision rule *is* the fitted statistical model.
4. **Analyse the system** along four resilience capabilities (monitor, anticipate, respond, learn)
   with a scenario ladder from single stressors to a compound worst case and four levers, and
   **validate** it against preregistered patterns from six documented outages.

I built it as a portfolio project for a research position on surveying and modelling population
behaviour (DLR, Institute for the Protection of Terrestrial Infrastructures). My background is
psychology and statistics (mixed models in R); the project is how I worked on my gaps in
simulation, survey tooling and game development.

## Theoretical framework: PADM with embedded PMT

Two theories share the work (check bibliographic details before publication):

- The **Protective Action Decision Model** (PADM; Lindell & Perry, 2012) describes the **path of
  information**: cues and warnings → reception, attention, comprehension → perceptions of the
  threat, protective actions and stakeholders → information search → decision → behaviour, shaped
  by situational facilitators and impediments.
- **Protection Motivation Theory** (PMT; Rogers, 1975; 1983) supplies the **appraisal** in the
  middle: threat appraisal (severity + vulnerability − rewards of not acting) and coping appraisal
  (response efficacy + self-efficacy − response costs) → adaptive or maladaptive response.

![PADM chain with embedded PMT appraisal](projekt/report/bilder/pmt_padm_kette.png)

*Figure labels are in German.* Every agent runs through this chain every hour. A warning only
arrives through channels the agent has and that still work: when the mobile network fails, the
warning app, cell broadcast and social media drop out, while radio, sirens and neighbours remain.
Every construct can be traced from survey item to variable to model parameter; the full table is
in the report, section 1.2.

**Limitation:** both theories predict intentions better than actual behaviour. **That is why the
project combines survey and serious game:** the vignettes measure intentions, the game measures
decisions, and the model estimates the gap as its own parameter.

**Outlook, not implemented:** threshold models of collective behaviour (Granovetter, 1978) would
give the tipping points a theoretical basis. Research on social identity and collective resilience
(Drury, Cocking & Reicher, 2009) stresses that mass panic is rare in disasters; the model therefore
calls the maladaptive responses *hoarding* and *denial*, not panic, and mutual help would be the
next building block.

## Pipeline

```mermaid
flowchart LR
    subgraph Collect
        S[Online survey, PMT + PADM<br/>survey/ SoSci project]
        G[Serious game<br/>game/ PyGame]
        D[Simulated respondents<br/>01_survey_simulieren.py]
        Z[Synthetic population<br/>Census 2022 + Campus File<br/>bevoelkerung/]
    end
    subgraph Analyse
        A[CFA, hazard model + MNL<br/>+ PADM chain<br/>02_auswertung.py]
        P[(parameter.json)]
        W[Power analysis<br/>06_power_analyse.py]
    end
    subgraph Model
        M[Agent-based model<br/>with PADM chain<br/>abm.py]
    end
    subgraph Results
        K[Capacity, tipping points,<br/>2⁴ compound design<br/>05_kipppunkte.py]
        V[Validation, Morris, Sobol,<br/>pulse test<br/>validierung/]
        R[Dependencies, traffic,<br/>resilience curve<br/>07_abhaengigkeiten.py]
        L[Bayesian situation picture<br/>08_lagebild_bayes.py]
        Q[Bayesian network<br/>10_bayes_netz.py]
        N[Warning reach, responses,<br/>campaign, trust<br/>09_warnung_padm.py]
        B[Browser demo<br/>web/index.html]
        C[Map of Sankt Augustin<br/>st_augustin/]
    end
    S -- participation code --- G
    S --> D
    G --> D
    D --> A --> P --> M
    Z --> M
    M --> K
    M --> V
    M --> R
    M --> L
    M --> Q
    M --> N
    M --> B
    M --> C
    A -.-> W
```

`daten/parameter.json` is the only link between statistics and model. A script
(`survey/codebook_pruefen.py`) checks that every model parameter maps to a survey question.

## Quick start

```bash
git clone https://github.com/mlh-audio/dlr-bewerbung.git
cd dlr-bewerbung/projekt     # all project files live in projekt/
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt   # pinned versions, Python 3.10
./alles_ausfuehren.sh                                 # full run, about 105 minutes
./alles_ausfuehren.sh --schnell                       # fewer runs, reuses an existing population, about 35 minutes
```

**Campus File or substitute seed.** The Microcensus 2010 Campus File may not be redistributed and is
not in the repository. If you download it yourself (research data centres of the German statistical
offices) and place it in `bevoelkerung/rohdaten/campusfile/`, you get the standard population.
Without it, the full run builds a **substitute seed** (constructed household types that cover every
census category), says so clearly at the start and the end, and uses it; results differ by about one
percentage point. If no population exists at all, the run stops instead of silently falling back to
the grid.

| To look at | How |
|---|---|
| Project page with live map of all 192 scenarios and the game in the browser | [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) or open `docs/index.html` |
| Browser demo, version 1 (grid ABM, organised by the four capabilities) | open `web/index.html` |
| Map of Sankt Augustin (animated agents) | open `st_augustin/sankt_augustin_karte.html` |
| Serious game | `.venv/bin/python game/spiel.py` |
| Figures | `ergebnisse/*.png`, `validierung/V*.png`, `st_augustin/ergebnisse/*.png`, `report/bilder/pmt_padm_kette.png` |

Run times are for a Mac with 10 cores (Apple Silicon). Each run writes `ergebnisse/lauf_manifest.json`
(commit, package versions, population and mast source, run time).

Code comments and file names are in German.

## Survey and game

- **Survey.** Six PMT constructs plus fear, three items each; PADM blocks on warning channels,
  attention, comprehension, trust in authorities, fire brigade/THW and media, and information
  search (three items), plus a single item on who is responsible for protection; facilitators and impediments (car, bus, mobility, care duties, electrical medical
  devices). Each respondent rates three of 32 vignette types (warning source × visible
  environmental cues × share of neighbours already out) for five time windows (0–3, 3–12, 12–24,
  24–48, 48–72 h) and states an overall response (adaptive, seek information, wait, hoard, deny).
  A second block crosses mobile network outage × cold wave.
- **Questionnaire as respondents see it** (German): SoSci print view in [survey/fragebogen_sosci.pdf](projekt/survey/fragebogen_sosci.pdf).
- **Participation code.** SoSci shows a 6-character code with a check character at the end
  (any single typo is detected, `game/teilnahmecode.py`). Players enter it in the game;
  `survey/export_sosci.py` brings the SoSci export into the pipeline format, and
  `02_auswertung.py --spiel-logs` merges survey and game by code. Duplicate or invalid codes are not
  matched, missing values are reported. Real answers and logs are in `.gitignore`.

## How the model works

The full model description following the ODD protocol (with ODD+D for decisions and TRACE for
testing) is in [report/odd.md](projekt/report/odd.md) (German). In short:

- **Synthetic population** (`bevoelkerung/`): all 56,060 residents of Sankt Augustin as agents, in
  about 27,800 households on 1,254 populated 100 m cells. Built from households of the German
  Microcensus 2010 Campus File, weighted to the town's Census 2022 tables with Iterative
  Proportional Updating (IPU), in 20 replicates. Attitudes (PMT, trust, warning channels, supplies)
  are hot-decked from simulated respondents with the same age group, children and car status.
  Neighbours are the 8 nearest people outside one's household. Without the Campus File the full
  run builds a substitute seed (results differ by about one percentage point). The situation
  picture (08) and the Bayesian network (10) need thousands of runs and use a 2,500-agent grid.
- **Each hour:** homes cool down and supplies are used → cues (neighbours who went out, shops closed
  because of the outage) → **reception** of the warning via working channels → **attention and
  comprehension** (a property of the person) → **PMT appraisal and response** (re-appraised only on
  triggers) → go out (fitted hazard model for the first trip, later trips only when needed) →
  destination (fitted multinomial logit) → service in **random order** up to capacity and stock →
  households decide whether to leave.
- **Situation from `daten/szenario.json`** (shared by model, game, survey texts, map and web; every
  value with reasoning and source). Baseline R0: a 72 h outage on a January day from 6 am; homes
  cool down; the mobile network drops to about 10 % after a 30-minute battery buffer and comes back
  in steps with generators (70 % after 48 h, as in Berlin 2026); backup power at only 8 % of shops,
  2 % of petrol stations and 5 % of pharmacies, diesel for 20 h; tap water mostly keeps running
  (95 % from 24 h, 85 % from 48 h); cash is scarce; the warning comes after 3 h; the municipal
  emergency contact points ("KAT-Leuchttürme") are staffed from 2 h with 4 people (13 requests per
  hour per 2,500 residents, derived, not calibrated) and are reinforced after the warning.
- **Calibrated** is only the use of the contact points, to Berlin 2025 (about 1 % of those
  affected).
- **Service dependencies** (*inspired by the service dependency models of the DLR project
  PreKris*): `abm.ABHAENGIGKEITEN` records what each service depends on (power, diesel, network,
  staff, stock).

**Scenario ladder** (`daten/szenario.json`):

| Group | ID | Name | What differs from R0 |
|---|---|---|---|
| Reference | R0 | Baseline | see above |
| Stressor | B1 | Cold wave | from 36 h, −8 °C by day, −12 °C at night |
| | B2 | Late warning | warning only after 12 h |
| | B3 | Herd effect | neighbour effect × 2 (rumours, panic buying) |
| | B4 | Contact points with 1 person | staff tied up, no reinforcement |
| Ladder | C1 → C2 → C3 | cold + late warning → + herd effect → worst case (+ 1 person) | |
| Levers (each on R0 and C3) | D1 | Preparedness per BBK | all households with 10 days of food and water, battery radio, cash, first-aid kit, power bank |
| | D2 | Robust mobile network | all masts with 72 h backup power |
| | D3 | Diesel resupply for retail | backup power does not end after 20 h |
| | D4 | Calm population | neighbour effect × 0.5 |
| Appendix | X1 | No official warning | |

**Sliders on R0:** mobile network default `berlin_aggregate` (variant `grossflaechig`, at most
25 %, as worst case); battery radio 25 % of people (one non-representative German survey found
about 22 %; Spain 2025, 50 %, as sensitivity); full BBK preparedness 10 % of households (range
5–20 %, derived from NeuENV 2013 and YouGov 2026, originals to be checked); campaign, trust,
warning mix.

The weights of the hazard, destination and response models and of the PADM chain are
**estimated** (from simulated data). Everything else is an **assumption** with a source; origin and
status are listed in the assumptions register (`report/annahmen_register.md`, German).

**Measurement and recovery.** A CFA of all 13 multi-item scales fits very well (CFI 1.000, RMSEA
0.003, SRMR 0.023; omega 0.68–0.83; HTMT at most 0.65; metric invariance across age groups holds),
which is expected because the data come from a factor model. The simulation puts effects on latent
constructs and deliberately adds misspecification the estimator does not know (acquiescence, a
method factor, person × vignette variance). Still, 94 of 101 true values lie in the 95 % interval
(hazard 26/26, destination 35/35, response 30/36, PADM 3/4). This is **verification** of the
estimator, not **validation** of the model.

## Results along four resilience capabilities

The results are organised by four capabilities, *inspired by the operational resilience
management framework of Lichte, Sill Torres & Engler (2022)*, *Infrastructures* 7(5). I only know
its short description; the mapping of project parts to capabilities is my own. All numbers are
means over 30 runs with the synthetic population, and all are simulated.

### Monitor: what is the situation?

| Scenario | Supply loss (h) | Protection loss (h) | ≥ 12 h without food/water | left the area | contact point tips |
|---|---|---|---|---|---|
| R0 Baseline | 16.6 | 14.0 | 26 % | 22 % | 0 % |
| B1 Cold wave | 16.7 | 22.0 | 26 % | 23 % | 0 % |
| B3 Herd effect | 21.0 | 14.0 | 26 % | 26 % | 0 % |
| B4 Contact points with 1 person | 16.6 | 14.0 | 26 % | 22 % | 100 % |
| C3 Worst case | 20.0 | 21.9 | 26 % | 28 % | 97 % |
| D1 Preparedness per BBK | 1.7 | 12.9 | 0 % | 7 % | 0 % |
| X1 No warning | 14.1 | 14.0 | 28 % | 15 % | 0 % |

*Supply loss* is the area above the curve of the supply level (share of people neither queuing nor
without food or water); *protection loss* is the same for the protection level (no open acute
case, no empty medication, no severe cold).

- **The bottleneck is supply, not the contact point.** About a quarter of people spend at least
  12 hours in a row without food or water in the baseline, because hardly any shop has backup
  power. Shops, petrol stations and pharmacies are overloaded in every scenario.
- **The performance measure shapes the verdict:** the service level (infrastructure view) loses
  about 62 hours in R0, the supply level (population view) about 17. Compare Halekotte, Mentges &
  Lichte (2024) on the gap between resilience understanding and measurement (title only known).
- **Cold hits protection** (+8 h), not supply.
- **Warning:** by hour 24 it reaches 95 % and is understood by 44 %. Because the network is already
  down, it first arrives via siren, neighbours and battery radio. Without a warning (X1) supply
  loss is smaller, because warned people go out earlier and empty the few open shops sooner.
- **Traffic:** about 115,000 car trips in 72 h, much of it search traffic
  (`ergebnisse/verkehrsnachfrage.csv` as an interface to a travel demand model).
- **Map** (`st_augustin/`): the same model, with demand assigned to the 78 real locations over the
  street network; contact points only tip with one staff member.

### Anticipate: where are the limits?

- **Capacity need instead of calibration:** in the baseline about **2 staff** per contact point
  keep the risk of tipping at or below 10 %; 4 are planned. With a robust network or full preparedness it takes 3,
  because more people learn where the contact points are. Better information raises demand.
- **No tipping point:** across the social influence factor (0–3) there is no threshold, and in a
  pulse test the contact point recovers right after an outage (no hysteresis). The system is
  monostable with an overload threshold.
- **Compound events:** in a full 2⁴ design the compound excess is **slightly negative** (supply loss
  −0.80 h [−1.00; −0.59]): the stressors overlap instead of amplifying each other. The herd effect
  drives supply, the cold drives protection. This holds for the couplings that are modelled.

### Respond: what helps?

| Lever | Supply loss on R0 | on C3 |
|---|---|---|
| D1 Preparedness per BBK | −14.8 h | −15.3 h |
| D2 Robust mobile network | ≈ 0 | ≈ 0 |
| D3 Diesel resupply for retail | −0.6 h | −0.6 h |
| D4 Calm population | −2.0 h | −5.2 h |
| *Campaign (coping +0.5 SD, supplies +2 days)* | *−9.6 h* | |

- **Household preparedness is by far the strongest lever.** **Calm behaviour matters more under
  stress** (2.6 times stronger in the worst case).
- **Dose–response:** the share without food or water for 12 hours falls almost linearly with the
  share of prepared households, from 29 % (none) via 26 % (status quo, 10 %) to 0 (all). **It only
  drops below 5 % from about 80 %.**
- **Backup power:** with unlimited diesel, full backup power cuts supply loss to about 3 hours; if
  diesel lasts only 20 hours, more backup power hardly helps.
- **Trust** strongly affects comprehension of the warning (14 % to 72 %), hardly supply.

### Learn: how does the model improve?

- **Study planning (`06`):** recommendation **N ≈ 1,000 with 3 vignettes**; the bottleneck is the
  format effect of the game (about 400 respondents, about 1,600 if effects are half as large).
- **Bayesian update of the situation picture (`08`)**, *a simplified idea inspired by ERIMap*
  (Schneider, Halekotte, Comes, Lichte & Fiedrich, 2025; title and abstract only): from hourly,
  noisy reports it estimates social contagion and predicts a critical supply situation. 90 %
  intervals cover the truth in 89–97 % of cases, Brier skill 0.79; if the model is deliberately
  wrong, coverage drops to 62–85 %.
- **Bayesian network (`10`)**, also only *inspired by ERIMap*: predicts a supply gap well (Brier
  skill 0.85), but worse than a direct lookup table (0.91). Backwards it recognises missing backup
  power and missing preparedness, not cold or water. **Which observations a situation picture needs
  depends on which cause one wants to detect.**
- **Validation (`validierung/`, [report](projekt/report/validierung.md), German):** ten preregistered
  patterns from Berlin 2025, Berlin-Köpenick 2019, Texas 2021, Spain 2025, the German warning day
  2024 and Münsterland 2005. **No pattern is red**; the yellow ones show that the model informs too
  fast and, even after calibration, sends about three times as many people to the contact point as
  in Berlin. Morris and Sobol analyses: supply depends mainly on shop capacity, social influence
  and preparedness.

## Version 2: who bears a cascade of crises?

*As of 20 December 2026, branch `v2`. Version 1 is frozen as tag `v1.0`; with version 1 settings
the model still reproduces it bit for bit. Details (German): report, section 10.*

Version 2 asks not only how the town fares but **who** is hit. The main group is people aged 75+
living alone in a private home (G1, 5 % of the population). New in the model:
- care needs from the national care statistics;
- a social network of building, family, acquaintances, home-care services and digital groups, with
  neighbourhood help and check-ins on older people;
- ambulance and fire service as staff pools, care homes, hospitals and dialysis;
- winter couplings (batteries, masts, emergencies, frozen pipes);
- 22 masts from the public count of the federal EMF database.

**Preregistered experiment (design A,** [OSF part 1](https://osf.io/kb58w/), [part 2](https://osf.io/b6zva/)**):**
cold × late warning × herding × weak neighbourhood help × mobile network × water outage × winter
couplings, 192 cells × 30 paired runs. Raw runs were sealed until the analysis rules were registered.

| Hypothesis | Measure | G1 vs. middle | Smallest relevant effect | Decision |
|---|---|---|---|---|
| H-A1 | share with ≥ 12 h of ≥ 2 deprivations | +0.09 pp [−0.58; +0.80] | 2.0 pp | refuted |
| H-A2 | deprivation person-hours | +0.81 h [+0.30; +1.34] | 4.61 h | refuted |

- **No disproportionate compound effect** for people 75+ living alone, nor for people with care
  needs, without a car or with a small child.
- **G1 is still harder hit** (all stressors: 15.4 % severely deprived vs. 11.1 % in the middle).
  This comes from the single effects, above all the cold, not from an amplification.
- Whether the compound effect is super- or sub-additive depends on the measure: in Y1 it is about
  20 % super-additive for the town (cold × water), in Y2 sub-additive because late warning and
  herding act through the same channel (exploratory).
- The social network protects mainly G1 (without it +7.2 deprivation hours). The rates of help and
  check-ins are assumptions; design S is to vary them.

**Module B: herd protection through preparedness** ([addendum 2b](https://osf.io/9xpf7/), 5,490 runs).
If 80 % instead of 10 % of the other households prepare as the federal office BBK recommends,
people aged 75+ living alone who do **not** prepare themselves have **5.4 fewer deprivation hours**
[−5.6; −5.2], against a smallest relevant effect of 2.85 h: **confirmed**.
- The protection works almost entirely through supplies, because prepared households relieve shops
  and distribution points. Information alone adds almost nothing.
- There is no threshold; every percentage point helps. With all stressors on, the protection is
  about half as large.
- Where the prepared households live hardly matters, and nobody is crowded out.
- People without a car are protected too. For people with care needs the protection is below the
  smallest relevant effect; for families with a small child it is unclear.
- How much prepared households really relieve shops is a model assumption.

Documentation: [ODD+D with TRACE](projekt/report/odd.md), [STRESS-ABS](projekt/report/stress.md) for the
simulation experiments, [CHERRIES](projekt/report/cherries.md) for the planned survey,
[assumptions register V2](projekt/report/annahmen_register_v2.md) (all German).

## Limitations

The full list is in the report (sections 10.6 and 11); the origin and status of every number is in the
assumptions register.

- **All behavioural data are simulated.** Validation shows plausibility, not correctness.
- PMT and PADM predict intentions better than behaviour; the game is not real behaviour either.
- Population: seed from 2010; attitudes via hot-deck; resident population only, no commuters.
- Calibrated to Berlin in September, transferred to a mid-sized town in January.
- Many infrastructure and behavioural values are assumed, not measured.
- No tipping point and a slightly negative compound effect (version 1) hold only for the modelled
  couplings. Version 2 couples cold to batteries, masts, emergencies and pipes.
- Service in random order rather than first come, first served; no traffic jams, travel times or
  ATMs with capacity; agents do not learn.
- Situation picture and Bayesian network use the grid; the same model generates and estimates
  the data.
- Survey and game items are not validated.
- Not covered: household electricity demand, separate crises with recovery in between. Results by
  group and mutual help exist since version 2; the help rates are assumptions.
- Version 2: information spreads too fast, frozen pipes are an upper bound, the ambulance service
  is never scarce in design A, horizon 72 h; main results only with the Campus File.

## Data and licences

- OpenStreetMap data © OpenStreetMap contributors, ODbL 1.0.
- Census 2022 population grid and municipal tables: Statistisches Bundesamt (Destatis). Licence
  terms are to be checked before publication (see `st_augustin/README.md`).
- Microcensus 2010 Campus File: research data centres of the statistical offices of the Federation
  and the Länder. The microdata and the replicates built from them are not published.
