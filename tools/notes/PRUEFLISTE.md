# Prüfliste nach jedem neuen Ort, jeder neuen Figur, jedem neuen Stück
(Max, 1.1.2027, 11:30: „leg dir eine Liste an, was du alles prüfen musst nach Erstellung, damit du nichts vergisst“)

## Raum
- [ ] Proportionen: Figur vorn und hinten im Bild ansehen (scale), Türen und Möbel passen zur Figurengröße
- [ ] Lauffläche: Figur kann nicht durch Möbel oder Wände, alle Hotspots erreichbar
- [ ] Hintergrund aus Canva, 320 breit oder scrollend, kein Rand, kein Text im Bild
- [ ] Wandgegenstände sind ins Raumbild gemalt, nicht aufgesetzt
- [ ] Wahnfassung *_w vorhanden, gleicher Aufbau, in WAHN eingetragen
- [ ] Regen nur auf Glas, Lichter/Ambiente (AMBX) sitzen
- [ ] Raum steht in RG.london/zug/paris (sonst wird er nachts schwarz)
- [ ] Musik zugeordnet (eigenes oder passendes Stück), Lautstärke gegen Nachbarräume, Geräusche in RK_MAP

## Figuren
- [ ] Standbilder, Laufbilder (Seite, vorn, hinten), Pose: jede aus eigenem Canva-Bild
- [ ] Ausschnitt auf hellem und dunklem Grund: kein Saum, kein Rest vom Canva-Grund
- [ ] Laufbilder gleich hell und gleich groß wie Standbilder
- [ ] Sprechbild hd_<name>_0/1 vorhanden und erkennbar
- [ ] Größe (SPR_K) neben der Spielfigur ansehen
- [ ] Kennung gegen vorhandene Figuren geprüft, Name in KENN, Sprechfarbe vergeben
- [ ] Figur steht beim Betreten schon da (kein Aufploppen)

## Gegenstände
- [ ] Inventarbild aus Canva, sauber, ohne Rand
- [ ] Liegt sichtbar im Raum und verschwindet beim Nehmen (FUND)
- [ ] Weggegeben oder verbraucht: removeItem
- [ ] ITEMS-Text ohne Vorwissen

## Logik und Text
- [ ] Jeder Name, jede Adresse, jedes Datum ist vorher lesbar oder erfragbar
- [ ] Datum passt zur Zeitleiste (Schiff 15./16.10., Saint-Malo 16.10., Paris Samstag 17.10., Aufführung abends)
- [ ] Rätsel: Lösung steht irgendwo im Spiel, kein Raten; Hinweis in der Laterne (HINTS, drei Stufen)
- [ ] Keine Sackgasse, kein stiller Verlust; vor Punkt ohne Rückkehr wird gefragt
- [ ] Zusatzorte kosten keine Zeit (ST._ticked=1), Kernorte mit Frist zeigen sie auf der Karte
- [ ] Ort erscheint auf der Karte erst nach einem Fund, Pin sitzt an der gemalten Stelle, Name eindeutig, „abgehakt“-Regel (PLAN_FERTIG)
- [ ] Notiz im Notizbuch

## Technik
- [ ] Testfeld (NEU.unshift vor dem TOUR-Block)
- [ ] GFXV erhöht
- [ ] node --check, reg.js „Fehler: 0“
- [ ] Neue Teile mit der Maus durchgeklickt, Bild angesehen
- [ ] Speichern und Laden im neuen Raum
- [ ] Komplettlösung und tools/hinweise.json aktualisiert, PDF kopiert
- [ ] PENDING.txt und Projektnotiz ergänzt
- [ ] Max ehrlich sagen, was geprüft ist und was nicht (Ton kann ich nicht hören)

## Lehren vom 2.1.2027
- [ ] Raummaßstab an Türhöhe, Tresen und Stühlen messen, nicht nur am Boden
- [ ] Passanten nur dort, wo wirklich Publikum ist; Gang immer mit acht echten Phasen
- [ ] Boote nur mit genug Wasser und einem Weg aus dem Bild hinaus
- [ ] Nichts Kleines auf fertige Figuren oder Bilder aufsetzen (Augen, Masken): eigenes Bild
- [ ] Figuren im Hintergrund stehen auf Boden, nicht vor Grabsteinen, Möbeln oder Wänden

