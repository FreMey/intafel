#!/usr/bin/env python3
"""Werkzeug des Skills intafel: verbindet Claude mit dem Editor InTafel (https://intafel.de).

  python3 intafel.py laden ORDNER [DATEI]
      legt ORDNER/editor.html an: den Editor aus dem Skillpaket oder DATEI (von der Lehrkraft angehängt)
  python3 intafel.py holen ORDNER
      legt ORDNER/bk an: vorlage.html (Grundgerüst), bausteine.html + bausteine.json (Katalog: jede Folienart und
      jedes Element), beispiel.html (Beispieltafel mit jeder Funktion und einem Arbeitsblatt). Für die mitgelieferte
      Version sofort, für eine neuere Version etwa 3 bis 4 Minuten.
  python3 intafel.py zeig ORDNER [NAME ...]
      gibt das HTML der passenden Folien aus Katalog und Beispieltafel aus, ohne NAME das Verzeichnis
  python3 intafel.py bauen ORDNER FOLIEN.html AUSGABE.html --titel "..." --key tafel-thema-9 [--design Standard] [--ab ab.json]
      setzt die <section>-Folien ins Grundgerüst, prüft sie durch Öffnen und Speichern in InTafel, setzt das Design
  python3 intafel.py dazu ORDNER TAFEL.html FOLIEN.html AUSGABE.html
      hängt weitere <section>-Folien an eine bestehende Tafel an, etwa die nächste Stunde einer Einheit
  python3 intafel.py runde ORDNER TAFEL.html AUSGABE.html [DESIGN]
      dasselbe für eine bestehende Tafel, sie behält ohne DESIGN ihr Aussehen
  python3 intafel.py test TAFEL.html BILDORDNER
      Bildschirmfoto jeder Folie, Skriptfehler, und Rahmentest (blättert beim Antippen eines Elements nichts um?)
"""
import sys, os, re, json, glob, shutil, tempfile, argparse, html
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit('Playwright fehlt. Zuerst ausführen: pip install playwright (falls nötig mit --break-system-packages)')

HIER = os.path.dirname(os.path.abspath(__file__))
BEIGELEGT = os.path.join(HIER, '..', 'assets', 'intafel.html')
KATALOG = os.path.join(HIER, '..', 'assets', 'katalog')


