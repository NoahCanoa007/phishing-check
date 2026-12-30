# Domain-Prüfung: Messung mit `data/domains.csv`

Gesucht wird „lookalike“. Festlegungen: `ENTSCHEIDUNGEN.md`, 2026-12-30, „Domain-Prüfung: Entscheidungen vor Code und Messung“.

## Erste Messung (30.12.2026, 16:23 Uhr)

- **Regel:** `src/domains.py`, Commit `ef7736d`, vor der Messung committet
- **Bekannte Domains:** 32 (`data/bekannte_domains.csv`)
- **Programm:** `src/domainmessung.py`

| Domains | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 14 | 0 | 1 | 15 | 1,00 | 0,93 | 0,97 | 0 | 1,00 |

**Einziger Fehler:** `verwatlung.bund.de` (lookalike) wurde als echt eingestuft. Das war schon vor der Messung bekannt (Folge von Entscheidung 2A).

## Alle Domains

| Domain | Label | Ergebnis | Grund |
|---|---|---|---|
| nasa.gov | echt | echt | gehört zu nasa.gov |
| open.spotify.com | echt | echt | gehört zu spotify.com |
| home.cern | echt | echt | gehört zu home.cern |
| verwaltung.bund.de | echt | echt | gehört zu bund.de |
| global.canon | echt | echt | gehört zu global.canon |
| esa.int | echt | echt | gehört zu esa.int |
| mit.edu | echt | echt | gehört zu mit.edu |
| store.steampowered.com | echt | echt | gehört zu steampowered.com |
| loc.gov | echt | echt | gehört zu loc.gov |
| service.berlin.de | echt | echt | gehört zu berlin.de |
| bundesbank.de | echt | echt | gehört zu bundesbank.de |
| thalia.de | echt | echt | gehört zu thalia.de |
| deezer.com | echt | echt | gehört zu deezer.com |
| posteo.de | echt | echt | gehört zu posteo.de |
| dhl.de | echt | echt | gehört zu dhl.de |
| nasa.gvo | lookalike | lookalike | gleicher Name, andere Endung, Vorbild nasa.gov |
| open.spoitfy.com | lookalike | lookalike | Buchstabendreher, Vorbild spotify.com |
| home.cenr | lookalike | lookalike | gleicher Name, andere Endung, Vorbild home.cern |
| verwatlung.bund.de | lookalike | **echt** | gehört zu bund.de |
| global.canno | lookalike | lookalike | gleicher Name, andere Endung, Vorbild global.canon |
| esa-company.int | lookalike | lookalike | Zusatzwort mit Bindestrich, Vorbild esa.int |
| mit-learning.edu | lookalike | lookalike | Zusatzwort mit Bindestrich, Vorbild mit.edu |
| store.steampowered.support.com | lookalike | lookalike | bekannter Name als Subdomain, Vorbild steampowered.com |
| loc-home.gov | lookalike | lookalike | Zusatzwort mit Bindestrich, Vorbild home.cern |
| service.berlin-support.de | lookalike | lookalike | Zusatzwort mit Bindestrich, Vorbild berlin.de |
| bundesbank.example | lookalike | lookalike | gleicher Name, andere Endung, Vorbild bundesbank.de |
| thalia.example | lookalike | lookalike | gleicher Name, andere Endung, Vorbild thalia.de |
| deezer.example | lookalike | lookalike | gleicher Name, andere Endung, Vorbild deezer.com |
| posteo.example | lookalike | lookalike | gleicher Name, andere Endung, Vorbild posteo.de |
| dhl.example | lookalike | lookalike | gleicher Name, andere Endung, Vorbild dhl.de |

## Grenzen

- Claude Code und ich kannten diese Liste, bevor die Regel geschrieben wurde.
- Alle 15 echten Domains gehören zu Hauptdomains, die in der Liste der bekannten Domains stehen. Fehlalarme waren hier deshalb gar nicht möglich, und die Precision von 1,00 sagt darüber nichts aus.
- Unbekannte Domains kommen nicht vor. Deshalb gibt es auch keine Enthaltung.
- Von den fünf Buchstabendrehern liegt nur einer im Namen (`open.spoitfy.com`). Drei liegen in der Endung und wurden als „andere Endung“ erkannt, einer liegt in der Subdomain und wurde übersehen.
- Ersetzte, fehlende oder zusätzliche Buchstaben und ähnliche Zeichen kommen in dieser Liste nicht vor.
- Bei `loc-home.gov` stimmt das Ergebnis, aber nicht das genannte Vorbild: Gemeint ist `loc.gov`, genannt wird `home.cern`, weil auch „home“ ein bekannter Name ist und weiter oben in der Liste steht.

## Verbesserungsrunde

Ich habe sie nicht genutzt (`ENTSCHEIDUNGEN.md`, 2026-12-30, „Regel steht fest“). Die Regel aus Commit `ef7736d` ist die endgültige.
