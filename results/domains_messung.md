# Domain-Prüfung: beide Messungen

Gesucht wird „lookalike“. Festlegungen: `ENTSCHEIDUNGEN.md`, 2026-12-30, „Domain-Prüfung: Entscheidungen vor Code und Messung“.

## Beide Messungen nebeneinander

| | `domains.csv` | Liste 2 (`domains_neu.csv`) |
|---|---|---|
| Gemessen am 30.12.2026 | 16:23 Uhr | 16:33 Uhr |
| Bei der Entwicklung bekannt | ja | nein |
| Domains (lookalike / echt) | 30 (15 / 15) | 20 (10 / 10) |
| TP | 14 | 8 |
| FP | 0 | 2 |
| FN | 1 | 2 |
| TN | 15 | 2 |
| Precision | 1,00 | 0,80 |
| Recall | 0,93 | 0,80 |
| **F1** | **0,97** | **0,80** |
| Enthaltungen | 0 | 8 |
| Abdeckung | 1,00 | 0,60 |

Die Regel war bei beiden Messungen dieselbe (Commit `ef7736d`).

## Erste Messung: `data/domains.csv` (30.12.2026, 16:23 Uhr)

- **Regel:** `src/domains.py`, Commit `ef7736d`, vor der Messung committet
- **Bekannte Domains:** 32 (`data/bekannte_domains.csv`)
- **Programm:** `src/domainmessung.py`

| Domains | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 14 | 0 | 1 | 15 | 1,00 | 0,93 | 0,97 | 0 | 1,00 |

**Einziger Fehler:** `verwatlung.bund.de` (lookalike) wurde als echt eingestuft. Das war schon vor der Messung bekannt (Folge von Entscheidung 2A).

### Alle Domains der ersten Messung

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

### Grenzen der ersten Messung

- Claude Code und ich kannten diese Liste, bevor die Regel geschrieben wurde.
- Alle 15 echten Domains gehören zu Hauptdomains, die in der Liste der bekannten Domains stehen. Fehlalarme waren hier deshalb gar nicht möglich, und die Precision von 1,00 sagt darüber nichts aus.
- Unbekannte Domains kommen nicht vor. Deshalb gibt es auch keine Enthaltung.
- Von den fünf Buchstabendrehern liegt nur einer im Namen (`open.spoitfy.com`). Drei liegen in der Endung und wurden als „andere Endung“ erkannt, einer liegt in der Subdomain und wurde übersehen.
- Ersetzte, fehlende oder zusätzliche Buchstaben und ähnliche Zeichen kommen in dieser Liste nicht vor.
- Bei `loc-home.gov` stimmt das Ergebnis, aber nicht das genannte Vorbild: Gemeint ist `loc.gov`, genannt wird `home.cern`, weil auch „home“ ein bekannter Name ist und weiter oben in der Liste steht.

## Verbesserungsrunde

Ich habe sie nicht genutzt (`ENTSCHEIDUNGEN.md`, 2026-12-30, „Regel steht fest“). Die Regel aus Commit `ef7736d` ist die endgültige.

## Zweite Messung: Liste 2 (30.12.2026, 16:33 Uhr)

- **Liste:** `data/domains_neu.csv`, 20 Domains. Sie stand fest, bevor es Regel-Code gab. Die Prüfsumme wurde vorher veröffentlicht, die Liste erst nach der Messung.
- **Regel:** Commit `ef7736d`, unverändert. **Messprogramm:** Commit `8897d6d`
- **Genau einmal gemessen,** nachdem Regel und Messprogramm veröffentlicht waren

| Domains | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 8 | 2 | 2 | 2 | 0,80 | 0,80 | 0,80 | 8 | 0,60 |

- **Übersehen (2):** `bundesarchivindex.de` und `wikipedialexikon.org`, beide mit einem Zusatzwort ohne Bindestrich. Nach Entscheidung 6A konnte die Regel sie nicht erkennen.
- **Fehlalarme (2):** `bmw.com` und `nintendo.de`, beide mit bekanntem Namen und einer anderen Endung, die nicht auf der Liste der bekannten Domains steht (Entscheidung 7A).
- **Enthaltungen (8):** die zwei übersehenen Lookalikes und sechs echte Domains, die nicht auf der Liste stehen. Bei den echten zählt die Enthaltung nicht als Fehlalarm (Entscheidung 8C).

### Alle Domains der zweiten Messung

Fett: anders als das Label.

| Domain | Label | Ergebnis | Grund |
|---|---|---|---|
| bledner.org | lookalike | lookalike | Buchstabendreher, Vorbild blender.org |
| libreofice.org | lookalike | lookalike | ein Buchstabe geändert, Vorbild libreoffice.org |
| siemmens.com | lookalike | lookalike | ein Buchstabe geändert, Vorbild siemens.com |
| m0zilla.org | lookalike | lookalike | ähnliche Zeichen, Vorbild mozilla.org |
| destat1s.de | lookalike | lookalike | ein Buchstabe geändert, Vorbild destatis.de |
| bundestag-kalender.de | lookalike | lookalike | Zusatzwort mit Bindestrich, Vorbild bundestag.de |
| bundesarchivindex.de | lookalike | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| wikipedialexikon.org | lookalike | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| rossmann.test | lookalike | lookalike | gleicher Name, andere Endung, Vorbild rossmann.de |
| nintendo.farbkreis.test | lookalike | lookalike | bekannter Name als Subdomain, Vorbild nintendo.com |
| docs.python.org | echt | echt | gehört zu python.org |
| de.wikipedia.org | echt | echt | gehört zu wikipedia.org |
| zdh.de | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| bmv.de | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| kit.edu | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| bmw.com | echt | **lookalike** | gleicher Name, andere Endung, Vorbild bmw.de |
| nintendo.de | echt | **lookalike** | gleicher Name, andere Endung, Vorbild nintendo.com |
| unicef.org | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| europeana.eu | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |
| unesco.org | echt | **nicht beurteilbar** | unbekannt und keiner bekannten Domain ähnlich |

### Grenzen der zweiten Messung

- Es sind nur 20 Domains. Eine einzige Domain mehr oder weniger verändert die Werte deutlich.
- Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.
