# Arbeitsblatt zum Ausdrucken

Das Blatt entsteht als **Dokument** in InTafel (A4, in InTafel noch als „Beta“ gekennzeichnet). Es steht allein in einer Datei oder mit einer Tafel zusammen, dann hat es in InTafel einen eigenen Tab. Die Lehrkraft kann es dort ändern, drucken und als PDF, ODT oder DOCX speichern.

## Ablauf

1. **Klären.** Thema, Klasse, Fach, Material, Aufgaben. Einmal fragen, ob ein Kürzel in die Kopfzeile soll. Sonst nur bei wesentlichen Lücken nachfragen. Lernziel und Hilfen für die Lerngruppe nach `unterricht.md`. Vorgegebene Inhalte übernehmen und nur setzen. Mit einer Tafel zusammen gehört das Blatt in den Folienplan: M-Nummern, Aufgaben und Begriffe sind in beiden gleich. Ein Blatt allein braucht keinen Plan.
2. **InTafel bereitstellen** wie in Schritt 4 der Anleitung (`laden`). `holen` ist nur nötig, wenn Elemente der Tafel aufs Blatt sollen.
3. **`blatt.json` schreiben**, Format unten.
4. **Bauen.** `B` ist `scripts/blatt.py` neben `intafel.py`, `T` der Arbeitsordner:
   ```
   python3 "$B" "$T" blatt.json ausgabe.html [tafel.html]
   ```
   Ohne letzte Angabe entsteht eine Datei nur mit dem Blatt. Mit `tafel.html` kommt es zur fertigen, schon geprüften Tafel dazu. Mehrere Blätter: den Befehl je Blatt wiederholen, die Ausgabe ist dann die nächste Eingabe. Ein Blatt mit gleichem Namen wird ersetzt.

   **Blatt am Board zeigen:** Steht auf einer Folie das Element „Dokument“ mit dem Namen des Blatts (`data-dok="Klimazonen"`, siehe `bausteine.md`), setzt `blatt.py` das Blatt dort ein und meldet „Auf der Tafel zu öffnen: 1 mal“. Danach die Tafel noch einmal mit `intafel.py test` prüfen.
5. **Prüfen.** Jede Vorschau `ausgabe-blatt-*.png` und `ausgabe-loesung-*.png` ansehen:
   - 1 Seite, höchstens 2 (je Stufe, Tippblatt nicht mitgezählt), keine fast leere Seite. Knapp darüber: erst Füllsätze streichen, dann Bilder mit `umlauf`, zuletzt Linien kürzen.
   - Keine Überschrift oder Aufgabe allein am Seitenende, keine Tabelle ungünstig getrennt.
   - Jede in Aufgaben genannte M-Nummer gibt es. Lösungen stehen nur auf dem Lösungsblatt.
   - Kopfzeile passt in die Zeile. Ist sie zu lang, das Fach abkürzen.
6. **Übergeben.** Die HTML-Datei liefern und dazu sagen: eine Datei nur mit dem Blatt lässt sich im Browser öffnen und dort drucken. Zum Ändern, für das Lösungsblatt und für PDF, ODT oder DOCX (Datei › Weitergeben) die Datei auf intafel.de öffnen. Kommt die Datei an die Klasse und enthält das Blatt Lösungen: beim Speichern in InTafel „Lösungen in den Dokumenten weglassen“ anhaken. Danach die Quellenliste mit Links.

**Blatt ändern:** Hat die Lehrkraft es in InTafel weiterbearbeitet, nicht neu bauen, sondern in ihrer Datei gezielt ändern: `doks[n].json` im Block `#bk-einstellungen` (`<` als `\u003c` schreiben), dann `intafel.py runde`.

## Format von `blatt.json`

```json
{"name":"Klimazonen","titel":"Thema – Leitfrage?","kopfzeile":{"oberthema":"Thema der Einheit","unterthema":"Thema der Stunde","fach":"Biologie","kürzel":"Ab","klasse":"9b"},
 "bloecke":[{"typ":"material","titel":"…","absaetze":["…","…"],"quelle":"…"},{"typ":"aufgabe","text":"Beschreibe … (**M1**)."},{"typ":"schreiblinien","anzahl":4,"loesung":["Erste Zeile der Lösung"]}]}
```

Alle Angaben in `kopfzeile` sind freiwillig, was fehlt, fällt weg. Ober- und Unterthema höchstens 55 Zeichen. `name` ist der Name des Tabs. Im Text gehen `**fett**`, `*kursiv*`, `\n`, `{{Lösungswort}}` (Lücke, das Wort steht nur auf dem Lösungsblatt) und `$$a^2+b^2=c^2$$` (Formel in der Schreibweise der Tafel, z. B. `$$x=(-b+sqrt(b^2-4*a*c))/(2*a)$$`). `[[Begriff]]` macht einen Fachbegriff daraus. „M1:“ und „Aufgabe 1:“ zählt InTafel selbst, `nr` nur für einen anderen Startwert. Abstände setzt das Werkzeug.

