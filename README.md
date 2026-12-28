# InTafel

InTafel macht aus deinem Tafelbild eine interaktive Tafel: Folien mit Karten zum Aufdecken, Zuordnen und Abstimmen, mit Timer, Bildern, Audio, Video und Mathe-Elementen. Gespeichert wird alles in einer einzigen HTML-Datei, die du am Smartboard oder Beamer im Browser zeigst.

**InTafel öffnen:** https://intafel.de

Es gibt nichts zu installieren und kein Konto. InTafel läuft komplett im Browser, deine Tafeln bleiben auf deinem Gerät.

## Was InTafel kann

- Folien mit Text, Listen, Bildern, Karten, Zuordnen, Zeichnen, Tabellen, Formen, Audio, Video und Timer
- Mathe: Formeln, Funktionsgraphen, Koordinatensysteme, Geometrie
- Mindmap und Wirkungsgefüge mit Plus und Minus an den Pfeilen, die Klasse kann im Unterricht ergänzen
- Lesehilfe (Silben, Abstände, OpenDyslexic) und Aufgaben in bis zu drei Stufen
- Mitmachen per QR-Code: Gruppen oder Einzelne antworten am eigenen Gerät, auch auf mehrere Fragen in einem Fragebogen
- Ganze Unterrichtseinheiten in einer Datei, mit Auswahl der Stunde am Board
- QR-Code für Links, Drucken und PDF für Abwesende
- Inhalte zugedeckt starten lassen und im Unterricht aufdecken
- Designs, freie Schriften und Hintergründe für die ganze Tafel oder einzelne Folien
- Abschnitte in der Folienleiste und Foliennotizen im Lehrkräfte-Menü
- PowerPoint (.pptx, .potx), LibreOffice Impress (.odp, .otp) und PDFs öffnen und in eine Tafel umwandeln
- Fragen an Haltepunkten in Audio und Video, auch bei YouTube
- Präsentieren am Smartboard, Beamer oder Handy
- Beta: Dokumente auf A4 und A5 schreiben, mit Formatvorlagen und den Elementen der Tafel, auch für LibreOffice (ODT) und Word (DOCX), dazu interaktive Arbeitsblätter für die Geräte der Klasse
- Alles für die Stunde auf einmal speichern: Tafel als HTML, Dokumente als PDF
- Referentenansicht: Tafel am Board, Notizen, nächste Schritte und Timer am PC

Eine ausführliche Anleitung findest du in InTafel auf dem Startbildschirm unter „So funktioniert InTafel“.

## So benutzt du es

1. [InTafel öffnen](https://intafel.de) und eine Vorlage wählen oder eine vorhandene Tafel öffnen.
2. Folien bauen und mit „Ausprobieren“ testen.
3. Über Datei › Speichern die Tafel als HTML-Datei herunterladen.
4. Im Unterricht die Datei im Browser öffnen und präsentieren.

## Versionen

Die aktuelle Versionsnummer steht in InTafel auf dem Startbildschirm und im Datei-Menü. Was sich geändert hat, steht im [CHANGELOG](CHANGELOG.md). Alle Versionen findest du unter [Releases](https://github.com/FreMey/intafel/releases).

## Lizenz

GNU General Public License v3.0, siehe [LICENSE](LICENSE).

Für den PDF-Import liegt im Ordner `pdfjs/` [pdf.js](https://github.com/mozilla/pdf.js) 6.5.438 von Mozilla unter der Apache License 2.0 (siehe [pdfjs/LICENSE](pdfjs/LICENSE)), mit den Standardschriften (Foxit, Liberation) und Dekodern samt deren Lizenzdateien.

In `index.html` stecken außerdem die Silbenmuster aus [Hyphenopoly](https://github.com/mnater/Hyphenopoly) 6.1.0 (Copyright 2023 Mathias Nater, MIT-Lizenz) und [zxing-wasm](https://github.com/Sec-ant/zxing-wasm) (Ze-Zheng Wu, MIT-Lizenz) mit [ZXing-C++](https://github.com/zxing-cpp/zxing-cpp) (Apache License 2.0).
