#!/usr/bin/env python3
"""Baut ein Arbeitsblatt zum Ausdrucken (InTafel-Dokument, A4) aus einer JSON-Datei.

  python3 blatt.py ORDNER BLATT.json AUSGABE.html [TAFEL.html]
      ORDNER ist der Arbeitsordner, in dem "intafel.py laden" den Editor abgelegt hat.
      Ohne TAFEL.html entsteht eine Datei nur mit dem Blatt, sonst kommt es zu dieser Tafel dazu.
      Ein Blatt mit gleichem Namen wird ersetzt. Zeigt eine Folie das Blatt (Element „Dokument“ mit
      data-dok="Name des Blatts"), wird es dort eingesetzt. Zu jeder Seite entsteht ein Vorschaubild,
      für das Schülerblatt (AUSGABE-blatt-1.png) und das Lösungsblatt (AUSGABE-loesung-1.png).

Das Format von BLATT.json steht in references/arbeitsblatt-papier.md.
"""
import base64, glob, html, io, json, os, re, shutil, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import intafel as it

VORLAGE = os.path.join(HIER, 'blatt-vorlage.json')
TEXTBREITE = 17.7  # cm zwischen den Seitenrändern
LEER = 'v2AbsatzLeerze'  # Formatvorlage der kleinen Leerzeile zwischen den Teilen
TYPEN = ('einleitung', 'material', 'aufgabe', 'aufgaben', 'tabelle', 'bild', 'schreiblinien', 'wortspeicher', 'element', 'seitenumbruch')


# ---------- Text und Absätze ----------

AUSZEICHNUNG = re.compile(r'\$\$(?P<formel>.+?)\$\$|\[\[(?P<fach>.+?)\]\]|\{\{(?P<loesung>.+?)\}\}|\*\*(?P<fett>.+?)\*\*|\*(?=\S)(?P<kursiv>.+?)(?<=\S)\*')


def inline(text, fett=False):
    """**fett**, *kursiv*, {{Lösungswort}}, [[Fachbegriff]], $$Formel$$ und Zeilenumbrüche in Teile des Dokuments übersetzen"""
    teile = []

    def dazu(stueck, *marken):
        marken = dict.fromkeys((['fett'] if fett else []) + list(marken))
        for i, zeile in enumerate(stueck.split('\n')):
            if i:
                teile.append({'type': 'br'})
            if zeile:
                teile.append({'type': 'text', 'text': zeile, 'marks': [{'type': m} for m in marken]})

    ende = 0
    for m in AUSZEICHNUNG.finditer(text):
        dazu(text[ende:m.start()])
        if m.lastgroup == 'formel':
            teile.append({'type': 'formel', 'attrs': {'t': m['formel']}})
        else:
            dazu(m[m.lastgroup], m.lastgroup)
            if m.lastgroup == 'fach':
                teile[-1]['marks'][-1] = {'type': 'zeichen', 'attrs': {'k': 'fach'}}
        ende = m.end()
    dazu(text[ende:])
    return teile


def absatz(stil, text='', fett=False, **angaben):
    knoten = {'type': 'absatz', 'attrs': {'stil': stil, **angaben}}
    inhalt = inline(str(text), fett)
    if inhalt:
        knoten['content'] = inhalt
    return knoten


def tipps(block):
    return {'tp': block['tipps']} if block.get('tipps') else {}


# ---------- Bausteine ----------

def bilddaten(block):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit('Pillow fehlt. Zuerst ausführen: pip install pillow')
    daten = open(block['bild'], 'rb').read()
    bild = Image.open(io.BytesIO(daten))
    if bild.format not in ('PNG', 'JPEG', 'GIF', 'WEBP'):
        puffer = io.BytesIO()
        bild.save(puffer, 'PNG')
        daten, bild = puffer.getvalue(), Image.open(puffer)
    return {'src': 'data:image/%s;base64,%s' % (bild.format.lower(), base64.b64encode(daten).decode()),
            'b': min(block.get('breite_cm', 12), TEXTBREITE), 'v': bild.height / bild.width, 'alt': block.get('alt', '')}


def bild(block):
    return {'type': 'bild', 'attrs': {**bilddaten(block), 'al': block.get('ausrichtung', 'links')}}


