"""Writes the first batch of game texts as one readable page for the project owner.

  python3 tools/foundation/okuma.py            writes docs/foundation/okuma/ilk-parti.md
  python3 tools/foundation/okuma.py --kontrol  only checks that the page still matches the data

The page is a copy made from prototypes/foundation/content/. Texts are changed there, never on the page.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "prototypes" / "foundation" / "content"
PAGE = ROOT / "docs" / "foundation" / "okuma" / "ilk-parti.md"
EVENTS = [("events_sea_ship.json", 12), ("events_coast_crown.json", 13)]
SCENES, CONTACTS = [("scenes_ordinary.json", 10)], [("contacts_first.json", 4)]
WHO = {"captain.player": "Sen", "crew.mercer": "Mercer", "crew.shaw": "Shaw", "crew.baptiste": "Baptiste", "crew.cole": "Cole", "crew.rooke": "Rooke"}
OUTCOMES = {"taken": "Ele geçirirsen", "sunk": "Batırırsan", "enemy_escaped": "O kaçarsa", "player_escaped": "Sen kaçarsan", "player_surrendered": "Teslim olursan", "declined": "Uzak durursan", "parley": "Konuşursan"}


def rows(sources, key):
    out = []
    for name, count in sources:
        out += json.loads((CONTENT / name).read_text(encoding="utf-8"))[key][:count]
    return out


def pair(node):
    return "%s\n\n<sub>%s</sub>\n" % (node["tr"], node["en"])


def option(item):
    lines = ["- **%s** <sub>%s</sub>" % (item["label"]["tr"], item["label"]["en"])]
    answer = item.get("result") or item.get("reply")
    if answer:
        lines.append("  <br>%s\n  <br><sub>%s</sub>" % (answer["tr"], answer["en"]))
    risk = item.get("risk")
    if risk:
        text = next((risk[k] for k in ("result", "reply", "text") if isinstance(risk.get(k), dict)), None)
        lines.append("  <br>*Ters giderse (%%%s):* %s" % (risk["percent"], "%s\n  <br><sub>%s</sub>" % (text["tr"], text["en"]) if text else ""))
    return "\n".join(lines)


def page():
    events, scenes, contacts = rows(EVENTS, "events"), rows(SCENES, "crew_scenes"), rows(CONTACTS, "contacts")
    out = ["# İlk parti: okunacak metinler\n",
           "Oyunun yazılmış metinlerinden %d olay, %d mürettebat sahnesi ve %d temas. Türkçesi büyük, İngilizcesi altında küçük yazılıdır. Seçeneklerin altındaki cümle, o seçilince okunandır. Süslü parantez içindeki sözün yerine oyun bir ad ya da sayı koyar." % (len(events), len(scenes), len(contacts)),
           "\n**Okurken bak:** Ses inandırıcı mı? Kim konuşuyor, anlaşılıyor mu? Seçenekler gerçekten farklı mı? Sıkan ya da yapay duran yer var mı? Beğenmediğin yeri başlığıyla söylemen yeter.",
           "\nBu sayfa veri dosyalarından üretilir (`tools/foundation/okuma.py`). Metin burada değil, veride düzeltilir. Bu metinleri henüz hiçbir insan okuyup denemedi.\n",
           "## Olaylar\n"]
    for n, item in enumerate(events, 1):
        out.append("### %d. %s <sub>%s</sub>\n\n%s" % (n, item["title"]["tr"], item["title"]["en"], pair(item["body"])))
        out.append("\n".join(option(o) for o in item["options"]) + "\n")
    out.append("## Mürettebat sahneleri\n")
    for n, item in enumerate(scenes, 1):
        out.append("### %d. %s <sub>%s</sub>\n\n%s" % (n, item["title"]["tr"], item["title"]["en"], pair(item["setting"])))
        out.append("\n".join("> **%s:** %s\n> <br><sub>%s</sub>\n>" % (WHO.get(l["who"], "Tayfadan biri"), l["text"]["tr"], l["text"]["en"]) for l in item["lines"])[:-2] + "\n")
        out.append("\n".join(option(o) for o in item["options"]) + "\n")
    out.append("## Denizde karşılaşmalar\n")
    for n, item in enumerate(contacts, 1):
        out.append("### %d. %s <sub>%s</sub>\n\n%s\n%s" % (n, item["flag_shown"]["tr"], item["flag_shown"]["en"], pair(item["first_sight"]), pair(item["identified"])))
        out.append("\n".join("- **%s:** %s\n  <br><sub>%s</sub>" % (OUTCOMES.get(k, k), v["text"]["tr"], v["text"]["en"]) for k, v in item["outcomes"].items() if v.get("text")) + "\n")
    return "\n".join(out).rstrip("\n") + "\n"


def main():
    text = page()
    if "--kontrol" in sys.argv[1:]:
        same = PAGE.is_file() and PAGE.read_text(encoding="utf-8") == text
        print("Okuma sayfası güncel." if same else "Okuma sayfası eskimiş: python3 tools/foundation/okuma.py çalıştır.")
        return 0 if same else 1
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(text, encoding="utf-8")
    print("Yazıldı: %s" % PAGE.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