def chrome():
    wege = [os.environ.get('CHROME_PATH') or '', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/opt/pw-browsers/chromium']
    for muster in ('/opt/pw-browsers/chromium-*/chrome-linux*/chrome', os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')):
        wege += sorted(glob.glob(muster), reverse=True)
    return next((w for w in wege if os.path.isfile(w)), None)


def browser(p):
    try:
        return p.chromium.launch()
    except Exception:
        weg = chrome()
        if not weg:
            raise SystemExit('Kein Chromium gefunden. Ohne Browser kann der Skill keine Tafel prüfen.')
        return p.chromium.launch(executable_path=weg)


def version(text):
    m = re.search(r"const BK_VERSION='([\d.]+)'", text)
    return m.group(1) if m else None


def laden(ordner, datei=None):
    os.makedirs(ordner, exist_ok=True)
    ziel = os.path.join(ordner, 'editor.html')
    beigelegt = open(BEIGELEGT, encoding='utf-8').read()
    if datei in (None, 'mitgeliefert'):
        text, woher = beigelegt, 'Skillpaket'
    else:
        text, woher = open(datei, encoding='utf-8').read(), 'angehängte Datei'
        if not version(text):
            raise SystemExit('Die angehängte Datei ist nicht der Editor InTafel (index.html von intafel.de).')
    open(ziel, 'w', encoding='utf-8').write(text)
    print('InTafel', version(text), '| Quelle:', woher, '|', ziel)


def seite(p, bk):
    b = browser(p)
    pg = b.new_page(viewport={'width': 1700, 'height': 1000}, accept_downloads=True)
    fehler = []
    pg.on('pageerror', lambda e: fehler.append(str(e)))
    pg.goto('file://' + os.path.abspath(bk))
    pg.wait_for_timeout(600)
    return b, pg, fehler


def klick(pg, sel):
    # Knöpfe im Datei-Menü sind versteckt: direkt per Skript auslösen
    pg.evaluate('s => document.querySelector(s).click()', sel)


def speichern(pg, ziel):
    klick(pg, '#bSpeichern')
    # Liegt ein Dokument auf einer Folie, zeichnet InTafel vorher dessen Elemente, das kann etwas dauern
    pg.wait_for_selector('#dSpeichern.auf', timeout=120000)
    pg.wait_for_timeout(300)
    with pg.expect_download() as dl:
        klick(pg, '#sLos')
    dl.value.save_as(ziel)


def oeffnen(pg, datei):
    pg.set_input_files('#dateiIn', datei)
    pg.wait_for_timeout(1500)
    if not pg.evaluate("!document.getElementById('leer').classList.contains('auf')"):
        raise SystemExit('InTafel konnte die Tafel nicht öffnen: ' + pg.evaluate("document.getElementById('hinweis').textContent"))


def vorlage_text(pg, bk):
    t = open(bk, encoding='utf-8').read()
    m = re.search(r'const VORLAGE=("(?:[^"\\]|\\.)*");', t)
    if not m:
        raise SystemExit('Grundgerüst im Editor nicht gefunden')
    return pg.evaluate('() => ' + m.group(1))


def design(pg, name):
    klick(pg, '#bDesign'); pg.wait_for_timeout(500)
    namen = pg.eval_on_selector_all('#designInhalt .themes button.th b', 'e=>e.map(x=>x.textContent)')
    if name not in namen:
        raise SystemExit('Design nicht gefunden: %s. Möglich: %s' % (name, ', '.join(namen)))
    pg.evaluate("n=>[...document.querySelectorAll('#designInhalt .themes button.th')].find(x=>x.querySelector('b').textContent===n).click()", name)
    pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelector('#dDesign').classList.remove('auf')")


EINST = re.compile(r'(<script[^>]*id="bk-einstellungen"[^>]*>)(.*?)(</script>)', re.S)
einst_text = lambda e: json.dumps(e, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
KEY = re.compile(r'''const KEY=(["'])(.*?)\1''')


def kennung(datei, key):
    """Setzt die Kennung, unter der der Browser die Eingaben dieser Tafel speichert (InTafel bis 1.6.4 macht daraus
    beim erneuten Speichern immer "tafel", dann teilen sich alle Tafeln ihre Eingaben)."""
    t = open(datei, encoding='utf-8').read()
    t, n = KEY.subn("const KEY='%s'" % key, t, count=1)
    t, m = EINST.subn(lambda x: x.group(1) + einst_text({**json.loads(x.group(2)), 'key': key}) + x.group(3), t, count=1)
    if n != 1 or m != 1:
        raise SystemExit('Kennung der Tafel konnte nicht gesetzt werden')
    open(datei, 'w', encoding='utf-8').write(t)


def runde(bk, tafel, aus, stil=None):
    alt = KEY.search(open(tafel, encoding='utf-8').read())
    key = alt.group(2) if alt and re.fullmatch(r'[\w-]+', alt.group(2)) and alt.group(2) != 'tafel' else 'tafel-' + os.urandom(4).hex()
    with sync_playwright() as p:
        b, pg, fehler = seite(p, bk)
        oeffnen(pg, tafel)
        if stil:
            # Bausteine im Katalog tragen das Design neuer Tafeln (seit InTafel 1.7.3 „Standard“), erst danach ersetzt InTafel ihre Farben
            grund = 'Standard' if tuple(map(int, (version(open(bk, encoding='utf-8').read()) or '0').split('.'))) >= (1, 7, 3) else 'Schlicht'
            design(pg, grund)
            if stil not in (grund, 'Standard'):
                design(pg, stil)
        speichern(pg, aus)
        b.close()
    kennung(aus, key)
    if fehler:
        print('Fehler im Editor:', fehler)
    print('gespeichert:', aus)


def holen(bk, ziel, neu=False):
    os.makedirs(ziel, exist_ok=True)
    if not neu and version(open(bk, encoding='utf-8').read()) == version(open(BEIGELEGT, encoding='utf-8').read()):
        shutil.copytree(KATALOG, ziel, dirs_exist_ok=True)
        print('fertig (mitgelieferter Katalog):', ziel)
        return
    tmp = os.path.join(tempfile.mkdtemp(), 'vorlage_roh.html')
    index = []
    with sync_playwright() as p:
        b, pg, fehler = seite(p, bk)
        open(tmp, 'w', encoding='utf-8').write(vorlage_text(pg, bk))
        oeffnen(pg, tmp)
        speichern(pg, os.path.join(ziel, 'vorlage.html'))
        # Katalog: neue Tafel, jede Folienart und jedes Element auf eigener Folie
        klick(pg, '#bNeu'); pg.wait_for_timeout(200); klick(pg, '#bNeu'); pg.wait_for_timeout(800)
        n = pg.locator('#fliste li[data-i]').count()
        index += [{'folie': i + 1, 'art': 'Startfolie'} for i in range(n)]

        def neue_folie(name):
            pg.click('#fliste li.neu'); pg.wait_for_timeout(300)
            pg.click(f'#fKarten button:has(b:text-is("{name}"))'); pg.wait_for_timeout(700)
            if pg.is_visible('#dVar'):
                pg.click('#vKarten button >> nth=0'); pg.wait_for_timeout(700)
            return pg.locator('#fliste li[data-i]').count()

        pg.click('#fliste li.neu'); pg.wait_for_timeout(300)
        folien = pg.eval_on_selector_all('#fKarten button:not([disabled]) b', 'e=>e.map(x=>x.textContent)')
        klick(pg, '#dFolie [data-zu]')
        for f in folien:
            pg.click('#fliste li.neu'); pg.wait_for_timeout(300)
            pg.click(f'#fKarten button:has(b:text-is("{f}"))'); pg.wait_for_timeout(700)
            varis = pg.eval_on_selector_all('#dVar.auf #vKarten button b', 'e=>e.map(x=>x.textContent)')
            if varis:
                pg.click('#vKarten button >> nth=0'); pg.wait_for_timeout(700)
            index.append({'folie': pg.locator('#fliste li[data-i]').count(), 'art': 'Folie', 'name': f, 'darstellung': varis[0] if varis else None})

        def elemente():
            pg.click('#wMehr'); pg.wait_for_timeout(400)
            namen = pg.eval_on_selector_all('#eKarten .karten button:not([disabled]) b', 'e=>e.map(x=>x.textContent)')
            klick(pg, '#dElem [data-zu]')
            schnell = pg.eval_on_selector_all('#werkzeug .schnellbox button:not([hidden]):not([disabled])', 'e=>e.map(x=>x.dataset.n)')
            return [('schnell', s) for s in schnell] + [('dialog', s) for s in namen if '…' not in s]

        liste = None
        for f in ['Leere Folie']:
            neue_folie(f)
            liste = elemente()
        for wo, name in liste:
            # Varianten zählen
            def starten():
                if wo == 'schnell':
                    pg.click(f'#werkzeug .schnellbox button[data-n="{name}"]')
                else:
                    pg.click('#wMehr'); pg.wait_for_timeout(300)
                    pg.click(f'#eKarten .karten button:has(b:text-is("{name}"))')
                pg.wait_for_timeout(500)
            neue_folie('Leere Folie'); starten()
            varis = pg.eval_on_selector_all('#dVar.auf #vKarten button b', 'e=>e.map(x=>x.textContent.replace(" (Standard)",""))')
            if not varis and pg.is_visible('#ctx'):
                # Ausklappmenü mit Darstellungen (z. B. Text, Ordnen): jede Darstellung auf eine eigene Folie
                menue = pg.eval_on_selector_all('#ctx > button', 'e=>e.map(x=>({t:x.innerText.split("\\n")[0].replace("Standard","").trim(),sub:!!x.querySelector(".pfeilr")}))')
                for j, v in enumerate(menue):
                    if v['sub'] or '…' in v['t']:
                        continue
                    if not pg.is_visible('#ctx'):
                        neue_folie('Leere Folie'); starten()
                    pg.click(f'#ctx > button >> nth={j}'); pg.wait_for_timeout(800)
                    if pg.is_visible('#dVar'):
                        pg.click('#vKarten button >> nth=0'); pg.wait_for_timeout(700)
                    pg.keyboard.press('Escape')
                    index.append({'folie': pg.locator('#fliste li[data-i]').count(), 'art': 'Element', 'name': name, 'darstellung': v['t']})
                continue
            if not varis:
                pg.wait_for_timeout(500)
                index.append({'folie': pg.locator('#fliste li[data-i]').count(), 'art': 'Element', 'name': name, 'darstellung': None})
                continue
            for j, v in enumerate(varis):
                if 'einbauen' in v:
                    continue
                if j > 0:
                    neue_folie('Leere Folie'); starten()
                pg.click(f'#vKarten button >> nth={j}'); pg.wait_for_timeout(800)
                index.append({'folie': pg.locator('#fliste li[data-i]').count(), 'art': 'Element', 'name': name, 'darstellung': v})
        pg.keyboard.press('Escape')
        pg.fill('#titelIn', 'Bausteine von InTafel')
        speichern(pg, os.path.join(ziel, 'bausteine.html'))
        b.close()
        b, pg, f2 = seite(p, bk)
        fehler += f2
        pg.click('#lBeispiel'); pg.wait_for_timeout(2500)
        speichern(pg, os.path.join(ziel, 'beispiel.html'))
        b.close()
    json.dump(index, open(os.path.join(ziel, 'bausteine.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if fehler:
        print('Fehler im Editor:', fehler)
    print('fertig:', ziel, '|', len(index), 'Folien im Katalog')


def folien(text):
    return re.findall(r'<section\b.*?</section>', text, flags=re.S)


def zeig(ordner, namen):
    lies = lambda n: open(os.path.join(ordner, 'bk', n), encoding='utf-8').read()
    kat = folien(lies('bausteine.html'))
    alle = []
    for x in json.loads(lies('bausteine.json')):
        name = ' / '.join(t for t in (x.get('name') or x['art'], x.get('darstellung')) if t)
        alle.append(('Katalog', name, kat[x['folie'] - 1]))
    for s in folien(lies('beispiel.html')):
        m = re.search(r'data-t="([^"]*)"', s)
        alle.append(('Beispiel', html.unescape(m.group(1)) if m else '', s))
    if not namen:
        for wo in ('Katalog', 'Beispiel'):
            print(wo + ':', ' | '.join(n for w, n, _ in alle if w == wo))
        return
    for wort in namen:
        treffer = [a for a in alle if wort.lower() in a[1].lower()]
        if not treffer:
            print('Nichts gefunden zu', wort)
        for wo, n, s in treffer:
            print('=====', wo + ':', n)
            print(re.sub(r'data:[\w/+.-]+;base64,[A-Za-z0-9+/=]{80,}', 'data:…gekürzt…', s))


def neue_folien(quelle, davor=()):
    neu = folien(open(quelle, encoding='utf-8').read())
    if not neu:
        raise SystemExit('Keine <section>-Folien in ' + quelle)
    if any('…gekürzt…' in s for s in neu):
        raise SystemExit('Gekürzte Bilddaten aus "zeig" übernommen: Bild neu einsetzen')
    # Gleiche data-id heißt gleiche Eingaben, gewollt nur bei der zweiten Runde von „Sammeln“ (data-gl="1")
    alle = [m for m in re.findall(r'<[^>]*\sdata-id="[^"]*"[^>]*>', ''.join([*davor, *neu])) if 'data-gl="1"' not in m]
    ids = [re.search(r'\sdata-id="([^"]*)"', m)[1] for m in alle]
    doppelt = sorted({i for i in ids if ids.count(i) > 1})
    if doppelt:
        raise SystemExit('data-id mehrfach vergeben: ' + ', '.join(doppelt))
    return neu


def dazu(ordner, tafel, quelle, aus):
    t = open(tafel, encoding='utf-8').read()
    # nur die Folien am Stück ab der ersten, in den Skripten dahinter kommt <section> auch vor
    m = re.search(r'<section\b.*?</section>(?:\s*(?:<!--.*?-->\s*)*<section\b.*?</section>)*', t, flags=re.S)
    if not m:
        raise SystemExit('Keine Folien in ' + tafel)
    neu = neue_folien(quelle, [m.group(0)])
    roh = os.path.join(tempfile.mkdtemp(), 'roh.html')
    open(roh, 'w', encoding='utf-8').write(t[:m.end()] + '\n\n' + '\n\n'.join(neu) + t[m.end():])
    runde(os.path.join(ordner, 'editor.html'), roh, aus)
    print(len(neu), 'Folien angehängt')


def bauen(ordner, quelle, aus, titel, key, stil, ab):
    if not re.fullmatch(r'[a-z0-9-]+', key):
        raise SystemExit('--key nur aus Kleinbuchstaben, Ziffern und Bindestrichen')
    neu = neue_folien(quelle)
    t = open(os.path.join(ordner, 'bk', 'vorlage.html'), encoding='utf-8').read()
    a, z = t.index('<section'), t.rindex('</section>') + len('</section>')
    t = t[:a] + '\n\n'.join(neu) + t[z:]
    t = re.sub(r'<title>.*?</title>', lambda m: '<title>' + html.escape(titel) + '</title>', t, count=1, flags=re.S)
    t = t.replace("const KEY='tafel-vorlage'", "const KEY='%s'" % key, 1)

    def einst(m):
        e = json.loads(m.group(2))
        e['key'] = key
        if ab:
            e['ab'] = json.load(open(ab, encoding='utf-8'))
        return m.group(1) + einst_text(e) + m.group(3)
    t, n = EINST.subn(einst, t, count=1)
    if n != 1:
        raise SystemExit('Einstellungsblock im Grundgerüst nicht gefunden')
    roh = os.path.join(tempfile.mkdtemp(), 'roh.html')
    open(roh, 'w', encoding='utf-8').write(t)
    runde(os.path.join(ordner, 'editor.html'), roh, aus, stil)
    n = len(folien(open(aus, encoding='utf-8').read()))
    print(n, 'Folien' if n == len(neu) else 'Folien statt %d: Aufbau prüfen' % len(neu))


SEL = ('.flip,.deck,.quiz,.zkarte,.tipps,.kliste,.ord,.wq,.mm:not([data-folie]),.tmr button,.vid[data-src*="/"],.aud,.ampel,'
       '.koord,.fvor[data-dok],.luecke,.hknopf,.fb,.tab2 td.verd,.tab2 td.sym,.bildslot[data-zoom]')
ZEIG = """i=>{document.querySelector('#fl').onclick({target:document.querySelector('#fl [data-go="'+i+'"]')});document.querySelector('#mAuf').click()}"""
OHNE_BLATT = "[...document.querySelectorAll('.slide.on .fvor[data-dok]')].filter(v => !v.querySelector('.fvbild img')).map(v => v.dataset.dok)"
WO = "[...document.querySelectorAll('#stage>.slide')].findIndex(s=>s.classList.contains('on'))"


def test(tafel, bilder):
    os.makedirs(bilder, exist_ok=True)
    fehler, blaettert, fehlt = [], 0, 0
    with sync_playwright() as p:
        b = browser(p)
        pg = b.new_page(viewport={'width': 1600, 'height': 900})
        pg.on('pageerror', lambda e: fehler.append(str(e)))
        # Die Tafel läuft im Test in einem fremden Rahmen, wie bei einem veröffentlichten Artifact
        pg.route('http://tafel.test/**', lambda r: r.fulfill(path=tafel, content_type='text/html'))
        pg.route('http://rahmen.test/**', lambda r: r.fulfill(content_type='text/html', body='<iframe name="t" src="http://tafel.test/" style="position:fixed;inset:0;width:100%;height:100%;border:0"></iframe>'))
        pg.goto('http://rahmen.test/'); pg.wait_for_timeout(1500)
        f = pg.frame('t')
        f.evaluate('document.documentElement.requestFullscreen=()=>Promise.resolve()')
        pg.mouse.click(1596, 3)  # erster Klick schaltet ins Vollbild
        n = f.evaluate("document.querySelectorAll('#stage>.slide').length")
        for i in range(n):
            f.evaluate(ZEIG, i); pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(bilder, 'folie-%02d.png' % (i + 1)))
            for name in f.evaluate(OHNE_BLATT):
                fehlt += 1
                print('Folie', i + 1, 'zeigt ein Dokument, das nicht in der Datei ist:', name)
            e = f.locator('.slide.on').locator(SEL)
            for j in range(e.count()):
                f.evaluate(ZEIG, i)
                k = e.nth(j).bounding_box()
                if not k:
                    continue
                name = e.nth(j).get_attribute('class')
                pg.mouse.click(k['x'] + k['width'] / 2, k['y'] + k['height'] / 2); pg.wait_for_timeout(60)
                if f.evaluate(WO) != i:
                    blaettert += 1
                    print('Folie', i + 1, 'blättert beim Antippen:', name)
                pg.keyboard.press('Escape')
        b.close()
    print(n, 'Folien, Bilder in', bilder)
    print('Skriptfehler:', fehler or 'keine')
    print('Rahmentest:', blaettert, 'Fehler')
    if fehlt:
        print('Dokumente auf Folien:', fehlt, 'fehlen, das Blatt mit blatt.py dazubauen')


if __name__ == '__main__':
    a = sys.argv[1:]
    editor = lambda: os.path.join(a[1], 'editor.html')
    if a[:1] == ['laden'] and len(a) in (2, 3):
        laden(*a[1:])
    elif a[:1] == ['holen'] and len(a) == 2:
        holen(editor(), os.path.join(a[1], 'bk'))
    elif a == ['katalog-neu'] + a[1:2]:
        holen(editor(), os.path.join(a[1], 'bk'), neu=True)
    elif a[:1] == ['zeig'] and len(a) >= 2:
        zeig(a[1], a[2:])
    elif a[:1] == ['bauen']:
        q = argparse.ArgumentParser(prog='intafel.py bauen')
        for n in ('ordner', 'folien', 'aus'):
            q.add_argument(n)
        q.add_argument('--titel', required=True); q.add_argument('--key', required=True)
        q.add_argument('--design', default='Standard'); q.add_argument('--ab')
        o = q.parse_args(a[1:])
        bauen(o.ordner, o.folien, o.aus, o.titel, o.key, o.design, o.ab)
    elif a[:1] == ['dazu'] and len(a) == 5:
        dazu(*a[1:])
    elif a[:1] == ['runde'] and len(a) in (4, 5):
        runde(editor(), *a[2:])
    elif a[:1] == ['test'] and len(a) == 3:
        test(a[1], a[2])
    else:
        print(__doc__)