| typ | Felder |
|---|---|
| `einleitung` | `absaetze`, ohne Zeilennummern |
| `material` | `titel`, dazu `absaetze` (mit Zeilennummern), `bild`, `tabelle` (Felder wie unten) oder `html` (Felder wie bei `element`); optional `quelle`, `breite_cm`, `ausrichtung` (`links`, `mitte`), `alt`. `"umlauf":true`: Bild links, die folgenden Aufgaben und Linien rechts daneben. So viele Linien nehmen, dass das nächste Material erst unter dem Bild beginnt, in der Vorschau prüfen |
| `aufgabe` | `text`, optional `tipps` (Liste, vom kleinen Hinweis bis fast zur Lösung); Teilaufgaben 1a, 1b: `"teil":"neu"`, danach `"teil":"weiter"` |
| `aufgaben` | `aufgaben` (Liste, jede als Text oder `{"text":…,"tipps":[…]}`), gesammelt unter „Aufgaben:“ |
| `schreiblinien` | `anzahl`, optional `loesung` (eine Zeile je Linie) |
| `tabelle` | `kopf`, `zeilen`, optional `spaltenbreiten` (`[1,2,2]`), `zeilenhoehe_cm` (Schreibplatz), `erste_spalte_fett`, `klein` (7 pt) |
| `wortspeicher` | keine. Zeigt alle Fachbegriffe des Blatts mit Erklärung, InTafel füllt ihn selbst |
| `bild` | `bild` (Pfad zu PNG oder JPG), `breite_cm`, `ausrichtung`, `quelle`, `alt` |
| `element` | `html` = Element der Tafel aus dem Katalog (`intafel.py zeig`, ohne die `<section>` darum) mit `width` und `height` in px, für ein Blatt etwa 1000 bis 1200 breit, sonst wird die Schrift klein; `breite_cm`, optional `"auf_papier":"leer"` oder `"teil"` (Klasse füllt aus, Lösung auf dem Lösungsblatt), z. B. Diagramm, Klimadiagramm, Ordnen, Mindmap |
| `seitenumbruch` | keine |

Differenzierung (nur auf Wunsch): `"stufe":1`, `2`, `3` an direkt aufeinanderfolgenden Blöcken, gedruckt wird je Stufe ein Blatt. Ein Bild mit `umlauf` darf nicht dahinter stehen.

### Hilfen für die Lerngruppe

Angaben für das ganze Blatt, neben `titel` und `kopfzeile`, alle freiwillig. Sie brauchen eine Fassung von InTafel nach 1.8.1, das Paket bringt sie mit.

```json
"fachbegriffe":[{"wort":"Dichte","erklaerung":"Masse geteilt durch Volumen","auch":"Dichten"}],
"erklaerungen":"kasten","tipps":"blatt","lesehilfe":{"silben":"farbe","wortabstand":0.25,"stufe":1}
```

- `fachbegriffe`: Erklärungen zu den mit `[[…]]` markierten Wörtern, `auch` = weitere Formen mit Komma. Begriffe, die auf der Tafel in derselben Datei schon erklärt sind, müssen nicht noch einmal hinein.
- `erklaerungen`: `kasten` (im Block `wortspeicher`), `unten` (am Seitenende mit Buchstaben a, b, c, ohne Block), `linien` (die Klasse schreibt die Erklärung selbst in den Wortspeicher) oder `ohne`.
- `tipps`: `blatt` (eigenes Tippblatt zum Auslegen), `unter` (unter der Aufgabe), `ende` (am Schluss des Blatts auf dem Kopf) oder `ohne`. Das Tippblatt ist eine eigene Seite je Stufe, bei nur ein oder zwei kurzen Tipps deshalb besser `unter` oder `ende`.
- `lesehilfe`: `silben` = `farbe` (Farbe und Bögen), `bogen` oder `nurfarbe`; `"grau":true` für Schwarz und Grau; `wortabstand` 0.25 oder 0.5, `buchstabenabstand` 0.05 oder 0.12; `trennung` für eigene Silben („Haus-auf-ga-be“); `stufe` = nur für diese Stufe.

## Inhalt

- **Titel** nach dem Muster „Thema – Leitfrage?“.
- **Quelle** unter dem Material nur bei echtem Fremdmaterial: `Quelle: Herausgeber (Jahr): Titel. URL: … (zuletzt abgerufen am: JJJJ-MM-TT)`. Selbst geschriebene Texte bekommen keine Quellenzeile, ihre Grundlagen stehen in der Quellenliste im Chat.
- **Aufgaben** in der Du-Form mit Operatoren, meist 3 bis 4, vom Beschreiben über Erklären zum Beurteilen. Materialverweise fett. Gehört eine Aufgabe zu einem Material, einer Tabelle oder Linien, `aufgabe` nehmen, sonst gesammelt `aufgaben`.
- **Keine Füllsätze** unter der M-Überschrift, keine Erklärungen der Operatoren unter Aufgaben.
- **Wortspeicher** mit `[[Begriff]]` und dem Block `wortspeicher`. Eine Tabelle mit `klein` nur für andere Wortlisten.
- **Bilder** linksbündig, Karten und große Grafiken etwa 11 cm breit mit `umlauf` statt verkleinert.
- **Viel Schreibplatz:** Rechnung 1 bis 2 Linien, Beschreibung 4, neben einem Bild 5, Stellungnahme 8 bis 9. Seiten mit Linien füllen.
- **Texte** in eigenen Worten und der Klassenstufe angepasst, Fachbegriffe beim ersten Auftreten kurz erklären. Wörtliche Zitate kurz halten, längere nur aus dem Material der Lehrkraft.
- **Fakten** nur geprüft. Eigene Diagramme aus geprüften Daten als `element` oder mit matplotlib (schwarz und grau, 200 dpi, „eigene Darstellung nach: …“). Fremde Bilder nur mit klarer Nutzungserlaubnis.
- **Lösungen** mitschreiben, wenn sie sich aus dem Material ergeben.
