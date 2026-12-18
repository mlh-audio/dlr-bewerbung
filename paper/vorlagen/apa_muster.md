---
# Metadaten: KEIN "title:" setzen, sonst baut pandoc eine eigene Titelzeile.
# Die Titelseite wird unten von Hand gesetzt (APA-Reihenfolge, Leitfaden 2.3).
lang: en-US
bibliography: muster_literatur.yaml
csl: apa.csl
link-citations: false
suppress-bibliography: false
---

<!--
  MUSTER-PAPER nach APA 7 (Professional Paper). Bauen mit:
    paper/vorlagen/muster_bauen.sh
  Alle Inhalte sind Platzhalter mit SIMULIERTEN Werten.
-->

::: {custom-style="Title"}
Tipping Points in Population Behavior During a 72-Hour Blackout: An Agent-Based Model Informed by Survey Data
:::

::: {custom-style="Centered"}
\
:::

::: {custom-style="Centered"}
Marvin Hannas^1^
:::

::: {custom-style="Centered"}
^1^Department of Psychology, Example University
:::

::: {custom-style="Centered"}
\
:::

::: {custom-style="Centered Bold"}
Author Note
:::

Marvin Hannas <https://orcid.org/0000-0000-0000-0000>

All data reported in this paper are simulated. Code and data are available at <https://example.org/repo>. We have no known conflict of interest to disclose.

Correspondence concerning this article should be addressed to Marvin Hannas, Department of Psychology, Example University, Example Street 1, 12345 Example City, Germany. Email: name@example.org

::: {custom-style="Abstract Title"}
Abstract
:::

::: {custom-style="Abstract"}
The abstract is one paragraph without indentation, usually 150–250 words. It states the problem, the method, the main results with effect sizes and intervals, and the conclusion. Abbreviations used in the abstract are defined here and again in the text.
:::

::: {custom-style="Keywords"}
*Keywords:* agent-based model, protection motivation theory, power outage, tipping point, discrete-time hazard model
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Centered Bold"}
Tipping Points in Population Behavior During a 72-Hour Blackout: An Agent-Based Model Informed by Survey Data
:::

The introduction has no heading. Protection motivation theory [PMT\; @rogers1975; @rogers1983] explains protective behavior by threat and coping appraisal. A parenthetical citation with two authors uses an ampersand [@lindell2012], a narrative citation uses "and": @lindell2012 described the protective action decision model. Works with three or more authors are shortened to "et al." from the first citation [@appelbaum2018; @grimm2020]. A group author is spelled out in full: @apa2020. A specific page is cited like this [@lindell2012, p. 618].

A quotation of 40 words or more is set as a block quotation without quotation marks, indented 0.5 in, with the citation after the final punctuation:

> This is a placeholder block quotation. It is longer than forty words so that it must be formatted as a block quotation in APA Style. The text is indented by half an inch from the left margin, keeps double line spacing, and has no quotation marks at all, while the citation follows the closing punctuation mark. [@rogers1975, p. 94]

## Theoretical Background

Level 2 heading: flush left, bold, title case.

### Protection Motivation

Level 3 heading: flush left, bold italic, title case.

#### Threat Appraisal

Level 4 heading: the filter turns it into an indented, bold run-in heading ending with a period; the text continues on the same line.

##### Perceived Severity

Level 5 heading: indented, bold italic, run-in, ending with a period.

### Protective Action Decisions

A second Level 3 subsection, because a single subsection is not allowed.

# Method

## Data

Population counts came from the 2022 census grid [@destatis_zensus], facility locations from OpenStreetMap [@osm]. Models were estimated with statsmodels [@seabold2010] and semopy [@igolkina2020; @semopy_software].

## Statistical Analysis

Table @tbl:hazard shows a model table, Figure @fig:kurve a figure. Statistics are italic when they are Latin letters: *M* = 3.42, *SD* = 1.10, *t*(798) = 2.31, *p* = .021, *d* = 0.16, 95% CI [0.02, 0.30]; χ²(24) = 31.20, *p* = .147, CFI = .998, RMSEA = .019, 90% CI [.000, .036].

: Discrete-Time Hazard Model of Protective Action (Simulated Data) {#tbl:hazard}

| Predictor            |   *b*  |  *SE* | HR   | 95% CI [*LL*, *UL*] |   *p*   |
|:---------------------|-------:|------:|-----:|:-------------------:|--------:|
| Intercept            | −4.21  | 0.12  | —    | —                   | < .001  |
| Threat appraisal     |  0.38  | 0.05  | 1.46 | [1.33, 1.61]        | < .001  |
| Coping appraisal     |  0.21  | 0.05  | 1.23 | [1.12, 1.36]        | < .001  |
| Game condition^a^    |  0.09  | 0.07  | 1.09 | [0.95, 1.26]        |   .201  |

::: {custom-style="Table Note"}
*Note.* *N* = 800 simulated respondents, 9,600 person-hours. HR = hazard ratio; CI = confidence interval; *LL* = lower limit; *UL* = upper limit. Random intercept variance = 0.42.
:::

::: {custom-style="Table Note"}
^a^Dummy-coded (0 = survey, 1 = serious game).
:::

![Cumulative Proportion of Simulated Agents Taking Protective Action Over 72 Hours](muster_abbildung.png){#fig:kurve width=6.0in alt="Line graph: three rising curves for baseline, warning, and campaign; the campaign curve rises fastest."}

::: {custom-style="Table Note"}
*Note.* Data are simulated. Lines differ in style as well as label so the figure stays readable in grayscale.
:::

# Discussion

Discussion text in present tense. Twenty-one or more authors are listed with the first 19, an ellipsis, and the final author [@grimm2006].

# References {.neueseite}

::: {#refs}
:::
