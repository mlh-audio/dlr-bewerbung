# =============================================================================
# Messmodell der PMT- und PADM-Skalen: ordinale CFA, Reliabilität, Diskriminanz,
# Messinvarianz (survey/messmodell_cfa.R)
# =============================================================================
#
# STATUS: NICHT AUSGEFÜHRT – R ERFORDERLICH.
#   Auf dem Projektrechner ist R nicht installiert (Stand 17.12.2026). Das Skript ist
#   deshalb geschrieben, aber noch nie gelaufen. Es ist eine ERGÄNZUNG: Die CFA und die
#   Messinvarianz, die im Gesamtlauf wirklich gerechnet werden, macht 02_auswertung.py in
#   Python (Thread C). Dieses Skript ist die Referenz in lavaan, gegen die man das
#   Python-Ergebnis prüfen kann, und die Fassung, mit der man echte Daten auswerten würde.
#   Plan und Entscheidungsregeln: survey/messmodell_plan.md.
#
# Aufruf (im Projektordner):
#   Rscript survey/messmodell_cfa.R                                   # simulierte Daten
#   Rscript survey/messmodell_cfa.R survey/export/personen_echt.csv  # echte Daten
#
# Pakete: install.packages(c("lavaan", "semTools"))
#   lavaan   (Rosseel, 2012)        CFA mit WLSMV für geordnete Kategorien
#   semTools                        Reliabilität (compRelSEM), HTMT, Invarianz-Syntax (measEq.syntax)
#
# Warum ordinal (WLSMV) statt ML? Die Items haben 5 Stufen. Rhemtulla, Brosseau-Liard und
# Savalei (2012) zeigen, dass man 5 Stufen bei symmetrischen Verteilungen oft als stetig
# behandeln kann, bei schiefen Verteilungen aber nicht. Krisenitems (z. B. Schwere) sind
# typischerweise schief. Deshalb hier die ordinale Schätzung über polychorische Korrelationen.
# =============================================================================

suppressPackageStartupMessages({
  library(lavaan)
  library(semTools)
})

argumente <- commandArgs(trailingOnly = TRUE)
datei <- if (length(argumente) >= 1) argumente[1] else "daten/personen.csv"
d <- read.csv(datei)
cat("Daten:", datei, "-", nrow(d), "Personen\n\n")

# -----------------------------------------------------------------------------
# 1. Messmodell: ein Faktor je Konstrukt
# -----------------------------------------------------------------------------
# PMT (Rogers 1975/1983): Bedrohung = Schwere, Verwundbarkeit, (maladaptive) Belohnungen;
# Bewältigung = Handlungswirksamkeit, Selbstwirksamkeit, Handlungskosten; dazu Furcht.
# PADM (Lindell & Perry 2012): Beachten, Verstehen, Wahrnehmung der Akteure, Informationssuche.
faktoren <- list(
  schwere    = paste0("schwere_", 1:3),
  verwund    = paste0("verwund_", 1:3),
  belohn     = paste0("belohn_", 1:3),
  furcht     = paste0("furcht_", 1:3),
  wirks      = paste0("wirks_", 1:3),
  selbstw    = paste0("selbstw_", 1:3),
  kosten     = paste0("kosten_", 1:3),
  beachten   = paste0("beachten_", 1:3),
  verstehen  = paste0("verstehen_", 1:3),
  # Akteure: je zwei Items (Vertrauenswürdigkeit, Expertise). Zwei-Item-Faktoren sind nur im
  # Verbund mit den anderen Faktoren identifiziert; ihre Ladungen sind entsprechend unsicher.
  behoerden  = c("vertrauen_behoerden_1", "vertrauen_behoerden_2"),
  hilfsorg   = c("vertrauen_hilfsorg_1", "vertrauen_hilfsorg_2"),
  medien     = c("vertrauen_medien_1", "vertrauen_medien_2")
)
# Informationssuche: seit Review 2 drei Items (IS01_01-03). Ältere Daten haben nur eines;
# ein Einzelitem kann keinen eigenen Faktor bilden und bleibt dann draußen.
info <- intersect(c("info_suche", "info_suche_2", "info_suche_3"), names(d))
if (length(info) >= 3) faktoren$info_suche <- info

# nur Faktoren, deren Items alle in den Daten stehen
faktoren <- Filter(function(items) all(items %in% names(d)), faktoren)
items <- unlist(faktoren, use.names = FALSE)
modell <- paste(sprintf("%s =~ %s", names(faktoren),
                        sapply(faktoren, paste, collapse = " + ")), collapse = "\n")
cat("Messmodell:\n", modell, "\n\n", sep = "")

# -----------------------------------------------------------------------------
# 2. Ordinale CFA (WLSMV) und Modellgüte
# -----------------------------------------------------------------------------
fit <- cfa(modell, data = d, ordered = items, estimator = "WLSMV", std.lv = TRUE)
guete <- fitMeasures(fit, c("chisq.scaled", "df.scaled", "pvalue.scaled",
                            "cfi.scaled", "tli.scaled", "rmsea.scaled", "srmr"))
print(round(guete, 3))
cat("\nOrientierung (Hu & Bentler 1999; für WLSMV nur grobe Richtwerte): CFI/TLI >= .95,",
    "RMSEA <= .06, SRMR <= .08\n\n")

# Standardisierte Ladungen: < .50 heißt, das Item misst sein Konstrukt nur schwach
lad <- subset(standardizedSolution(fit), op == "=~", select = c(lhs, rhs, est.std, se))
print(lad, digits = 2)

