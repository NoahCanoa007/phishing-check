# Link-Prüfung: Messung

Gesucht wird „verdächtig“. Festlegungen: `ENTSCHEIDUNGEN.md`, 2026-12-30, „Links: Entscheidungen vor Code und Messung“.

- **Gemessen:** 30.12.2026, 17:45 Uhr, genau einmal, nachdem Regel und Messprogramm veröffentlicht waren
- **Liste:** `data/links.csv`, 30 selbst erfundene Links. Sie stand fest, bevor es Regel-Code gab. Die Prüfsumme wurde vorher veröffentlicht, die Liste erst nach der Messung.
- **Regel:** `src/links.py`, **Messprogramm:** `src/linkmessung.py`, beide Commit `b12c5be`
- **Domain-Regel:** `src/domains.py`, Commit `ef7736d`, mit 32 bekannten Domains (`data/bekannte_domains.csv`)

| Links | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 13 | 2 | 2 | 9 | 0,87 | 0,87 | **0,87** | 6 | 0,80 |

- **Übersehen (2):** Zeile 13 und 14. Im Text steht nur ein bekannter Name, das Ziel ist unbekannt. Nach Entscheidung 5A enthält sich die Regel.
- **Fehlalarme (2):** Zeile 30 und 31, beide harmlose Weiterleitungen über einen Versanddienst (Folge von Entscheidung 2A).
- **Enthaltungen (6):** die zwei übersehenen Links und vier harmlose mit unbekanntem Ziel (Entscheidungen 3B und 4A). Bei den harmlosen zählt die Enthaltung nicht als Fehlalarm.

## Ergebnisse je Art

| Art | Label | Links | Regel: verdächtig | Regel: harmlos | Enthaltung |
|---|---|---|---|---|---|
| Text ist eine Adresse, Ziel ist eine andere | verdächtig | 4 | 4 | 0 | 0 |
| Adresse mitten im Satz, anderes Ziel | verdächtig | 2 | 2 | 0 | 0 |
| Text ohne Adresse, Ziel ist ein Nachbau | verdächtig | 3 | 3 | 0 | 0 |
| Text und Ziel zeigen denselben Nachbau | verdächtig | 2 | 2 | 0 | 0 |
| nur der bekannte Name im Text, fremdes Ziel | verdächtig | 2 | 0 | 0 | 2 |
| Zahlenadresse oder `@` | verdächtig | 2 | 2 | 0 | 0 |
| Adresse und Ziel gleich, bekannt | harmlos | 3 | 0 | 3 | 0 |
| gleiche bekannte Hauptdomain, andere Subdomain oder Unterseite | harmlos | 3 | 0 | 3 | 0 |
| Text ohne Adresse, bekanntes Ziel | harmlos | 3 | 0 | 3 | 0 |
| Adresse und Ziel gleich, unbekannt | harmlos | 2 | 0 | 0 | 2 |
| Text ohne Adresse, unbekanntes Ziel | harmlos | 2 | 0 | 0 | 2 |
| andere Adresse, aber harmloser Versanddienst | harmlos | 2 | 2 | 0 | 0 |

## Alle Links

Fett: anders als das Label. Die Zeile ist die Zeilennummer in `data/links.csv`. Die Links mit bekannten Firmen und Einrichtungen sind erfundene Beispiele, keine echten Vorfälle.

