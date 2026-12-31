# Übergabe: „Der Gelbe Salon“ – Point-&-Click-Adventure

Stand: 31.12.2026, 03:40 Uhr. Für den neuen Chat „Adventure“ im Projekt „Der Gelbe Salon“. Bitte immer auf Deutsch antworten.

## Worum es geht
Pixel-Point-&-Click-Adventure (LucasArts-Stil, 16 Bit) nach Max’ Cthulhu-Szenario „Der Gelbe Salon“: London, Zug, Paris und die Villa Vautrin in Saint-Cloud, 1925. Fünf wählbare Figuren (Hale, Marchand, Morrow, Albers, Ashby), eigene Enden je Figur plus Bonus-Ende „Carcosa“.

## Wo alles liegt
- **Repo:** GitHub `Lambdadel/gelber-salon` (öffentlich, GitHub Pages). Im neuen Chat klonen: `git clone https://github.com/Lambdadel/gelber-salon` (über das add_repo-Werkzeug freigeben lassen, Zugriff „push“).
- **Live-Spiel:** https://lambdadel.github.io/gelber-salon/adventure/
- **Spiel:** eine Datei `adventure/index.html`. Neuer Code immer vor `/*FIXES_END*/`, als Wrapper (Funktionen werden neu zugewiesen: `{ const _x=fn; fn=async function(...){...} }`).
- **Grafiken:** `adventure/gfx/` (Sprites `spr_<name>@<Größe>.png`, 25 Frames: 0–7 seitlich laufen, 8–9 seitlich stehen, 10–11 vorn, 12 hinten, 13–18 vorn laufen, 19–24 hinten laufen; Posen `spr_<name>_<pose>@…`).
- **Komplettlösung:** `tools/komplettloesung.py` → `adventure/Komplettloesung.pdf` (bei jeder neuen Funktion aktualisieren und an Max schicken).
- **Hinweise:** `tools/hinweise.json`, im Spiel das Hinweis-Menü (Laterne/L).
- **Referenzbilder für Canva:** `tools/ref/` (Figuren ×4 auf Weiß, `tools/ref/pose/` Einzelposen). Über die GitHub-Pages-URL in Canva hochladen (neue Datei braucht ca. 1 Minute nach dem Push).
- **Todo:** im Repo unter `tools/notes/` bzw. die Liste unten.

## Arbeitsweise (bewährt)
- Server: `cd gelber-salon && python3 -m http.server 8765 &` – Tests mit Playwright/Chrome; Regression: alle 50 Räume laden, Fehler = 0.
- Syntax-Check: Skript aus `index.html` herausziehen und `node --check`.
- Vor jedem Commit `const GFXV="…"` auf aktuelle Zeit setzen (Cache), Commit als „Maximilian Gödicke“.
- **Testfeld „Neuerungen testen“** im Titelmenü: jede Neuerung bekommt einen Eintrag im `NEU`-Array, bis Max grünes Licht gibt.
- **Canva-Figuren:** `generate-image` mit Referenz (Figur + ggf. Pose), Vorschau-PNG mit Transparenz nutzen (Alpha als Maske), sonst Weiß nur vom Rand her freistellen (`keyflood`), nie eingeschlossene Weißflächen entfernen (Schürzen, Handschuhe, Gesichter). Farbangleich nur per Nächster-Nachbar über alle Farben der Standfigur. Danach Ränder entsäumen.
- **Zwischensequenz-Bilder/Räume:** Canva, Ausrichtung zum Original prüfen.

## Max’ feste Regeln
- Alle Grafiken aus Canva, jede Pose ein eigenes Bild, immer im bisherigen Stil.
- Proportionen und Laufflächen haben höchste Priorität: Möbel in Höhe UND Breite gegen reale Maße prüfen (>10 % → neues Bild), Tiefenkurve an Türen/Fenstern eichen, Vergleichsbild Figur neben Möbel, nichts vor Türen/im Weg/im Hintergrund clippend.
- Hinweise von Max nicht sofort umsetzen müssen – auf die Todo setzen ist ok.
- „Wenn ich mich irre, sag das bitte.“ Zustimmungen darf Claude sich direkt nehmen.
- Bei 95 % Nutzung pausieren (Max meldet die Nutzung).
- Ganz zum Schluss, nur auf Max’ Zeichen: Pixel/Original-Grafikumschalter, Menü „Entwicklung“, optionale Vertonung, Vollversion als EXE mit Patcher.