## Lehren vom 2.1.2027, zweite Raumprüfung
- Raummaßstab an Tür (rund 2 m), Theke, Stuhl (0,9 m) und Bett messen, nicht schätzen. Betten und Türen ins Raumbild malen lassen, nicht als kleine Einzelteile aufstellen.
- Raumbild und Beschreibungstext gegenlesen: Was der Text nennt, muss zu sehen sein.
- Wahnbild immer mit `tools/wahn_passen.py` auf das normale Raumbild ausrichten; Türen, Bodenkante und Horizont müssen übereinanderliegen. Das Zeichen darin ist das aus dem Buch.
- Nach jedem neuen Raum prüfen, ob der Ausgangspfeil auf der Tür sitzt.
- Fernes hinter Masten über Clip aussparen (`fernAus`), nie Hintergrundstücke darüberzeichnen.

## Lehren vom 2.1.2027, Figuren hinter Theken
- Wer hinter einer Theke steht, bekommt ein eigenes Blatt mit Händen auf dem Tresen (`tools/theke.py`, Tabelle `THEKE`). Die Unterkante folgt der Schräge der Theke, die Farbe dem Raumlicht.
- Raumbilder auf schwarze Randzeilen prüfen (`tools/rand_schwarz.py`), sie fallen erst im Nahblick auf.
- Einblendbilder eines Raums (etwa `notredame_a/b`) mit erneuern, wenn das Raumbild wechselt.
- Laufblätter (Bilder 0-7) nach jedem Neubau mit `tools/gang_ruhig.py` beruhigen: Kopfhöhe, Kopflage, ein Kopf für alle Bilder, Zwischenschritte statt doppelt gezeigter Haltungen. Quelle ist immer das unbehandelte Blatt. Große Schritte der Spielfiguren bleiben (Max 2.1.2027).
- Figuren hinter Theken behalten die Farbpalette der übrigen Figuren, nur etwa ein Drittel Raumlicht (`tools/theke.py`, letzter Wert).
- Figurenblätter auf Lücken prüfen: auf grellem Grund ansehen; `tools/gang_ruhig.py` schließt Ritzen und Einzelpunkte und nennt sie.
- Figuren, die in jeder Haltung sitzen (Étienne), auch beim Reden ansehen: Stuhl und Haltung müssen bleiben. Wer über `walkActor` läuft, braucht echte Laufbilder.

## Ergänzt am 2.1.2027, vormittags
- Gang: Der vordere Arm schwingt vor und zurück, samt Laterne oder Schlüsselring. Nie ein dritter Arm. Blattbreite muss durch 25 teilbar sein (`tools/raster_genau.py`).
- EXE: `exe/main.js` ist nur der Starter und steckt fest in der EXE. Alles in `exe/huelle/` patcht sich ab 1.1.0 selbst: vor jedem Push mit Linux-Electron starten, denn ein Fehler dort erreicht alle Spieler. Neue Dateien der Hülle nur nach `exe/huelle/`.
- Optionen: Das Spiel muss in drei Umgebungen gehen: Browser, EXE 1.0.x ohne Brücke (`alteExe()`), EXE ab 1.1.0 (`exeEin()`).
- Nach jedem neuen oder gerechneten Laufblatt `tools/kanten.py` laufen lassen und ALLE acht Gangbilder auf einfarbigem, grellem Grund mindestens vierfach vergrößert ansehen (gezackte Ränder fallen auf dunklem Grund nicht auf).
- SIDESTEP je Figur aus dem Blatt messen (Ferse zu Ferse), sonst wirkt der Gang wie Rennen.
- Ausschnitte nie nur auf Magenta prüfen, dort sind lila Reste unsichtbar. Immer auf Graugrün (120,150,140), Dunkel (25,20,35) und Hell. Köpfe und Mützenschirme dürfen nicht gerade abgeschnitten sein.
- Canva-Vorlagen für Figuren: glatt gemalt, nie pixelig, und mit „completely flat opaque light blue background“. Auf Weiß kommt das Blatt manchmal durchsichtig mit verstecktem Schein zurück. Ausschneiden mit `tools/seite_neu.py`, alte Blätter säubern mit `tools/reste.py`. Quellbilder: Projektordner adventure/quellen/seite_0201.
- Sonderhaltungen neben die Grundfigur stellen: gleiche Kopfhöhe (bei erhobenem Arm zählt der Kopf, nicht die Hand), gleiche Haut- und Haarfarbe, Maske auf dem Gesicht, abgestellte Dinge am Boden.
