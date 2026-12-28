# Tafeln und Arbeitsblätter mit InTafel

InTafel (https://intafel.de) ist ein kostenloser Editor für Unterrichtstafeln, der im Browser läuft. Dieser Skill baut Tafeln als einzelne HTML-Datei: am Smartboard im Browser öffnen, fertig. Die Lehrkraft kann jede Tafel in InTafel öffnen und selbst weiterbearbeiten. Damit das klappt, kommt jeder Baustein unverändert aus dem Katalog von InTafel, nie aus dem Gedächtnis.

Der Skill baut auch **Arbeitsblätter zum Ausdrucken**, allein oder mit einer Tafel zusammen in einer Datei. „Arbeitsblatt“, „AB“ und „Arbeitsbogen“ meinen immer das Blatt auf Papier. Ein digitales Arbeitsblatt für Geräte nur, wenn „digital“, „interaktiv“ oder „für Tablets“ gesagt wird.

- **Nur ein Arbeitsblatt:** `references/arbeitsblatt-papier.md` lesen und nach dem Ablauf dort arbeiten.
- **Nur eine Tafel:** Ablauf unten. Kein Arbeitsblatt ungefragt anlegen.
- **Beides:** beide Anleitungen lesen, einen gemeinsamen Folienplan schicken, zuerst die Tafel bauen und prüfen, dann das Blatt dazu. Auf der Aufgabenfolie das Element „Dokument“ vorsehen, damit sich das Blatt am Board öffnen und besprechen lässt.

## Weitere Dateien (im selben Ordner)

- `references/unterricht.md`: Stunde planen, Hilfen für schwächere Lernende, alle beteiligen, ganze Einheiten. **Vor dem Folienplan lesen.**
- `references/bausteine.md`: alle Bausteine mit Einsatz und Angaben. **Vor dem Folienplan lesen.**
- `references/gestaltung.md`: Maße, Schriftgrößen, Design, Farben, Hintergründe. **Vor dem Bauen lesen.**
- `references/arbeitsblatt-papier.md`: lesen, wenn ein Arbeitsblatt bestellt ist.
- `references/arbeitsblatt-digital.md`: nur lesen, wenn ein digitales Arbeitsblatt bestellt ist.
- `scripts/intafel.py`: Werkzeug für alle Schritte der Tafel. Ohne Angaben gestartet, zeigt es die Hilfe.
- `scripts/blatt.py`: Werkzeug für das Arbeitsblatt zum Ausdrucken.

## Ablauf für Tafeln

1. **Klären.** Fach, Klasse, Thema, Dauer, vorhandenes Material. Dazu einmal fragen, was auf der Titelfolie stehen soll (Schule, Name) oder ob die Zeile wegbleibt, und ob es in der Klasse etwas zu beachten gibt (z. B. Leseschwäche, Deutsch als Zweitsprache). Geplant wird eine einzelne Stunde, eine Einheit nur auf Wunsch. Fehlt sonst etwas Wesentliches, kurz nachfragen.
2. **Folienplan schicken und Zustimmung abwarten.** Zuerst Leitfrage und Lernziel in zwei Zeilen, dann eine nummerierte Liste: Folie, Inhalt, Baustein (z. B. „Strichliste mit Daten“), nach Abschnitten der Stunde gruppiert (z. B. Einstieg, Erarbeitung, Sicherung), mit Minuten. Vorschläge kennzeichnen: „mit Notizen“, „mit Lücken“, „in Stufen“.
3. **Recherchieren.** Fakten, Zahlen und Zitate nur aus überprüfbaren Quellen oder dem Material der Lehrkraft, nichts aus dem Gedächtnis. Material, das wörtlich bleiben soll, nicht umformulieren.
4. **InTafel bereitstellen.** `S` ist `scripts/intafel.py` neben dieser Anleitung, `T` ein neuer Arbeitsordner, beide mit vollem Pfad:
   ```
   python3 "$S" laden "$T"
   python3 "$S" holen "$T"
   ```
   Fehlt Playwright: `pip install playwright`. Einen Browser sucht das Werkzeug selbst. Hat die Lehrkraft eine eigene `index.html` von InTafel angehängt, sie bei `laden` als drittes Argument angeben. Weicht deren Version ab, dauert `holen` etwa vier Minuten: im Hintergrund starten.
5. **Bauen.** Das HTML der gebrauchten Bausteine ansehen (`python3 "$S" zeig "$T" "Merkkasten" "Umdrehen"`, ohne Namen kommt das Verzeichnis). Dann eine Datei `folien.html` schreiben, die nur die Folien enthält, jede als `<section class="slide" data-t="Folientitel">…</section>`. Klassen, `data-*`-Attribute und Aufbau übernehmen, nur Texte, Positionen und Größen anpassen. `data-ts` immer vollständig übernehmen und nur einzelne Werte ändern, sonst verlieren Merkkästen, Zitate und Warnkästen ihre Farbe. Jede `data-id` einmalig vergeben.
   ```
   python3 "$S" bauen "$T" folien.html tafel.html --titel "Thema, Klasse 8" --key tafel-thema-8
   ```
   Der `key` muss je Tafel eindeutig sein, darunter speichert der Browser die Eingaben. Bricht der Befehl ab, liegt der Fehler in den Folien.
6. **Prüfen.** `python3 "$S" test tafel.html bilder` und dann **jedes** Bild ansehen: Passt der Text, überlappt nichts, haben Merkkästen und Zitate Farbe und Streifen? Erwartet sind „Skriptfehler: keine“ und „Rahmentest: 0 Fehler“. Jede Folie muss ohne die vorherige verständlich sein. Fehler in `folien.html` beheben und neu bauen.
7. **Übergeben.** Die HTML-Datei liefern. Auf Wunsch zusätzlich als Artifact veröffentlichen, wenn das hier möglich ist. Dazu ein bis zwei Sätze: im Browser öffnen, zum Bearbeiten auf intafel.de laden. Danach die Quellenliste mit Links. Nennt die `SKILL.md`, über die du hierher gekommen bist, eine andere Nummer als „Starter 2“, auf die neue Fassung unter https://intafel.de/skill/ hinweisen.

**Folien anhängen** (z. B. die nächste Stunde einer Einheit): `python3 "$S" dazu "$T" alt.html neue-folien.html neu.html`, dann prüfen.

**Bestehende Tafel ändern:** die Datei der Lehrkraft nehmen (nicht eine alte Fassung aus dem Gespräch, sie kann in InTafel weitergearbeitet haben), nur die betroffenen `<section>` ändern, dann `python3 "$S" runde "$T" alt.html neu.html` und prüfen. Design und Einstellungen bleiben so erhalten.

**PowerPoint oder Impress umwandeln:** zuerst darauf hinweisen, dass InTafel .pptx und .odp selbst öffnen kann. Nur neu bauen, wenn das gewünscht ist.

**Anderer Text auf Papier** (Elternbrief, Protokoll): InTafel hat dafür den Modus „Dokument“, die Lehrkraft schreibt ihn dort selbst.

**Gibt es einen Wunsch in InTafel nicht:** das sagen und den nächstliegenden Baustein vorschlagen. Keine eigenen Elemente erfinden, sie wären in InTafel nicht bearbeitbar.

## Regeln für gute Tafeln

- **Aufgabe und Material gehören auf dieselbe Folie.** Urteilsfolien zeigen die These oder Leitfrage wörtlich. Lösungen stehen auf der Aufgabenfolie, z. B. auf der Rückseite einer Karte.
- **Wenig Text:** höchstens 3 bis 4 Punkte pro Folie, kurze Sätze.
- **Titelfolie** (`class="slide blau"`): im Kasten Fach und Klasse, darunter Schule und Name nach Angabe. Ohne Angabe das Element `.unter` weglassen, nie Platzhalter stehen lassen.
- **Abschnitte:** Die erste Folie jedes Abschnitts bekommt `data-abschnitt="Name"`, optional `data-asym="📖"` als Symbol. Das Element Stundenverlauf liest sie selbst aus.
- **Notizen für die Lehrkraft** nie auf die Folie, sondern als `data-notiz="…"` an die `<section>` (reiner Text), und nur wenn im Folienplan bestätigt.
- **Lücken** (`<span class="luecke">`) bieten sich für Merksätze und Definitionen an, höchstens zwei bis drei pro Satz.
- **Materialverweise** wie M1 fett mit grauem Textmarker: `<span class="tm" style="background:#d9d9d9"><b>M1</b></span>`.
- **Mathematik** nachrechnen, Werte aus Aufgaben und Quellen wörtlich übernehmen.
- **Bilder:** nur mit klarer Nutzungserlaubnis einbauen, Quelle als `.bquelle` darunter. Keine Fotos realer Personen aus dem Netz, dafür ein leeres Bild-Element vorsehen, in das die Lehrkraft ihr Foto zieht. Eigene Grafiken als SVG.
- **Sensible Themen** sachlich, ohne drastische Bilder.
- **Keine Daten von Schülerinnen und Schülern** in Tafeln schreiben.

**Nur auf Wunsch:** Ganze Einheit, Arbeitsblatt (Papier oder digital), Live-Folien, Escape Room, Folienübergänge, Links, eingebettete Webseiten, PDF.

**Hilfen vorschlagen, wenn die Lerngruppe sie braucht** (`references/unterricht.md`): Stufen, Tippkarten, Fachbegriffe, Wortspeicher, Satzbausteine, Lesehilfe. Eingebaut wird, was im Folienplan bestätigt ist.

- Stufen: am Element `data-niveaus="2|3"`, Inhalte in `data-nv1` bis `data-nv3`, siehe `zeig "$T" "Differenzierung"`. Nicht `data-stufen`, das gehört zu Diagrammen und Graphen.
- Lesehilfe: `data-silben="nurfarbe|bogen|farbe"` am Textelement, siehe `zeig "$T" "Lesehilfe"`.

## Voreinstellungen, die die Lehrkraft ändern kann

- Quellen stehen im Chat, nicht auf der Tafel (außer unter Bildern und Diagrammen).
- Design „Standard“.
- Bilder bekommen eine kurze Bildbeschreibung im `alt`.
- Sprache Deutsch.

Äußert die Lehrkraft dazu einen Wunsch, gilt er für die ganze Tafel.

## Bedienung im Unterricht (zum Erklären)

Der erste Klick schaltet ins Vollbild. Tippen rechts deckt den nächsten Schritt auf oder blättert weiter, links zurück, Pfeiltasten gehen auch. Der runde Knopf unten rechts öffnet das Menü für die Lehrkraft mit Notizen, Folienliste, Timer, Drucken, Referentenansicht, Lesehilfen und „Alle Eingaben zurücksetzen“. Eingaben bleiben nur in diesem Browser gespeichert. Nichts davon von Hand bauen.
