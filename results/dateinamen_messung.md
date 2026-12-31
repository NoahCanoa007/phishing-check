# Dateinamen-Prüfung: Messung

Gesucht wird „gefährlich“. Festlegungen: `ENTSCHEIDUNGEN.md`, 2026-12-30, „Dateianhänge: Entscheidungen vor Code und Messung“.

- **Gemessen:** 31.12.2026, 18:02 Uhr, genau einmal, nachdem Regel und Messprogramm veröffentlicht waren
- **Liste:** `data/dateinamen.csv`, 30 selbst erfundene Dateinamen. Ihre Prüfsumme wurde vor dem Regel-Code committet und vor der Messung veröffentlicht, die Liste selbst erst nach der Messung.
- **Regel:** `src/files.py`, **Messprogramm:** `src/dateimessung.py`, beide Commit `d6afd9b`

| Dateinamen | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 13 | 0 | 2 | 13 | 1,00 | 0,87 | **0,93** | 4 | 0,87 |

- **Übersehen (2):** Zeile 15 (`.msc`) und 16 (`.msp`). Beide Endungen stehen auf der Sperrliste von Outlook, aber nicht in der Regel (Folge von Entscheidung 2B).
- **Fehlalarme:** keine
- **Enthaltungen (4):** die zwei übersehenen Namen, ein harmloses Archiv (`.zip`, Entscheidung 5B) und eine harmlose unbekannte Endung (`.kra`, Entscheidung 7A). Bei den harmlosen zählt die Enthaltung nicht als Fehlalarm.

## Ergebnisse je Art

| Art | Label | Namen | Regel: gefährlich | Regel: harmlos | Enthaltung |
|---|---|---|---|---|---|
| einfache gefährliche Endung | gefährlich | 4 | 4 | 0 | 0 |
| Doppel-Endung, die letzte ist gefährlich | gefährlich | 3 | 3 | 0 | 0 |
| Verknüpfung oder Datenträger-Abbild (`lnk`, `iso`) | gefährlich | 2 | 2 | 0 | 0 |
| Makro-Datei | gefährlich | 2 | 2 | 0 | 0 |
| HTML-Datei | gefährlich | 1 | 1 | 0 | 0 |
| gefährliche Endung im Archivnamen | gefährlich | 1 | 1 | 0 | 0 |
| seltene Endung aus der Outlook-Liste, die nicht in der Regel steht | gefährlich | 2 | 0 | 0 | 2 |
| normales Dokument | harmlos | 4 | 0 | 4 | 0 |
| Bild oder Ton | harmlos | 2 | 0 | 2 | 0 |
| mehrere Punkte, z. B. Datum oder Version | harmlos | 3 | 0 | 3 | 0 |
| harmlose Doppel-Endung | harmlos | 2 | 0 | 2 | 0 |
| Wort wie „exe“ oder „Setup“ nur im Namen | harmlos | 2 | 0 | 2 | 0 |
| normales Archiv | harmlos | 1 | 0 | 0 | 1 |
| unbekannte Endung | harmlos | 1 | 0 | 0 | 1 |

## Alle Dateinamen

Fett: anders als das Label. Die Zeile ist die Zeilennummer in `data/dateinamen.csv`. Es sind nur erfundene Namen, die Dateien gibt es nicht.