def tabelle(block):
    klein = {'pt': 7} if block.get('klein') else {}
    zeilen = [(True, block['kopf'])] if block.get('kopf') else []
    zeilen += [(False, z) for z in block['zeilen']]
    inhalt = []
    for kopf, zeile in zeilen:
        zellen = []
        for i, text in enumerate(zeile):
            fett = kopf or (i == 0 and block.get('erste_spalte_fett', False))
            zellen.append({'type': 'table_cell', 'content': [absatz('zelle', text, fett, al='mitte' if kopf else 'links', **klein)]})
        inhalt.append({'type': 'table_row', 'attrs': {'h': None if kopf else block.get('zeilenhoehe_cm')}, 'content': zellen})
    return {'type': 'table', 'attrs': {'br': block.get('spaltenbreiten')}, 'content': inhalt}


def element(block, nummer):
    """Ein Element der Tafel (HTML aus dem Katalog), auf die Blattbreite verkleinert"""
    if '…gekürzt…' in block['html']:
        raise SystemExit('Gekürzte Bilddaten aus "zeig" übernommen: Bild neu einsetzen')
    m = re.search(r'width:\s*([\d.]+)px', block['html'])
    if not m:
        raise SystemExit('Das Element braucht width und height in px im style')
    breite = min(block.get('breite_cm', 16.5), TEXTBREITE)
    daten = {'id': 'e%d' % nummer, 'h': block['html'], 'k': breite / float(m[1])}
    if block.get('auf_papier'):
        daten['vg'] = block['auf_papier']
    return {'type': 'bild', 'attrs': {'typ': 'el', 'b': breite, 'v': .6, 'daten': daten}}


class Blatt:
    """Sammelt die Teile des Dokuments, zählt Material und Aufgaben und setzt die Abstände"""

    def __init__(self):
        self.teile = []
        self.umlauf = []       # Bilder, neben denen der Text läuft: erst nach dem Umbruch platzierbar
        self.stufe = {}
        self.gruppe = 0        # Nummer der laufenden Gruppe mit Stufen
        self.material = self.aufgabe = self.aufgabe_vorher = 0

    def dazu(self, knoten):
        knoten.setdefault('attrs', {}).update(self.stufe)
        self.teile.append(knoten)

    def abstand(self):
        if self.teile and self.teile[-1]['attrs'].get('stil') != LEER:
            self.dazu(absatz(LEER))

    def quelle(self, block):
        q = block.get('quelle')
        if q:
            self.dazu(absatz('quelle', q if q.startswith('Quelle') else 'Quelle: ' + q))

    def stufe_setzen(self, block, davor):
        neu, alt = block.get('stufe'), (davor or {}).get('stufe')
        if not neu:
            self.stufe = {}
            return
        if not alt:
            self.gruppe += 1
            self.aufgabe_vorher = self.aufgabe
        elif alt != neu:
            self.aufgabe = self.aufgabe_vorher  # jede Stufe zählt ihre Aufgaben gleich
        self.stufe = {'nv': str(neu), 'ng': 'g%d' % self.gruppe}

    def block(self, b, danach):
        typ = b['typ']
        if typ == 'einleitung':
            for a in b['absaetze']:
                self.dazu(absatz('einl', a))
            self.abstand()
        elif typ == 'material':
            self.material += 1
            nr = b.get('nr', self.material)
            self.abstand()
            self.dazu(absatz('material', b['titel'], nr=None if nr == self.material else str(nr)))
            self.material = nr
            for a in b.get('absaetze', []):
                self.dazu(absatz('v1Textbody', a))
            if 'bild' in b and b.get('umlauf'):
                if self.gruppe:
                    raise SystemExit('Bild mit umlauf nicht hinter Blöcken mit stufe: Die Fassungen sind verschieden lang.')
                self.umlauf.append({**bilddaten(b), 'i': len(self.teile), 'quelle': b.get('quelle', '')})
                return
            if 'bild' in b:
                self.dazu(bild(b))
            if 'tabelle' in b:
                self.dazu(tabelle(b['tabelle']))
            if 'html' in b:
                self.dazu(element(b, len(self.teile)))
            self.quelle(b)
            self.abstand()
        elif typ == 'aufgabe':
            self.abstand()
            teil = b.get('teil')
            if teil != 'weiter':
                self.aufgabe += 1
            nr = b.get('nr', self.aufgabe)
            self.dazu(absatz('aufgabe', b['text'], teil=teil, nr=None if teil or nr == self.aufgabe else str(nr), **tipps(b)))
            self.aufgabe = nr
            if danach not in ('tabelle', 'schreiblinien', 'bild', 'element'):
                self.abstand()
        elif typ == 'aufgaben':
            self.abstand()
            kopf = absatz('ue2', 'Aufgaben:', pt=11)
            kopf['content'][0]['marks'] = [{'type': 'zeichen', 'attrs': {'k': 'z1'}}]
            self.dazu(kopf)
            liste = [a if isinstance(a, dict) else {'text': a} for a in b['aufgaben']]
            self.dazu({'type': 'liste', 'attrs': {'art': 'zahl'},
                       'content': [{'type': 'punkt', 'content': [absatz('li', a['text'], **tipps(a))]} for a in liste]})
            self.abstand()
        elif typ == 'schreiblinien':
            loesung = b.get('loesung', [])
            for i in range(max(b.get('anzahl', 4), len(loesung))):
                self.dazu({'type': 'linie', 'attrs': {'h': .9, 't': loesung[i] if i < len(loesung) else None}})
            self.abstand()
        elif typ == 'wortspeicher':
            self.abstand()
            self.dazu({'type': 'inhalt', 'attrs': {'art': 'wort'}})  # füllt InTafel aus den [[Fachbegriffen]] im Text
            self.abstand()
        elif typ == 'seitenumbruch':
            self.dazu({'type': 'umbruch', 'attrs': {}})
        else:
            self.dazu(tabelle(b) if typ == 'tabelle' else bild(b) if typ == 'bild' else element(b, len(self.teile)))
            self.quelle(b)
            self.abstand()