| Zeile | Sichtbarer Text | Ziel | Label | Regel | Grund |
|---|---|---|---|---|---|
| 2 | bundesarchiv.de | `https://lichtbogen.test/sammlung` | verdächtig | verdächtig | Text zeigt bundesarchiv.de, Ziel ist lichtbogen.test |
| 3 | nintendo.com | `https://pixelufer.example/spiele` | verdächtig | verdächtig | Text zeigt nintendo.com, Ziel ist pixelufer.example |
| 4 | thalia.de | `https://lesewiese.test/neu` | verdächtig | verdächtig | Text zeigt thalia.de, Ziel ist lesewiese.test |
| 5 | zdf.de | `https://tonspur.example/programm` | verdächtig | verdächtig | Text zeigt zdf.de, Ziel ist tonspur.example |
| 6 | Fotos auf nasa.gov ansehen | `https://sternenpfad.test/galerie` | verdächtig | verdächtig | Text zeigt nasa.gov, Ziel ist sternenpfad.test |
| 7 | Die Tabelle steht auf destatis.de bereit | `https://datenfuchs.example/tabelle` | verdächtig | verdächtig | Text zeigt destatis.de, Ziel ist datenfuchs.example |
| 8 | Handbuch lesen | `https://pyhton.test/handbuch` | verdächtig | verdächtig | Ziel: Buchstabendreher, Vorbild python.org |
| 9 | Vorlagen anzeigen | `https://libreoffice-vorlagen.example` | verdächtig | verdächtig | Ziel: Zusatzwort mit Bindestrich, Vorbild libreoffice.org |
| 10 | Neue Folge anhören | `https://sp0tify.test/folge` | verdächtig | verdächtig | Ziel: ähnliche Zeichen, Vorbild spotify.com |
| 11 | wikipeida.example | `https://wikipeida.example` | verdächtig | verdächtig | Ziel: Buchstabendreher, Vorbild wikipedia.org |
| 12 | blender.test | `https://blender.test` | verdächtig | verdächtig | Ziel: gleicher Name, andere Endung, Vorbild blender.org |
| 13 | Mozilla | `https://farnweg.test/browser` | verdächtig | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 14 | IKEA | `https://waldbogen.example/moebel` | verdächtig | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 15 | Kartenansicht öffnen | `https://192.0.2.47/karte` | verdächtig | verdächtig | Zahlenadresse statt Domain |
| 16 | Zur Fotoausstellung | `https://berlin.de@farbpfad.test/bilder` | verdächtig | verdächtig | @ vor der Domain |
| 17 | ard.de | `https://ard.de` | harmlos | harmlos | Ziel: gehört zu ard.de |
| 18 | adidas.de | `https://adidas.de` | harmlos | harmlos | Ziel: gehört zu adidas.de |
| 19 | siemens.com | `https://siemens.com` | harmlos | harmlos | Ziel: gehört zu siemens.com |
| 20 | python.org | `https://docs.python.org/3/` | harmlos | harmlos | Ziel: gehört zu python.org |
| 21 | wikipedia.org | `https://de.wikipedia.org/wiki/Mond` | harmlos | harmlos | Ziel: gehört zu wikipedia.org |
| 22 | blender.org | `https://blender.org/download/` | harmlos | harmlos | Ziel: gehört zu blender.org |
| 23 | Fahrplan ansehen | `https://nationalrail.co.uk` | harmlos | harmlos | Ziel: gehört zu nationalrail.co.uk |
| 24 | Möbel entdecken | `https://ikea.com` | harmlos | harmlos | Ziel: gehört zu ikea.com |
| 25 | Debatten ansehen | `https://bundestag.de` | harmlos | harmlos | Ziel: gehört zu bundestag.de |
| 26 | kranichgarten.test | `https://kranichgarten.test` | harmlos | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 27 | nebelinsel.example | `https://nebelinsel.example` | harmlos | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 28 | Zum Kursangebot | `https://malwerkstatt.test/kurse` | harmlos | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 29 | Öffnungszeiten ansehen | `https://flussmuseum.example/zeiten` | harmlos | **nicht beurteilbar** | Ziel: unbekannt und keiner bekannten Domain ähnlich |
| 30 | stadtbuehne.test | `https://briefverteiler.example/weiter/stadtbuehne` | harmlos | **verdächtig** | Text zeigt stadtbuehne.test, Ziel ist briefverteiler.example |
| 31 | bergkino.example | `https://rundbrief.test/weiter/bergkino` | harmlos | **verdächtig** | Text zeigt bergkino.example, Ziel ist rundbrief.test |

## Grenzen der Messung

- Es sind nur 30 selbst erfundene Links, je Art zwei bis vier. Ein einziger Link mehr oder weniger verändert die Werte deutlich.
- Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.
- Die Aufteilung nach Arten hat Claude Code vorgeschlagen. Beim Schreiben der Regel kannte Claude Code also die Arten, aber nicht die Links.
- Die zwei übersehenen Links und die zwei Fehlalarme gehören zu Arten, bei denen dieses Ergebnis schon durch die Entscheidungen 2A und 5A feststand.
- Ein Kontrollskript von Claude Code hat die Liste vor dem Regel-Code eingelesen, aber nur eine Zahl ausgegeben (`AI_USAGE.md`, 2026-12-30).

## Bekannte Grenzen der Regel

Diese Fälle kommen in der Liste nicht vor und wurden nicht gemessen:

- Fehlt nach einem Punkt das Leerzeichen („Danke.Hier klicken“) oder steht eine Abkürzung wie „z.Hd.“ im Text, hält die Regel das für eine Adresse. Das kann ein Fehlalarm werden.
- Dieselbe Domain einmal mit Umlaut und einmal in der technischen Schreibweise (`xn--…`) gilt als verschieden.
- Zahlenadressen in anderer Schreibweise, z. B. `0x…`, werden nicht erkannt.
- Alle Grenzen der Domain-Regel gelten auch hier (`results/domains_messung.md`).
