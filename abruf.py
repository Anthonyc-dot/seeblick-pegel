"""Liest den aktuellen Wasserstand der Rurtalsperre (Hauptsee) beim
Wasserverband Eifel-Rur und schreibt ihn nach pegel.json.
Nur Standardbibliothek. Bei unplausiblen Werten wird nichts geschrieben."""
import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone

QUELLE = "https://wver.de/karten_messwerte/Messdatenportal/aktuelle_Werte_Talsperre.html"
ZEILE = "Rurtalsperre Hauptsee OW"


def zahl(s):
    return float(s.strip().replace(".", "").replace(",", "."))


def main():
    req = urllib.request.Request(QUELLE, headers={"User-Agent": "seeblick-pegel/1.0 (Abruf alle 3 Stunden)"})
    roh = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    text = html.unescape(re.sub(r"<[^>]+>", " ", roh))
    text = re.sub(r"\s+", " ", text)
    m = re.search(re.escape(ZEILE) + r" (\d{2})\.(\d{2})\.(\d{4}) (\d{2}):(\d{2}) ([\d.,]+) ([\d.,]+) ([\d.,]+)", text)
    if not m:
        sys.exit("Zeile nicht gefunden, Seite hat sich geändert")
    t, mo, j, h, mi = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    nn, nhn, inhalt = zahl(m.group(6)), zahl(m.group(7)), zahl(m.group(8))
    if not (250 <= nn <= 285 and 0 < inhalt < 210):
        sys.exit(f"Wert unplausibel: {nn} m, {inhalt} Mio. m³")
    daten = {
        "wert": round(nn, 2),
        "nhn": round(nhn, 2),
        "inhalt": round(inhalt, 2),
        "zeit": f"{j}-{mo}-{t}T{h}:{mi}",
        "ort": "Rurtalsperre Schwammenauel, Hauptsee",
        "quelle": "Wasserverband Eifel-Rur",
        "quelle_url": QUELLE,
    }
    try:
        alt = json.load(open("pegel.json", encoding="utf-8"))
    except Exception:
        alt = {}
    if {k: alt.get(k) for k in daten} == daten:
        print("unverändert", daten["zeit"])
        return
    daten["abgerufen"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    with open("pegel.json", "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("neu", daten)


if __name__ == "__main__":
    main()
