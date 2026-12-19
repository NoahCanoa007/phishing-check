# pruefe_umzug.ps1
#
# Zweck:
#   Prueft nach einem Umzug des Projekts, ob alle Dateien noch unveraendert sind.
#   Das Skript liest eine Liste mit SHA-256-Pruefsummen und berechnet die
#   Pruefsumme jeder Datei neu. Stimmen beide ueberein, ist die Datei unveraendert.
#
# Aufruf (von ueberall aus):
#   powershell -ExecutionPolicy Bypass -File tools\pruefe_umzug.ps1
#   .\tools\pruefe_umzug.ps1            (nur wenn die Richtlinie RemoteSigned erlaubt)
#   Andere Liste:  ... -Liste pfad\zur\liste.txt
#
# Format der Liste (eine Datei pro Zeile, wie bei sha256sum):
#   <sha256 klein>  <relativer Pfad mit />      (zwei Leerzeichen dazwischen)
#   Zeilen mit # am Anfang sind Kommentare, Leerzeilen werden uebersprungen.
#
# Status pro Datei:
#   OK          Pruefsumme stimmt
#   ABWEICHUNG  Datei existiert, aber die Pruefsumme ist anders
#   FEHLT       Datei existiert nicht
#   ignoriert   Pfad enthaelt __pycache__ (automatisch erzeugt, wird nicht geprueft)
#
# Ausgegeben werden nur Status und Pfad. Keine Pruefsummen, keine Dateiinhalte.
#
# Exit-Code: 0 = alles in Ordnung, 1 = ABWEICHUNG oder FEHLT, 2 = Liste nicht gefunden.

param(
    # Pfad der Liste, relativ zum Projektordner (oder absolut)
    [string]$Liste = "privat\pruefsummen-umzug-2026-12-19.txt"
)

# Projektordner = Elternordner des Ordners, in dem dieses Skript liegt (tools\)
$projekt = Split-Path -Parent $PSScriptRoot

# Relativen Pfad der Liste zum Projektordner machen (absolute Pfade bleiben so)
if ([System.IO.Path]::IsPathRooted($Liste)) {
    $listenPfad = $Liste
} else {
    $listenPfad = Join-Path $projekt $Liste
}

# Gibt es die Liste ueberhaupt?
if (-not (Test-Path -LiteralPath $listenPfad -PathType Leaf)) {
    Write-Host "Die Liste wurde nicht gefunden: $listenPfad" -ForegroundColor Red
    exit 2
}

# Zaehler fuer die Zusammenfassung
$anzahlOk = 0
$anzahlAbweichung = 0
$anzahlFehlt = 0
$anzahlIgnoriert = 0

# Liste als UTF-8 einlesen (ergibt ein Array aus Zeilen)
$zeilen = Get-Content -LiteralPath $listenPfad -Encoding UTF8

foreach ($zeile in $zeilen) {
    # Leerzeilen und Kommentare ueberspringen
    if ($zeile.Trim() -eq "" -or $zeile.StartsWith("#")) {
        continue
    }

    # An den ersten zwei Leerzeichen trennen (der Pfad darf selbst Leerzeichen enthalten)
    $trenner = $zeile.IndexOf("  ")
    if ($trenner -lt 0) {
        Write-Host "Zeile hat kein Format 'summe  pfad', wird uebersprungen." -ForegroundColor Yellow
        continue
    }
    $sollSumme = $zeile.Substring(0, $trenner).Trim()
    $pfad = $zeile.Substring($trenner + 2).Trim()

    # __pycache__ nicht pruefen
    if ($pfad -like "*__pycache__*") {
        Write-Host "ignoriert   $pfad" -ForegroundColor DarkGray
        $anzahlIgnoriert++
        continue
    }

    # Pfad aus der Liste (mit /) in einen Windows-Pfad (mit \) umwandeln
    $vollerPfad = Join-Path $projekt ($pfad -replace "/", "\")

    if (-not (Test-Path -LiteralPath $vollerPfad -PathType Leaf)) {
        Write-Host "FEHLT       $pfad" -ForegroundColor Red
        $anzahlFehlt++
        continue
    }

    # Pruefsumme neu berechnen; -ieq vergleicht ohne Beachtung der Gross-/Kleinschreibung
    $istSumme = (Get-FileHash -LiteralPath $vollerPfad -Algorithm SHA256).Hash
    if ($istSumme -ieq $sollSumme) {
        Write-Host "OK          $pfad" -ForegroundColor Green
        $anzahlOk++
    } else {
        Write-Host "ABWEICHUNG  $pfad" -ForegroundColor Red
        $anzahlAbweichung++
    }
}

# Zusammenfassung
Write-Host ""
Write-Host "Zusammenfassung: OK=$anzahlOk  ABWEICHUNG=$anzahlAbweichung  FEHLT=$anzahlFehlt  ignoriert=$anzahlIgnoriert"

if ($anzahlAbweichung -eq 0 -and $anzahlFehlt -eq 0) {
    exit 0
} else {
    exit 1
}