| Zeile | Dateiname | Label | Regel | Grund |
|---|---|---|---|---|
| 2 | `Sternenkarte.exe` | gefährlich | gefährlich | gefährliche Endung .exe |
| 3 | `Bildschirmschoner.scr` | gefährlich | gefährlich | gefährliche Endung .scr |
| 4 | `Datenverwaltung.bat` | gefährlich | gefährlich | gefährliche Endung .bat |
| 5 | `Zeichenprogramm.msi` | gefährlich | gefährlich | gefährliche Endung .msi |
| 6 | `Stundenplan.pdf.exe` | gefährlich | gefährlich | Doppel-Endung: sieht aus wie .pdf, ist aber .exe |
| 7 | `Urlaubsfoto.jpg.scr` | gefährlich | gefährlich | Doppel-Endung: sieht aus wie .jpg, ist aber .scr |
| 8 | `Projektbericht.txt.bat` | gefährlich | gefährlich | Doppel-Endung: sieht aus wie .txt, ist aber .bat |
| 9 | `Lernplattform.lnk` | gefährlich | gefährlich | gefährliche Endung .lnk |
| 10 | `Sprachkurs.iso` | gefährlich | gefährlich | gefährliche Endung .iso |
| 11 | `Finanzplanung.xlsm` | gefährlich | gefährlich | gefährliche Endung .xlsm |
| 12 | `Projektantrag.docm` | gefährlich | gefährlich | gefährliche Endung .docm |
| 13 | `Veranstaltungskalender.html` | gefährlich | gefährlich | gefährliche Endung .html |
| 14 | `Rechentrainer.exe.zip` | gefährlich | gefährlich | gefährliche Endung .exe im Archiv .zip |
| 15 | `Systemverwaltung.msc` | gefährlich | **nicht beurteilbar** | unbekannte Endung .msc |
| 16 | `Druckeraktualisierung.msp` | gefährlich | **nicht beurteilbar** | unbekannte Endung .msp |
| 17 | `Hausaufgaben.pdf` | harmlos | harmlos | harmlose Endung .pdf |
| 18 | `Praktikumsbericht.docx` | harmlos | harmlos | harmlose Endung .docx |
| 19 | `Materialkosten.xlsx` | harmlos | harmlos | harmlose Endung .xlsx |
| 20 | `Abschlusspräsentation.pptx` | harmlos | harmlos | harmlose Endung .pptx |
| 21 | `Klassenfahrt.png` | harmlos | harmlos | harmlose Endung .png |
| 22 | `Sprachaufnahme.mp3` | harmlos | harmlos | harmlose Endung .mp3 |
| 23 | `Sitzung.15.04.2026.pdf` | harmlos | harmlos | harmlose Endung .pdf |
| 24 | `Facharbeit.Version.2.docx` | harmlos | harmlos | harmlose Endung .docx |
| 25 | `Ergebnisse.07.11.2026.xlsx` | harmlos | harmlos | harmlose Endung .xlsx |
| 26 | `Grundriss.png.pdf` | harmlos | harmlos | harmlose Endung .pdf |
| 27 | `Bewerbung.docx.pdf` | harmlos | harmlos | harmlose Endung .pdf |
| 28 | `Setup_Mikrofon.pdf` | harmlos | harmlos | harmlose Endung .pdf |
| 29 | `Erklärung_exe_Dateien.txt` | harmlos | harmlos | harmlose Endung .txt |
| 30 | `Ferienbilder.zip` | harmlos | **nicht beurteilbar** | Archiv .zip, Inhalt nicht erkennbar |
| 31 | `Landschaftszeichnung.kra` | harmlos | **nicht beurteilbar** | unbekannte Endung .kra |

## Was diese Liste nicht prüfen kann

- **Alte Office-Dateien** wie `.xls`: Sie fehlen in der Liste.
- **Fehlalarme bei HTML-Dateien:** Nach 1A und 4A bekommen HTML-Dateien immer das Label „gefährlich“.
- **Ungewöhnliche Schreibweisen:** Mehrere Leerzeichen, Punkte am Ende, großgeschriebene Endungen und unsichtbare Zeichen kommen in der Liste nicht vor. Sie sind nur in den Tests mit erfundenen Namen geprüft (`tests/test_files.py`).

## Grenzen der Messung

- Es sind nur 30 selbst erfundene Namen, je Art einer bis vier. Ein einziger Name mehr oder weniger verändert die Werte deutlich.
- Regel und Label schauen beide auf die Endung. Ein hoher Wert ist deshalb leicht zu erreichen und sagt wenig darüber, wie gut die Regel bei echten Anhängen wäre.
- Fehlalarme waren kaum möglich: Die Regel meldet nur Endungen, die auch nach der Label-Definition 1A gefährlich sind. Die Precision von 1,00 sagt deshalb wenig aus.
- Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.
- Die Aufteilung nach Arten hat Claude Code vorgeschlagen. Beim Schreiben der Regel kannte Claude Code also die Arten, aber nicht die Namen.

## Bekannte Grenzen der Regel

- Gefährliche Endungen, die nicht auf der Liste stehen, werden nicht erkannt. Das gilt auch für weitere Makro-Formate.
- „harmlos“ heißt nur, dass die Endung auf der Liste harmloser Endungen steht. Auch eine PDF-Datei kann einen gefährlichen Link enthalten.
- Die Regel sieht nur den Namen. Ob der Inhalt dazu passt, prüft sie nicht.
- Nur das unsichtbare Zeichen U+202E wird erkannt, andere nicht.
- Steht direkt nach dem letzten Punkt ein Leerzeichen, gilt die Endung als unbekannt.
- Bei einem Archiv in einem Archiv zählt nur der Teil direkt vor der letzten Endung.
