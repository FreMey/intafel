# Gestaltung

## Lesbarkeit

Bühne 1920×1080. Fließtext mindestens 28 px, Aufgaben 30 px, Überschriften 46 px. Kartenrückseiten etwa 32 px (Voreinstellung 27), Diagramme etwa 36 px (Voreinstellung 28): `"fs"` in `data-ts` und dazu passend `font-size` im `style` ändern. Für große Räume wie eine Aula alles etwa doppelt so groß.

## Design und Aufbau

- **Neue Tafeln bekommen das Standarddesign von InTafel, „Schlicht“.** Andere nur auf Wunsch: Klassisch, Schlicht dunkel, Wolke, Kreidetafel, Modern, Zeitung, Escape Room (dunkel, für Rätselstunden), Hoher Kontrast (Inklusionsdesign: helle, kräftige Schrift auf Schwarz). Gesetzt wird das Design mit `--design "Name"` beim Befehl `bauen`, nicht von Hand im HTML.
- Hintergrund, Rahmen, Akzentfarbe, Schatten und runde Ecken bestimmt das Design, nichts davon von Hand setzen. Nur für Klassisch gilt: keine Schatten außer bei gezogenen Karten, keine Rundungen außer Stop-Knöpfen.
- Die Schrift gibt das Design vor. Eingebettete Schriften (laufen auf jedem Gerät): Nimbus Sans (TeX Gyre Heros), Atkinson Hyperlegible, Source Serif 4, Tinos, OpenDyslexic, ABeeZee (a und l wie in der Handschrift, zum Lesenlernen). Für die ganze Tafel über Datei › Einstellungen › Tafel einrichten oder unter „Design anpassen“ („Schrift für alles“), für einzelne Textelemente über `"font":"heros|atkinson|serif4|tinos|opendyslexic|abeezee"` in `data-ts`, für andere Elemente (Karten, Tabellen, Stundenverlauf usw.) über `data-font="…"`; beim Bauen bettet InTafel benutzte Schriften ein. Ohne Wunsch keine Schrift setzen.
- **Textarten:** Jedes Textelement trägt `data-typ` (titel, kasten, merke, zitat, warn, feld, gross, mitte, unter) wie im Katalog. Das Design legt das Aussehen jeder Textart fest. `data-typ` nie entfernen oder ändern, Stile nur ändern, wenn ein Element bewusst vom Design abweichen soll.
- **Folienhintergrund:** Standard ist der Hintergrund des Designs. Abweichend pro Folie nur mit `data-hg` an der `<section>` plus passendem `style="background:…"`: `{"art":"farbe","c":"#rrggbb"}`, `{"art":"verlauf","w":135,"c1":"#…","c2":"#…"}` oder `{"art":"bild","src":"…","hell":0}` (hell 0 bis 0.9 hellt das Bild auf). Nie `style="background"` ohne `data-hg`. Folien der Sekundärfarbe weiter über die Klasse `blau`.
- Feste Bühne 1920×1080, skaliert auf jede Bildschirmgröße. Alle Positionen absolut in Bühnenpixeln (`left:90px;right:90px` als Seitenränder, Titelleiste `top:34px` Höhe 96 px, Inhalt ab etwa `top:170px`).
- Abschnittsfolien wie die Titelfolie in der Sekundärfarbe (Klasse `blau`) mit großem weißem Kasten. In InTafel heißen die Folienhintergründe „Primärfarbe“ (grau) und „Sekundärfarbe“ (blau), weil sie sich mit dem Design ändern.
- Keine festen Farbwerte in Elemente schreiben, wenn es eine Theme-Farbe dafür gibt: `var(--hell)`, `var(--blau)` (Akzent), `var(--rahmen)`, `var(--b)` und `var(--b-rand)` (zweite Kartenfarbe). Ohne feste Ersatzwerte schreiben. Für richtig und falsch `var(--ok,#2a7d4f)` und `var(--warn,#8a2a1c)`.
