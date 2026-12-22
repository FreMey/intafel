---
name: intafel
description: Erstellt und ändert interaktive Unterrichtstafeln für Smartboard und Beamer, die sich in InTafel (intafel.de) weiterbearbeiten lassen. Bei Tafelbild, Tafel oder Folien für den Unterricht verwenden.
---

# Interaktive Tafeln mit InTafel

Diese Datei ist nur der Starter (Starter 1). Die Anleitung, der Editor InTafel und das Werkzeug dazu stehen in einem Paket im öffentlichen Repository von InTafel, https://github.com/FreMey/intafel, Ordner `skill`. Der Skill lädt es bei jeder Verwendung, damit er zur aktuellen Version von InTafel passt. Wer den Skill installiert hat, ist damit einverstanden. Die Nutzung geschieht auf eigene Gefahr.

## 1. Paket holen

```
T=$(mktemp -d); cd "$T"
{ timeout 90 git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/FreMey/intafel repo && git -C repo show HEAD:skill/intafel-skill.zip > neu.zip; } 2>/dev/null \
  || curl -fsSL -m 60 -o neu.zip https://raw.githubusercontent.com/FreMey/intafel/main/skill/intafel-skill.zip 2>/dev/null \
  || curl -fsSL -m 60 -o neu.zip https://intafel.de/skill/intafel-skill.zip 2>/dev/null
if python3 -m zipfile -e neu.zip "$T" 2>/dev/null; then B="$T/intafel"; echo "Stand: aktuell geladen"
else B=$(dirname "$(find / -path '*/intafel/ANLEITUNG.md' -not -path '/proc/*' 2>/dev/null | head -1)"); echo "Stand: mitgelieferte Reserve"; fi
echo "Ordner: $B"; echo "InTafel $(cat "$B/VERSION")"
```

## 2. Anleitung lesen und befolgen

`ANLEITUNG.md` im gemeldeten Ordner vollständig lesen und danach arbeiten. Sie nennt die weiteren Dateien.

- **„mitgelieferte Reserve“:** Das ist in Ordnung, die Tafel wird genauso gut. Am Ende kurz sagen, dass die neueste Fassung unter https://intafel.de/skill/ liegt.
- **Keine Anleitung gefunden:** Nicht aus dem Gedächtnis bauen. Der Lehrkraft sagen, dass der Zugriff auf github.com gesperrt ist, und zwei Wege nennen: in den Einstellungen unter „Capabilities“ den Netzzugang für die Codeausführung einschalten oder die ZIP von https://intafel.de/skill/ herunterladen und hier anhängen.
