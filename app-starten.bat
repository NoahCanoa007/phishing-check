@echo off
rem Doppelklick startet die Web-App und oeffnet den Browser.
rem Beenden: dieses Fenster schliessen.

rem %~dp0 ist der Ordner, in dem diese Datei liegt
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto fehler

rem "||" heisst: nur ausfuehren, wenn der Befehl davor gescheitert ist
".venv\Scripts\python.exe" -m app.server || goto fehler
exit /b 0

:fehler
echo.
echo Die App konnte nicht starten oder wurde mit einem Fehler beendet. Sind alle Pakete installiert?
echo Befehl dafuer: .venv\Scripts\python.exe -m pip install -r requirements.txt
rem pause haelt das Fenster offen, damit man die Meldung lesen kann
pause
