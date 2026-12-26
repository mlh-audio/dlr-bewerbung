<p align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/"><img src="docs/bilder/vorschau.jpg" alt="Open the project page" width="900"></a></p>
<h3 align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/">▶ Open the project page: five-minute overview, live map, game in the browser (German)</a></h3>

# Population behaviour in a multi-day winter blackout

> **All behavioural data in this project are simulated.** Real are the locations (OpenStreetMap),
> the mobile network sites (EMF database of the Federal Network Agency, per 1-km cell), the
> population distribution and household structure of Sankt Augustin (Census 2022) and the
> household sample of the Microcensus 2010 Campus File from which the synthetic population is built.

An independent project that runs through the whole chain from data collection to simulation once:
an **online survey** and a **serious game** collect behaviour, a **statistical analysis** turns it
into parameters, and an **agent-based model** (ABM) plays a 72-hour power outage in January for
all **56,060 residents of Sankt Augustin**, as a synthetic population with a social network. The
theoretical basis is *Protection Motivation Theory* (PMT), embedded in the *Protective Action
Decision Model* (PADM).

The simulation study asks **whom** several simultaneous disruptions hit. Questions, groups, measures and
hypotheses were registered on OSF **before** the main runs, smallest effects of interest and the analysis
script **before the sealed raw runs were opened**
([part 1](https://osf.io/kb58w/), [part 2](https://osf.io/b6zva/), [addendum 2b](https://osf.io/9xpf7/));
the raw runs stayed sealed until then and are in the repository with checksums.

**Project page:** [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) · Deutsche Version: [README.md](README.md)

*Built with AI assistance (Claude Code); research question, design and checking: Marvin Hannas.*

```
 COLLECT                          ANALYSE                           MODEL                              CHECK
 survey/ (SoSci, PMT + PADM) ┐                                                                          validierung/
 game/ (serious game)        ├─► 02_auswertung.py ─► daten/parameter.json ─► abm.py ─────────────────►  preregistered designs,
   └ linked by code          ┘   CFA, hazard model,     (the only bridge)     ▲  PADM chain, network,   patterns from real outages,
                                 MNL, PADM chain                              │  responders, KRITIS     sensitivity
 bevoelkerung/: Census 2022 + Campus File ─► synthetic population + social network ┘
 st_augustin/: OpenStreetMap, road network, masts ─► map · docs/: project page with live map
```

File and folder names are German; all project files are in [`projekt/`](projekt/).

## Results

Groups: **G1** people aged 75+ living alone in a private home (2,825 people, 5.0 %, main group),
**G2** people in need of care, **G3** people without a car, **G4** households with a child under 6;
"middle" = in none of these groups. Measures: **Y1** share with at least 12 h in a row with at
least two deprivations, **Y2** deprivation person-hours.

**Question 1 – Do the disruptions amplify each other across the town?** (descriptive, not
preregistered; from the same sealed Design A runs)

- **Yes, about 20 % more than the sum:** all six stressors together raise Y1 by +9.3 pp, while the
  single effects add up to only +7.7 pp. Just over half of the excess comes from cold × water
  outage (+0.8 pp); the water outage alone adds only +0.36 pp. Part of the excess may stem from the
  measure, which requires two deprivations at once.
- On Y2 the cascade is slightly subadditive (−1.5 h), mostly late warning × herd behaviour (−1.3 h,
  via supply). Why was not examined.
- Because the question arose during the analysis, there is no "confirmed" here; it should be
  re-tested in a preregistered study.

**Question 2 – Do several disruptions at once hit the vulnerable disproportionately?** (preregistered; Design A: cold
wave at 3 levels × late warning × herd behaviour × weak neighbourly help × large-scale mobile
outage × water outage × winter couplings = 192 cells × 30 paired runs = 5,760 runs)

| Hypothesis | Measure | Compound excess G1 vs middle | 98.75 % interval | Smallest effect of interest | Decision |
|---|---|---|---|---|---|
| H-A1 | Y1 | +0.09 pp | [−0.58; +0.80] | 2.0 pp | rejected |
| H-A2 | Y2 | +0.81 h | [+0.30; +1.34] | 4.61 h | rejected |

- **No disproportionate compound effect** for older people, also not for G2, G3 and G4 (Holm).
- **G1 is still more burdened:** when all stressors coincide, 15.4 % of G1 are in severe
  multiple hardship, 11.1 % in the middle. Of the gap (4.3 pp), 1.8 pp already exist in the baseline
  and 1.9 pp come from the cold, not from an amplification. G4 (child under 6) is even below the
  middle at 8.9 %.
- The social network protects G1 above all (without network +7.2 deprivation hours), mainly
  through check-ins on older people. The rates of help and check-ins are assumptions.

**Question 3 – Does other people's preparedness also protect people aged 75+ living alone?**
(Module B: share of the other households prepared according to the BBK guide 0–100 % in 21 steps,
183 cells × 30 runs = 5,490 runs)

- **Confirmed (H-B1):** if 80 instead of 10 % of the other households are prepared, people aged 75+
  living alone who are **not** prepared themselves have **5.4 fewer deprivation hours**
  [−5.6; −5.2] (smallest effect of interest 2.85 h), just under a fifth of their baseline. This holds in the
  baseline; with all stressors it is −2.7 h, just below the smallest effect of interest. Also confirmed
  for G3 (no car, −3.2 h); G2 falls short (−2.6 h), G4 is inconclusive (−2.9 h).
- The protection comes almost entirely from supplies (alone −5.1 h); information alone does almost nothing.
  About half works by relieving shops, distribution points and emergency contact points (−2.7 h). A good
  third (−1.9 h) remains even without the three named pathways (relief, help, information) and is not
  broken down further.
- No visible threshold, the protection grows almost evenly; it reaches the smallest effect of interest
  from about 55 % preparedness of the others. Under all stressors combined the
  protection is about half as large. Where the prepared households live hardly matters, and nobody
  is crowded out.

**What follows** (under the model assumptions):
1. Do not plan for disruptions one at a time: looking at them singly underestimates how many people
   fall into severe multiple hardship; warmth and drinking water belong in one joint plan.
2. Support older people early: they are more burdened even without further disruption and the cold
   widens the gap; the social network protects them markedly.
3. Preparedness also benefits others: supplies relieve shops and distribution points and so also
   protect those who cannot prepare themselves.

**Impact chains and Bayesian network** (exploratory, not preregistered; `10_bayes_netz.py`): in the model
the outage acts through chains (power → technology → information → behaviour → shops, emergency contact point, ambulance
service → consequences). All 19 chains were checked link by link before the main run
([report/ketten_pruefung_v2.md](projekt/report/ketten_pruefung_v2.md), German). A Bayesian network learned
from the 5,760 sealed Design A runs summarises these chains (26 edges):

- What drives shortage (variance of shortage hours across the 192 cells): cold wave 44 %, late warning 38 %,
  herd behaviour 16 %; water, mobile network, weak help (budget halved) and winter couplings together just over 2 %,
  interplay below 1 %. Effects roughly add up. Each acts on its own path: cold via warmth, late warning via missing
  information (information deprivation 3.1 → 9.9 h, supply even −0.4 h), herd behaviour via longer queues (without
  supply 16.6 → 21.7 h per person). Shops are already overloaded in every baseline run; the share ≥ 12 h without
  supply is 27–33 % in all cells. More shop capacity has not been tested.
- Predicting shortage hours from the scenario: Brier skill score 0.95, 0.85 for unseen combinations;
  a hand-drawn network reaches 0.65.
- Inferring the cause from situation reports: herd behaviour 0.97, late warning 0.77, mobile network 0.60,
  cold only 0.19.
- A plain logistic regression predicts as well (0.96 / 0.94), consistent with "nearly additive". The
  network's value lies in the visible pathways and the backward inference, not in better prediction.
- Situation picture (`08_lagebild_bayes.py`): an hourly Bayesian update from queue reports narrows down social
  influence after 12 h; forecast "more than half unsupplied within 12 h" 0.85 [0.79; 0.91]. Coverage of the 90 %
  intervals 88 % (slightly below target); with wrong shop capacity only 52 %, forecast still 0.70.
- The network is blind to weak neighbourly help and winter couplings (no trace in situation reports). Module B
  in the network: with all stressors G1 averages over 44 deprivation hours in 99 % of runs, with 80–100 % of others
  prepared in 7 % of runs (a share of runs, not a personal risk; the mean falls by 2.7 h).
- The tipping points (next block) come directly from model runs; the network is their compact, testable
  summary.

**Tipping points and thresholds** (exploratory, not preregistered; `13_v2_kipppunkte.py`, 20 runs per step):
- No tipping point: varying the social influence from 0 to 3 times its estimate raises the
  deprivation hours almost linearly (city 16.8 → 28.5 h), without a jump.
- The ambulance service has an overload threshold (1 h limit set by us, waiting time rises smoothly): without reinforcement the mean waiting time
  falls below 1 h from 4 ambulances (0.96 h); with 3 it is 4.0 h, with 2 it is 7.8 h. The baseline
  (4 by day, 3 at night, 2 more from hour 6) lies above the threshold.
- The emergency contact point has reserve: overloaded only below about 45 % of its capacity
  (all stressors except herd behaviour: 35 %).
- No full recovery within 72 h: supply falls to 45 % of the population at its lowest point, to 26 % with all
  stressors. With all stressors the share protected (warmth, medication,
  emergency help; protected = at least 12 °C) falls to 17 % by hour 72. Expected, since power does
  not return in the scenario.

**Validation against real outages** (patterns from Köpenick 2019, Texas 2021, Spain 2025, Münsterland 2005,
warning day 2024; nine frozen in advance, M11 Berlin 2026 was added later when its model value was already known;
M1 Berlin 2025 for calibration only; not calibrated): 4 patterns green (2 of them
weak tests), 4 yellow, 2 red. Red: departures during frost too low (4.9 % instead of 18 %) and
the warning spreads too fast (93 % instead of 50 % after 5 h). The two errors point in different
directions: a warning that is too fast tends to understate the lack of information, too few
departures tend to overstate the shortage in the city.
The cause of M10 is the social network (`14_v2_warnung.py`): without passing the warning on to
other households in the same building it would be 80 %, without all network paths 62 % (green).
Nothing was tuned.

**Sensitivity, pulse test, levers** (validation report parts 4b, 7, 8):
- Morris over 24 assumptions, Sobol for the five strongest: among these 24, deprivation hours depend almost only on
  the share of households prepared according to the BBK guide and the rate of neighbourly help, for
  people aged 75+ also on check-in visits. Not among the 24: shop capacity, shops' backup power, social influence,
  warning time. The model is almost additive. **Limitation:** exactly these
  two assumptions have the weakest empirical support; survey data should sharpen them first.
- Pulse test (emergency contact point down for 6 h, 200 runs): no hysteresis, the queue is gone 1 h later.
- Levers: BBK preparedness for everyone (including G1 themselves) saves people aged 75+ living alone 21.6 deprivation hours
  (middle group 15.6). Without the social network they have 7.4 h more, people needing care 4.3 h, people without a car 3.6 h,
  the middle group 0.6 h.

All numbers (German): [validation report](projekt/report/validierung.md), [report, section 10](projekt/report/report.md).
Documentation following standards: [ODD+D with TRACE](projekt/report/odd.md),
[STRESS-ABS](projekt/report/stress.md), [CHERRIES](projekt/report/cherries.md) (planned survey),
[assumption register](projekt/report/annahmen_register_v2.md).

## Quick start

```bash
git clone https://github.com/mlh-audio/dlr-bewerbung.git
cd dlr-bewerbung/projekt                             # all project files are in projekt/
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt  # pinned versions (Python 3.10)
./alles_ausfuehren.sh                                # version 2, complete
./alles_ausfuehren.sh --schnell                      # smoke test with few runs
./alles_ausfuehren.sh --hauptlaeufe                  # also recompute the sealed runs
```

The full run computes version 2: survey and analysis, population, analysis of Design A and
Module B, knockouts, tipping points and resilience curve, Bayesian network, patterns M1–M11, pulse
test, Morris and Sobol, power, map. Design A and Module B are analysed from the committed, sealed
raw runs; the analysis scripts check their checksums first. With `--hauptlaeufe` the run also
recomputes these runs (several hours) and compares them bit for bit with the seal. Bit-for-bit
equality can only be expected on the same type of machine (the seal was made on an Apple M chip);
on Linux/x86 the results differ slightly (shortage hours by about 0.1 h). At the end it
writes `ergebnisse/lauf_manifest.json` (commit, package versions, population and mast source, run
time; the committed manifest is still from a quick run of version 1 on 18 Dec 2026) and checks with `report/skripte/website_zahlen.py` that the project page shows the same numbers.

**Campus File or substitute seed.** The Microcensus 2010 Campus File may not be redistributed and
is therefore not in the repository. If you download it yourself (research data centres of the
statistical offices) and place it in `bevoelkerung/rohdaten/campusfile/`, you get the standard
population. Without the file the full run builds a **substitute seed** and says so clearly at the
start and the end; the groups are then composed differently, and re-runs only check the logic.

| To look at | How |
|---|---|
| Project page with live map of all 192 scenarios and the game in the browser | [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) or double-click `docs/index.html` |
| Serious game (desktop) | `.venv/bin/python game/spiel.py` |
| Figures of the study | `projekt/report/bilder/`, `projekt/validierung/designA/`, `projekt/validierung/modulB/` |

## Theoretical framework: PADM with embedded PMT

Two theories share the work:

- The **Protective Action Decision Model** (PADM; Lindell & Perry, 2012) describes the **path of
  information**: cues and warnings → reception, attention, comprehension → perceptions of the
  threat, protective actions and stakeholders → information search → decision → behaviour, shaped
  by situational facilitators and impediments.
- **Protection Motivation Theory** (PMT; Rogers, 1975; 1983) supplies the **appraisal** in the
  middle: threat appraisal (severity + vulnerability − rewards of not acting) and coping appraisal
  (response efficacy + self-efficacy − response costs) → adaptive or maladaptive response.

![PADM chain with embedded PMT appraisal](projekt/report/bilder/pmt_padm_kette.png)

*Figure labels are in German.* Every construct can be traced from survey item to variable to
model parameter; the full table is in the
[report, section 1.2](projekt/report/report.md#12-vom-konstrukt-zum-modellparameter).

**Limitation:** both theories predict intentions better than actual behaviour. **That is why the
project combines survey and serious game:** the vignettes measure intentions, the game measures
decisions, and the model estimates the gap as its own parameter. Further limitations (additive
indices, PADM as a framework rather than a computational model, short scales, hazard model only for
the first departure) are in the report, section 1.3.

## Collect

**Online survey (`survey/`).** The questionnaire is set up as a SoSci Survey project (project ID
573432; import file `survey/sosci_projekt.xml`, checked against the SoSci API with
`survey/sosci_hochladen.py pruefen`). The print view from SoSci is
[survey/fragebogen_sosci.pdf](projekt/survey/fragebogen_sosci.pdf) (German). It collects
characteristics (age, children, car, bus, mobility, care, supplies, experience, medication, medical
devices, heating without power), the six PMT constructs and fear with three items each, the PADM
blocks (warning channels, attention, comprehension, trust in authorities, fire service/THW and
media, information search) and then factorial vignettes: a weekday in January, power fails at 7 am
across the region, with varying warning source, environmental cues and neighbours already leaving.
For five time windows (0–3, 3–12, 12–24, 24–48, 48–72 h) respondents say whether they would leave
their home and where they would go first, and finally how they would react overall.

Each person gets three of 32 vignette types (warning source × environmental cue × neighbours).
Because the factors are combined at random, their effects can be separated. A second vignette
block varies *mobile network yes/no × cold wave yes/no* to replace the assumptions for compound
events with data. The codebook maps every question to a model parameter.

**Origin and testing of the items.** There is no standard scale for PMT and PADM in a power
outage. As is common in this field, the items for these constructs are therefore written for this
study and closely follow the constructs of the theories. Established building blocks are adopted or
adapted: the short scales OSSS-3 (social support) and LSNS-6 (social network) in working
translation, the preparedness list after the BBK checklist, demographics following the German
Demographic Standards, and seriousness and attention checks. The measurement model is tested
psychometrically: CFA (maximum likelihood), reliability (ω), approximate metric invariance across
two age groups and parameter recovery; ordinal estimation (WLSMV) is prepared but not yet run ([methods](projekt/survey/methodik_grundlagen.md),
[measurement model](projekt/survey/messmodell_plan.md), German). These tests run on simulated
answers and show that the design and the analysis work. Whether the items measure what they should
in real respondents is what the pretest (cognitive interviews, item pretest with 100–150 people)
will show.

**Serious game (`game/`).** The player lives through the outage hour by hour and decides each
round: wait, shop, refuel, pharmacy/doctor, emergency contact point or leave the area. Warning
time, neighbours' pace and a cold wave from hour 36 (for half of the players, announced on the
radio as "severe frost down to −12 °C"; the home cools twice as fast) are randomised per person.
The game items are written for this study and not yet tested with real players.

**Survey and game linked by a participation code.** SoSci shows a 6-character code with a check
digit at the end (e.g. `K7M2Q7`; every single typo is detected, `game/teilnahmecode.py`). The player
enters it in the game, which stores it with every session; `02_auswertung.py --spiel-logs` merges
both by the code. Real answers and logs are in `.gitignore`.

**Simulated data (`01_survey_simulieren.py`).** As long as there are no real data, this script
generates 800 respondents from fixed "true" parameters with justified correlations between the
constructs. Effects sit on latent constructs and items come from a factor model; disturbances the
estimation model does not know (acquiescence, a method factor, variation per person and vignette)
are built in on purpose. In the game the simulated people act earlier than they state in the
survey: the **intention–behaviour gap**.

## Analyse (`02_auswertung.py`)

1. **Measurement model:** confirmatory factor analysis of all 13 multi-item scales (`semopy`):
   CFI 1.000, RMSEA 0.003, SRMR 0.023; omega 0.68–0.83; HTMT at most 0.65; metric invariance by
   age (under 60 / 60+), tested by an approximation, shows no problem. The good fit is expected because the data come from a factor model.
2. **When does someone leave?** A discrete-time hazard model with cloglog link and random
   intercept. `exp(xβ + u)` is a **rate per hour** that the ABM uses directly; the random-intercept
   SD captures how differently people behave; the **game** coefficient measures the format effect
   (game vs survey).
3. **Where to?** Multinomial logit over five destinations: shop, refuel (only with a car),
   pharmacy/doctor, emergency contact point and leave the area; standard errors clustered by person.
4. **How overall?** Multinomial logit over the response (adaptive, seek information, wait,
   maladaptive) with threat, coping, their interaction, fear, trust, responsibility and information
   search.
5. **PADM chain:** shares of warning channels and information sources, attention and comprehension
   depending on trust in authorities.
6. **Parameter recovery:** 94 of 101 true values lie in the 95 % interval (93 %) despite the
   built-in disturbances. This is a **verification** of the estimator, not a **validation** of the
   model.

Result: `daten/parameter.json`, the only connection between statistics and model.

## Model (`abm.py`)

The full description following ODD+D with TRACE is in [report/odd.md](projekt/report/odd.md) (German). In short:

- **Synthetic population** (`bevoelkerung/`): 56,060 people in about 27,800 households on 1,254
  inhabited 100-m cells, households from the Microcensus 2010 Campus File weighted to the town's
  Census 2022 tables by Iterative Proportional Updating (IPU), in 20 replicates; need for care from
  the 2025 care statistics. Attitudes (PMT, trust, warning channels, supplies) come by hot-deck from
  simulated respondents.
- **Social network:** household and neighbourhood, family, acquaintances, care services and
  digital groups. Herd behaviour as complex contagion (only from two contacts), neighbourly help
  with a budget, check-ins on people aged 75+ living alone, care services with triage.
- **Responders and critical infrastructure:** ambulance pool with travel times to hospitals
  outside town, fire service as a shared staff pool with priority, children's hospital, dialysis,
  four care homes without own backup power, emergency contact points ("Leuchttürme").
- **Infrastructure:** 22 mobile masts from the EMF database per 1-km cell with redundancy, backup
  power and diesel in shops, petrol stations and pharmacies, cash, tap water. Winter couplings
  (switch): batteries and mast batteries weaker in frost, more emergencies, pipes freeze.
- **Each hour:** cooling and consumption → cues → reception of the warning through working
  channels → attention and comprehension → PMT appraisal and response → departure (estimated hazard
  model) → destination (estimated multinomial logit) → service up to capacity and stock → help in
  the network → household departure.
- **Situation from `daten/szenario.json`**, shared by model, game, survey texts and map; every
  value with justification and source. Base scenario: 72 h outage on a January day, official
  warning after 3 h. Only the use of emergency contact points is calibrated (Berlin 2025).

The weights of hazard, destination and response choice and of the PADM chain are **estimated**
(from simulated data). Everything else is a **set assumption** with source and range in the
[assumption register](projekt/report/annahmen_register_v2.md).

## What is where

All paths are relative to [`projekt/`](projekt/); the project page is in [`docs/`](docs/).

| Folder / file | Content |
|---|---|
| `survey/` | SoSci Survey questionnaire (project 573432): PMT and PADM scales, factorial vignettes, module on social network and help; codebook, generator, XML, print view as PDF, measurement model |
| `game/` | Serious game "72 hours without power" with participation code; the browser version is in `docs/spiel/` |
| `01_survey_simulieren.py`, `02_auswertung.py`, `skalen.py`, `hazard_modell.py` | simulated respondents and game logs; CFA, omega, measurement invariance, hazard model, destination and response logit, PADM chain, parameter recovery |
| `bevoelkerung/` | synthetic population: fetching the census, seed, IPU, validation against the census, need for care, social network, masts |
| `abm.py` | the model |
| `03_` to `15_…py` | supporting analyses: power analysis for the real study, Bayesian network, group comparison, knockouts (`12_`), tipping points and resilience curve (`13_`), warning chain (`14_`), counter-calculation of household purchases (`15_`); `03_`, `05_`, `07_`–`09_` are version 1 analyses (`--mit-v1`) |
| `validierung/` | preregistrations (Markdown, PDF, checksums), pre-check, Design A main run, Module B, analysis, pattern validation, sensitivity; sealed raw runs (`*.csv.gz`) |
| `st_augustin/` | geodata (OpenStreetMap, road network, critical infrastructure), spatial simulation, map, web export of the live map |
| `daten/` | `szenario.json` (all assumptions with source), `parameter.json` (estimated weights), simulated survey and game data |
| `ergebnisse/` | tables and figures of the supporting analyses, run manifest |
| `report/` | report, ODD+D with TRACE, STRESS-ABS, CHERRIES, validation report, assumption register, background papers, internal review reports |
| `web/` | older browser demo of model version 1 (simplified grid); the results above come from version 2 |
| `kontext/` | evidence on real power outages, mobile sites per 1-km cell |
| `tests/` | equality test of the model |

## Limitations

- **All behavioural data are simulated.** The validation shows plausibility, not correctness.
- All statements hold **under the model assumptions.** Groups differ only through named mechanisms
  (cooling, car, radio, network, mobility, care). A missing compound effect can also mean that a
  real amplification path is missing from the model.
- PMT and PADM predict intentions better than behaviour; the game is not real behaviour either.
  Survey and game have so far been tested psychometrically only on simulated data; the
  empirical test (pretest, real data collection) is still to come.
- The information chain is too fast, departures during frost too low (patterns M10, M3 red).
- A purchase supplies only the person who shops, not the household. A counter-calculation with shared
  purchases (`15_v2_haushaltsvorrat.py`, 30 runs, exploratory) lowers severe multiple deprivation with
  all stressors from 11.3 to 8.6 % in the city, but only from 15.5 to 14.9 % for people aged 75+ living
  alone. The model thus tends to overstate the shortage in larger households.
- Rates of neighbourly help, check-ins and isolation are assumptions; pipe freezing is an upper
  bound; the protective effect of preparedness depends on the assumption that prepared households
  relieve shops and distribution points.
- Ambulances never become scarce in Design A. Horizon 72 h (Berlin 2026 lasted about 104 h).
  Death and lasting harm are not modelled.
- Population: seed from 2010, attitudes by hot-deck, resident population only, no commuters. The
  main results hold only with the Campus File seed.
- Planned, not yet run: Design C (scenario discovery) and the sensitivity to the share of isolated
  households.

## Sources

- Theory: Rogers (1975; 1983) and Floyd, Prentice-Dunn & Rogers (2000) on Protection Motivation
  Theory; Lindell & Perry (2012) on the Protective Action Decision Model; Granovetter (1978) on
  threshold models; Drury, Cocking & Reicher (2009) on solidarity in emergencies. Full references in
  the report.
- Methods: Grimm et al. (2020), Müller et al. (2013) and Grimm et al. (2014) on ODD, ODD+D and
  TRACE; Morris (1991); Saltelli et al. (2010); Scheffer et al. (2009); Huff (1963/1964); Wood (2010).
- Scenario values (details and checking status in `daten/szenario.json`): TAB report Petermann et
  al. (2011), BT-Drs. 17/5672; BBK guide; reports and expert commission on the Berlin power outage
  of January 2026; Berlin-Treptow-Köpenick 2025; NeuENV 2013 after BT-Drs. 20/3009; YouGov/dpa 2026.
- Related work at DLR (only from short descriptions and abstracts, hence "inspired by"): DLR
  project PreKris; Lichte, Sill Torres & Engler (2022), *Infrastructures* 7(5); Halekotte, Mentges &
  Lichte (2024); Schneider, Halekotte, Comes, Lichte & Fiedrich (2025), ERIMap.
- Data: © OpenStreetMap contributors (ODbL 1.0); Statistisches Bundesamt, Census 2022; Microcensus
  2010 Campus File (research data centres of the statistical offices; microdata and replicates are
  not published).