# Größte Modifikationsindizes: Hinweise auf Querladungen und korrelierte Fehler
# (z. B. VS01_01 = Wissen über Sirenen, oder BE01 vs. RC01). Nur Hinweise, kein Freibrief.
mi <- modindices(fit, sort. = TRUE, maximum.number = 10)
print(mi[, c("lhs", "op", "rhs", "mi", "sepc.all")], digits = 2)

# -----------------------------------------------------------------------------
# 3. Reliabilität: Omega aus dem ordinalen Modell (Flora 2020), dazu Alpha zum Vergleich
# -----------------------------------------------------------------------------
cat("\nReliabilität (Omega aus der CFA; bei ordinalen Items die Fassung für die",
    "Summenwerte, siehe Flora 2020):\n")
rel <- tryCatch(compRelSEM(fit, obs.var = TRUE, tau.eq = FALSE),
                error = function(e) { cat("compRelSEM nicht verfügbar:", conditionMessage(e), "\n"); NULL })
if (!is.null(rel)) print(round(rel, 2))

# -----------------------------------------------------------------------------
# 4. Trennschärfen (korrigierte Item-Skala-Korrelationen)
# -----------------------------------------------------------------------------
cat("\nTrennschärfen (Korrelation Item mit dem Mittel der übrigen Items; < .30 kritisch):\n")
for (f in names(faktoren)) {
  x <- d[, faktoren[[f]], drop = FALSE]
  r <- sapply(seq_along(x), function(j) cor(x[[j]], rowMeans(x[-j], na.rm = TRUE), use = "pairwise"))
  cat(sprintf("  %-10s %s\n", f, paste(sprintf("%s=%.2f", names(x), r), collapse = "  ")))
}

# -----------------------------------------------------------------------------
# 5. Diskriminanz: Faktorkorrelationen und HTMT (Henseler, Ringle & Sarstedt 2015)
# -----------------------------------------------------------------------------
# Riskante Paare laut Review 2: belohn vs. kosten, beachten vs. behoerden, furcht vs. schwere.
# Faustregel: HTMT < .85 (streng) bzw. < .90 (locker); Faktorkorrelation deutlich unter 1.
phi <- lavInspect(fit, "cor.lv")
cat("\nFaktorkorrelationen (Auswahl):\n")
for (paar in list(c("belohn", "kosten"), c("beachten", "behoerden"), c("furcht", "schwere"),
                  c("wirks", "selbstw"), c("verstehen", "beachten"))) {
  if (all(paar %in% rownames(phi)))
    cat(sprintf("  %s ~ %s: %.2f\n", paar[1], paar[2], phi[paar[1], paar[2]]))
}
ht <- tryCatch(htmt(modell, data = d, ordered = items),
               error = function(e) tryCatch(htmt(modell, data = d), error = function(e2) NULL))
if (!is.null(ht)) { cat("\nHTMT:\n"); print(round(ht, 2)) }

# -----------------------------------------------------------------------------
# 6. Messinvarianz für ordinale Items (Wu & Estabrook 2016)
# -----------------------------------------------------------------------------
# Gruppen: Altersgruppen (die PMT-Items könnten für Ältere etwas anderes bedeuten, z. B.
# Verwundbarkeit) und Kinder im Haushalt. Schritte nach Wu und Estabrook (2016):
#   konfigural -> Schwellen gleich -> + Ladungen gleich -> + Intercepts gleich
# Vergleich: skalierter Chi²-Differenztest (lavTestLRT) und Delta-CFI (Chen 2007: Abnahme
# um mehr als .01 spricht gegen Invarianz). Berichten nach Putnick & Bornstein (2016).
# Nur wenn mindestens skalare Invarianz gilt, dürfen Mittelwerte zwischen Gruppen
# verglichen und Interaktionen „Konstrukt x Gruppe“ im Hazardmodell sinnvoll gedeutet werden.
invarianz <- function(gruppe, name) {
  dd <- d[!is.na(d[[gruppe]]), ]
  # Kategorien, die in einer Gruppe fehlen, machen Schwellen unidentifizierbar:
  # dann für diese Gruppe Kategorien zusammenlegen (hier nur Warnung ausgeben).
  leer <- sapply(items, function(i) any(table(dd[[i]], dd[[gruppe]]) == 0))
  if (any(leer)) cat("  Hinweis: leere Zellen bei", paste(items[leer], collapse = ", "),
                     "- Kategorien zusammenlegen oder Gruppe vergrößern\n")
  stufen <- list(konfigural = "configural",
                 schwellen  = "thresholds",
                 metrisch   = c("thresholds", "loadings"),
                 skalar     = c("thresholds", "loadings", "intercepts"))
  fits <- lapply(stufen, function(gleich) {
    syn <- measEq.syntax(configural.model = modell, data = dd, ordered = items,
                         parameterization = "theta", ID.fac = "std.lv",
                         ID.cat = "Wu.Estabrook.2016", group = gruppe, group.equal = gleich)
    cfa(as.character(syn), data = dd, group = gruppe, ordered = items,
        estimator = "WLSMV", parameterization = "theta")
  })
  cat("\nMessinvarianz nach", name, "\n")
  print(do.call(lavTestLRT, unname(fits)))
  cfi <- sapply(fits, fitMeasures, "cfi.scaled")
  print(round(data.frame(CFI = cfi, delta_CFI = c(NA, diff(cfi))), 3))
}

d$altersgruppe <- cut(d$alter, c(17, 39, 59, 120), labels = c("18-39", "40-59", "60+"))
tryCatch(invarianz("altersgruppe", "Altersgruppe"), error = function(e) cat("Fehler:", conditionMessage(e), "\n"))
tryCatch(invarianz("kinder", "Kindern im Haushalt"), error = function(e) cat("Fehler:", conditionMessage(e), "\n"))

cat("\nFertig. Deutung und Entscheidungsregeln: survey/messmodell_plan.md\n")
