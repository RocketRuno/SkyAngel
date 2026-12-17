# SkyAngel

Flugvorbereitung und Flugnavigation für VFR mit Ultraleichtflugzeugen, als Web-App.

- **Flugvorbereitung:** Route auf der Karte, Navlog mit Höhenwind je Teilstrecke, Platzwetter, NOTAMs, Kraftstoff.
- **Flug:** Karte mit GPS-Position, Steuerkurs, Entfernung und Zeit zum nächsten Punkt, Ablage.
- Installierbar über „Zum Home-Bildschirm“, nach dem ersten Öffnen offline nutzbar.

Die Seite wird über GitHub Actions alle 6 Stunden mit frischen Winddaten (NOAA GFS) neu gebaut.

**Nicht zur Navigation zugelassen.** Navigiert wird nach Sicht und ICAO-Karte; amtliches Briefing (DFS, DWD) vor jedem Flug.

Datenquellen: OurAirports, DAeC-Luftraumdaten (OpenAir), Natural Earth, GeoNames, Overture Maps, NOAA GFS, World Magnetic Model 2025.