def kopfzeile(vorlage, k):
    """Links Ober- und Unterthema, rechts Fach, Kürzel, Klasse und Datum. Als Felder, damit sie in InTafel änderbar
    bleiben. Was fehlt, fällt weg."""
    k = {'kürzel': k.get('kuerzel'), **k}
    links = [n for n in ('Oberthema', 'Unterthema') if k.get(n.lower())]
    rechts = [n for n in ('Fach', 'Kürzel', 'Klasse') if k.get(n.lower())]
    vorlage['felder'] = [{'n': n, 'w': str(k[n.lower()])} for n in links + rechts]
    vorlage['kopf']['l'] = '\n'.join('{%s}' % n for n in links)
    vorlage['kopf']['r'] = '\n'.join([', '.join('{%s}' % n for n in rechts)] * bool(rechts) + ['Datum: ________________'])


AUSGABE = {'erklaerungen': ('fba', ('kasten', 'unten', 'linien', 'ohne')), 'tipps': ('tpa', ('blatt', 'unter', 'ende', 'ohne'))}


def hilfen(vorlage, angaben):
    """Fachbegriffe mit Erklärung, Ausgabe von Erklärungen und Tipps, Lesehilfe"""
    if angaben.get('fachbegriffe'):
        vorlage['fbm'] = [{'w': f['wort'], 'd': f['erklaerung'], **({'x': f['auch']} if f.get('auch') else {})} for f in angaben['fachbegriffe']]
    for name, (feld, werte) in AUSGABE.items():
        if angaben.get(name):
            if angaben[name] not in werte:
                raise SystemExit('%s: %r gibt es nicht. Möglich: %s' % (name, angaben[name], ', '.join(werte)))
            vorlage[feld] = {'a': angaben[name]}
    lh = angaben.get('lesehilfe')
    if lh:
        if lh.get('silben') not in (None, 'farbe', 'bogen', 'nurfarbe'):
            raise SystemExit('lesehilfe: silben ist farbe (Farbe und Bögen), bogen oder nurfarbe')
        werte = {'sil': lh.get('silben'), 'silf': 'grau' if lh.get('grau') else None, 'ws': lh.get('wortabstand'),
                 'bs': lh.get('buchstabenabstand'), 'x': lh.get('trennung'), 'nv': str(lh['stufe']) if lh.get('stufe') else None}
        vorlage['lh'] = {k: v for k, v in werte.items() if v}


