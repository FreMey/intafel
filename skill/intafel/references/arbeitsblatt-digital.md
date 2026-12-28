# Digitales Arbeitsblatt zur Tafel

Zu jeder Tafel kann ein digitales Arbeitsblatt in derselben Datei gehören. In InTafel hat es oben einen eigenen Tab neben der Tafel. Ist es offen, gibt man es über Datei › Weitergeben weiter. Nur anlegen, wenn die Lehrkraft ausdrücklich ein digitales oder interaktives Arbeitsblatt oder eines für Tablets bestellt. Ein Blatt zum Ausdrucken steht in `arbeitsblatt-papier.md`.

1. Das Beispiel ansehen. Es steht als JSON in `bk/beispiel.html`:
   ```
   python3 -c "import re,json,sys;t=open(sys.argv[1],encoding='utf-8').read();print(json.dumps(json.loads(re.search(r'id=\"bk-einstellungen\"[^>]*>(.*?)</script>',t,re.S)[1])['ab'],ensure_ascii=False,indent=1)[:60000])" "$T/bk/beispiel.html"
   ```
2. `ab.json` schreiben: `{"titel":"…","info":"…","nav":true,"reset":true,"bl":[…]}`. `bl` ist die Liste der Bausteine von oben nach unten, jeder mit eindeutiger `id` (Text). Typen und Felder nur so verwenden, wie sie im Beispiel vorkommen.
3. Mit `--ab ab.json` an den Befehl `bauen` übergeben. Bei einer bestehenden Tafel den Schlüssel `ab` im Block `#bk-einstellungen` ändern (`<` als `\u003c` schreiben) und `runde` ausführen.
4. Das AB prüfen: `tafel.html` mit Playwright in `editor.html` öffnen, oben auf den Tab des Arbeitsblatts klicken, Bildschirmfoto ansehen.

**Typen:** `ueber` Zwischenüberschrift, `text` (mit `art` frei, kasten, aufgabe, merke, zitat, warn oder schreib), `karten`, `check`, `ordnen`, `zuordnen`, `sortieren`, `linie`, `mindmap`, `tabelle`, `bild`, `timer`, `qr`, `kdia`, `audio`, `video` (nur YouTube), `geo`, `graph`, `koord`, `tipps`, `sb` Satzbausteine, `samml` Sammlung oder Wortspeicher, `noten` Noten (`at` = die `data-`Angaben des Elements „Noten“ ohne `data-`, `fs` = Notengröße, etwa 22; Anhören geht über einen Abspieler, angetippte Lücken zeigen die Lösung). `"samml":1` an einem Baustein nimmt ihn in die Sammlung auf.

**Im Text möglich:** Lücken `<span class="luecke">`, Hilfen `<span class="hilfe">`, Fachbegriffe `<span class="fb" data-def="…">`, Links `<a href="https://…">`.

**Geht im AB nicht:** Links zu Folien, Wippe, Achsenkreuz, Wirkungsgefüge, Zeichnen, Formen, eigene Videodateien. Weglassen und der Lehrkraft nennen.

Dasselbe Bild bekommt in Tafel und AB dieselbe Bildbeschreibung.