## Zuletzt erledigt (30./31.12.)
Testfeld, 3 Speicherplätze, Wahnsinn-Bilder für alle Räume, Der Fremde in Fenstern, Raumklang (ohne Regen), Wahnsinns-Gedanken je Figur, Louis-Begegnung mit eigenem Weg je Figur, Souffleur-Animationen, Fähigkeits-Posen, Livree (Hale als Butler komplett; Frauen: Dienstmädchenkleid + Icon), Gegenstände an sich selbst benutzen, Wegfindung ohne Doppelwege, Galerie-Tuch, Koch wirft hinaus, Hinsetzen flüssig, Pause beim Verlassen des Fensters, neue Modelle Chauffeur/Leibwächter/Orlow, saubere Idle-Posen, Theater (Maßstab, Sitzen auf freiem Platz, Zusehen/Singen vom Platz, Wachen am Logenaufgang, Vorhang-Szene mit Canva-Vorhang seitlich auf, Bühnenbild wie in der Szene).

## Offen, nach Dringlichkeit
1. **ERLEDIGT 31.12. (Finale umgebaut, wartet auf Max’ Test):** Bombe 0:15, Zeit im Saal in Takten (1 Takt = 5 Min.), Warnungen/Ticken ab 23:15, drei sichtbare Akte mit Aktwechsel-Szenen, Gegenlied mit Stufen und neuem Ende 8 „Das andere Lied“, Schlussakt bis 0:15.
2. **ERLEDIGT 31.12. (wartet auf Max’ Test):** Theater mit 12 Publikumsansichten, Stammgäste sichtbar, Vautrin/Adler sitzen in der Loge, neues Wahnsinnsbild, Orlow klatscht und sitzt im neuen Stil. Sitzreihen nachgezählt: links und rechts gleich viele. Dazu Villa-Karte (K) als Canva-Grundriss mit den Räumen des Spiels.
3. **ERLEDIGT 31.12. (wartet auf Max’ Test):** Ankunft und Wagenfahrt ohne Regen, richtige Villa hinter der Scheibe, Vautrin auf Treppe und in der Loge im violetten Anzug, Colette kniet vor der Kiste und hält den Revolver.
3b. **ERLEDIGT 31.12. (wartet auf Max’ Test):** Bonuswürfel aus Erkenntnissen und Hinweisketten.
4. Intro: echte Regentropfen (Canva) statt gemalter Striche, Regengeräusch nur außen/innen „Regen am Fenster“, Mann flackert beim Treppensteigen.
5. Selbst gemalte Grafiken durch Canva ersetzen: Nische hinter dem Seilzug (Kulissenlager), Klingelzug im Salon, Hinweis-Symbol, Hinweisbriefe zurück zum ersten Entwurf (Canva MAHfJXeanQ8), Rest inventarisiert, Liste in PENDING.txt.
6. Albers-Lauf nach rechts: Arm ohne Tasche. Restliche NPCs auf alten Stil prüfen.
7. Livree für Morrow, Ashby (Butler), Marchand, Albers (Dienstmädchen), je ca. 25 Canva-Bilder; Umziehen nur ohne Zeugen + Icon „Eigene Kleidung“; misstrauisches Personal stellt Fragen.
8. Halbmaske sichtbar an den Figuren (erst Overlay testen).
9. Fähigkeits-Posen an allen Fähigkeitsproben einsetzen.
10. Klang: Raumgeräusche mit ElevenLabs; Musik neu im 16-Bit-Stil, gruseliger, eigenes Thema je Ort.
11. Bühnen-Nahaufnahme während der Aufführung.
12. Idee (wartet auf Max): spielbares Bonus-Kapitel in Carcosa.
13. Zum Schluss: Grafikumschalter, Entwicklung-Menü, Vertonung, EXE mit Patcher (vorher Ladezeit: Bilder pro Kapitel nachladen, PNGs verkleinern).