def dokument(angaben):
    """Aus den Angaben der JSON-Datei: Name, fertiges InTafel-Dokument und die Bilder mit Textumlauf"""
    vorlage = json.load(open(VORLAGE, encoding='utf-8'))
    name = re.sub(r'[\\/:*?"<>|]', '', angaben.get('name') or angaben['titel']).strip()
    vorlage['name'] = name
    kopfzeile(vorlage, angaben.get('kopfzeile', {}))
    hilfen(vorlage, angaben)
    blatt, bloecke = Blatt(), angaben['bloecke']
    for i, b in enumerate(bloecke):
        if b.get('typ') not in TYPEN:
            raise SystemExit('Block %d: unbekannter typ %r. Möglich: %s' % (i + 1, b.get('typ'), ', '.join(TYPEN)))
        blatt.stufe_setzen(b, bloecke[i - 1] if i else None)
        try:
            blatt.block(b, bloecke[i + 1].get('typ') if i + 1 < len(bloecke) else None)
        except KeyError as e:
            raise SystemExit('Block %d (%s): Das Feld %s fehlt' % (i + 1, b['typ'], e))
    while blatt.teile and blatt.teile[-1]['attrs'].get('stil') == LEER:
        blatt.teile.pop()
    inhalt = [absatz('ue1', angaben['titel'])] + blatt.teile
    return name, {'typ': 'intafel-dokument', 'version': 1, 'name': name,
                  'doc': {'type': 'doc', 'attrs': {'o': vorlage}, 'content': inhalt}}, blatt.umlauf


# ---------- In InTafel öffnen, Bilder platzieren, drucken, speichern ----------

# Setzt ein Bild mit Textumlauf unter den Block Nummer u.i. Passt es nicht mehr auf die Seite, kommt davor ein
# Seitenumbruch hinein. Gibt 1 zurück, wenn dadurch ein Block mehr im Dokument steht.
UMLAUF = """u => {
  const t = DOK.t, view = t.view, MM = 96 / 25.4;
  for (let runde = 0; runde < 2; runde++) {
    t.rechnen();
    let pos = 0;
    view.state.doc.forEach((n, o, i) => { if (i === u.i) pos = o });
    const blatt = document.querySelector('.blatt').getBoundingClientRect(), block = view.nodeDOM(pos).getBoundingClientRect();
    const hoehe = t.L.G.P, o = t.oKopie(t.O()), unten = (block.bottom - blatt.top) / t.zoom;
    const seite = Math.floor((unten - 2) / hoehe) + 1, y = (unten - (seite - 1) * hoehe) / MM + 1;
    if (!runde && y + u.b * 10 * u.v + 6 > 297 - o.rand.u) {
      view.dispatch(view.state.tr.insert(pos, t.N.umbruch.create()));
      u.i++; u.neu = 1;
      continue;
    }
    o.objekte.push({id: 'u' + u.i, typ: 'bild', src: u.src, alt: u.alt, quelle: u.quelle, umlauf: 'rechts',
      seite, x: o.rand.l, y: +y.toFixed(1), b: u.b * 10, v: u.v});
    view.dispatch(view.state.tr.setDocAttribute('o', o));
    t.rechnen();
    return u.neu || 0;
  }
}"""
DRUCK = """loesung => {
  const t = DOK.t, view = t.view, stufen = t.fassN(view.state.doc);
  if (stufen) return t.fassHtml([...Array(stufen)].map((_, i) => i + 1), loesung, 'Vorschau', false);
  return t.blobsZurueck(t.druckHtml(view, {...t.L, o: {...t.L.o, loesung}}, 'Vorschau', false, t.zoom));
}"""
ALTES_WEG = "n => { const d = DOK.t.doks(), i = d.findIndex(x => x.name === n); return i >= 0 ? d.splice(i, 1)[0].id : null }"
KENNUNG = "n => DOK.t.doks().find(d => d.name === n).id"


def auf_folien(ordner, datei, name, neu, alt):
    """Das Element „Dokument“ auf einer Folie nennt sein Blatt zuerst mit dem Namen. InTafel braucht die Kennung des Blatts,
    und die ist nach jedem Bau neu. Danach einmal öffnen und speichern, damit InTafel die Seiten für das Board ablegt."""
    anzahl = 0

    def tausch(m):
        nonlocal anzahl
        if html.unescape(m[1]) not in (name, alt):
            return m[0]
        anzahl += 1
        return 'data-dok="%s"' % neu

    text = re.sub(r'data-dok="([^"]*)"', tausch, open(datei, encoding='utf-8').read())
    if anzahl:
        open(datei, 'w', encoding='utf-8').write(text)
        it.runde(os.path.join(ordner, 'editor.html'), datei, datei)
    print('Auf der Tafel zu öffnen:', anzahl, 'mal')


def vorschau(browser, pg, stamm, tmp):
    bilder = []
    for loesung, art in ((False, 'blatt'), (True, 'loesung')):
        seite, pdf = os.path.join(tmp, art + '.html'), os.path.join(tmp, art + '.pdf')
        open(seite, 'w', encoding='utf-8').write(pg.evaluate(DRUCK, loesung))
        druck = browser.new_page()
        druck.goto('file://' + seite)
        druck.wait_for_timeout(500)
        druck.pdf(path=pdf, prefer_css_page_size=True, print_background=True)
        druck.close()
        ziel = '%s-%s' % (stamm, art)
        for alt in glob.glob(glob.escape(ziel) + '-*.png'):
            os.remove(alt)
        if shutil.which('pdftoppm'):
            subprocess.run(['pdftoppm', '-r', '80', '-png', pdf, ziel], check=True)
            bilder += sorted(glob.glob(glob.escape(ziel) + '-*.png'))
        else:  # ohne poppler: das PDF selbst ansehen
            bilder.append(shutil.copy(pdf, ziel + '.pdf'))
    return bilder


def bauen(ordner, quelle, aus, tafel=None):
    name, dok, umlauf = dokument(json.load(open(quelle, encoding='utf-8')))
    o = dok['doc']['attrs']['o']
    if ({'fbm', 'fba', 'tpa', 'lh'} & set(o) or '"tp":' in json.dumps(dok) or '"wort"' in json.dumps(dok)) and \
            'function fblMisch' not in open(os.path.join(ordner, 'editor.html'), encoding='utf-8').read():
        raise SystemExit('Fachbegriffe, Wortspeicher, Tipps und Lesehilfe auf dem Blatt kann diese ältere Fassung von InTafel noch nicht. '
                         'Mit "intafel.py laden ORDNER" die mitgelieferte nehmen.')
    tmp = tempfile.mkdtemp()
    datei = os.path.join(tmp, name + '.dokument.json')
    json.dump(dok, open(datei, 'w', encoding='utf-8'), ensure_ascii=False)
    alt = it.KEY.search(open(tafel, encoding='utf-8').read()) if tafel else None
    with it.sync_playwright() as p:
        browser, pg, fehler = it.seite(p, os.path.join(ordner, 'editor.html'))
        if tafel:
            it.oeffnen(pg, tafel)
            vorher = pg.evaluate(ALTES_WEG, name.replace('_', ' '))
            pg.set_input_files('#dokIn', datei)
        else:
            pg.set_input_files('#dateiIn', datei)
        pg.wait_for_timeout(2500)
        if not pg.evaluate('!!DOK.t.view'):
            raise SystemExit('InTafel konnte das Blatt nicht öffnen: ' + pg.evaluate("document.querySelector('#toast').textContent"))
        pg.evaluate('DOK.t.elFertig(true)')
        mehr = 0
        for u in umlauf:
            u['i'] += mehr  # Block 0 ist der Titel, deshalb zeigt i schon auf den Block vor dem Bild
            mehr += pg.evaluate(UMLAUF, u)
        pg.wait_for_timeout(500)
        print('Seiten:', pg.evaluate('DOK.t.L.n'), '| Blätter in der Datei:', ', '.join(pg.evaluate('DOK.t.doks().map(d => d.name)')))
        bilder = vorschau(browser, pg, os.path.splitext(aus)[0], tmp)
        if tafel:
            pg.evaluate("DOK.teilAuf('t')")
            pg.wait_for_timeout(500)
            kennung = pg.evaluate(KENNUNG, name.replace('_', ' '))
        it.speichern(pg, aus)
        browser.close()
    if it.KEY.search(open(aus, encoding='utf-8').read()):
        it.kennung(aus, alt[2] if alt else 'blatt-' + os.urandom(4).hex())
    if tafel:
        auf_folien(ordner, aus, name.replace('_', ' '), kennung, vorher)
    print('Fehler im Editor:', fehler or 'keine')
    print('gespeichert:', aus)
    print('Vorschau:', *bilder)


if __name__ == '__main__':
    if len(sys.argv) in (4, 5):
        bauen(*sys.argv[1:])
    else:
        print(__doc__)
