"""Writes every logged decision as one readable HTML page for the project owner.

  python3 tools/foundation/karar_sayfasi.py          writes docs/foundation/okuma/kararlar.html
  python3 tools/foundation/karar_sayfasi.py --damga  marks the plain texts as matching today's decision log, then writes the page

The decisions live in docs/production/decision-log.csv. Their plain Turkish lives in docs/foundation/okuma/kararlar.json.
A new or changed row needs a new text there first; the test fails until both agree.
"""
import csv
import hashlib
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "docs" / "production" / "decision-log.csv"
TEXTS = ROOT / "docs" / "foundation" / "okuma" / "kararlar.json"
SHELL = ROOT / "tools" / "foundation" / "karar_sayfasi.html"
UNWANTED = ROOT / "beyin" / "istenmeyenler.md"
PAGE = ROOT / "docs" / "foundation" / "okuma" / "kararlar.html"

# The ten locked decisions the owner confirmed on 2026-12-26 (beyin/kararlar.md, first table).
LOCKED = {"DEC-PRODUCT-002", "DEC-PRODUCT-003", "DEC-PRODUCT-004", "DEC-PRODUCT-005", "DEC-PRODUCT-008", "DEC-COMBAT-001",
          "DEC-COMBAT-007", "DEC-PACING-001", "DEC-ART-001", "DEC-ART-002", "DEC-SCOPE-001"}
DRAW_FIRST_ASK = {"DEC-ART-010", "DEC-ART-011"}
WHO = {"sen": "Senin kararın", "bekler": "Onayını bekliyor", "temmuz": "Temmuz’da kabul edildi", "yetki": "Verdiğin yetkiyle alındı"}
KIND = {"[P]": "Değişmez kural", "[T]": "Denemeyle ayarlanır", "[E]": "Kanıt bekliyor", "[T/E]": "Ayarlanır, kanıt bekliyor"}
MONTHS = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def log_rows():
    with LOG.open(encoding="utf-8", newline="") as handle:
        return {row["decision_id"]: row for row in csv.DictReader(handle)}


def stamp(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]


def who(row):
    if "PROPOSED" in row["decision"] or row["decision_id"] in DRAW_FIRST_ASK:
        return "bekler"
    if row["decision_id"] in LOCKED or "explicit user" in row["decision"]:
        return "sen"
    return "yetki" if row["decision"].startswith("By delegated authority") else "temmuz"


def day(value):
    year, month, date = value.split("-")
    return "%d %s %s" % (int(date), MONTHS[int(month)], year)


def problems():
    rows, texts, out = log_rows(), json.loads(TEXTS.read_text(encoding="utf-8")), []
    ids = [item["id"] for item in texts["decisions"]]
    out += ["metni yok: " + i for i in rows if i not in ids]
    out += ["kayıtta yok: " + i for i in ids if i not in rows]
    out += ["iki kere yazılmış: " + i for i in sorted(set(ids)) if ids.count(i) > 1]
    topics = {(c["id"], t) for c in texts["chapters"] for t in c["topics"]}
    for item in texts["decisions"]:
        if (item["chapter"], item["topic"]) not in topics:
            out.append("bölümü yok: " + item["id"])
        if item["id"] in rows and item.get("stamp") != stamp(rows[item["id"]]):
            out.append("kayıt değişmiş, metni yeniden oku: " + item["id"])
    return out


def decision(item, row):
    kind = who(row)
    note = "" if row["status"] == "accepted" or kind == "bekler" else "<li>Henüz kanıtlanmadı</li>"
    extra = "".join('<p class="%s"><b>%s</b> %s</p>' % (css, name, escape(item[key])) for key, css, name in
                    (("why", "why", "Neden?"), ("now", "now", "Bugünkü hâli:")) if item.get(key))
    return ('<article id="%s" data-who="%s"><div><h4>%s</h4><p>%s</p>%s</div><ul class="meta"><li class="who %s">%s</li><li>%s</li>%s<li>%s</li><li class="code">%s</li></ul></article>'
            % (item["id"], kind, escape(item["title"]), escape(item["text"]), extra, kind, WHO[kind], KIND[row["rule_class"]], note, day(row["approved_at"]), item["id"]))


def plain(text):
    return escape(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("`", "").strip())


def unwanted():
    """The last chapter is read from the brain page, so the list is kept in one place."""
    text = UNWANTED.read_text(encoding="utf-8")
    parts = dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, re.S | re.M))
    rows = [[plain(c) for c in line.strip("|").split("|")] for line in parts["Oyunda olmayacak"].splitlines() if line.startswith("|")][2:]
    first = "".join("<li><b>%s</b> %s.</li>" % (what, why.rstrip(".")) for what, why, _ in rows)
    later = plain(parts["İlk sürümden sonraya bırakılanlar"].split("Ayrıntı:")[0])
    never = plain(parts["Oyunun olmaması gereken şey"])
    return ('<section class="topic"><h3>Oyunda olmayacak</h3><ul class="no">%s</ul></section><section class="topic"><h3>İlk sürümden sonraya bırakılanlar</h3><p>%s</p></section>'
            '<section class="topic"><h3>Oyunun olmaması gereken şey</h3><p>%s</p></section>' % (first, later, never)), len(rows)


def page():
    rows, texts = log_rows(), json.loads(TEXTS.read_text(encoding="utf-8"))
    counts = {key: sum(who(row) == key for row in rows.values()) for key in WHO}
    nav, body = [], []
    for number, chapter in enumerate(texts["chapters"], 1):
        mine = [d for d in texts["decisions"] if d["chapter"] == chapter["id"]]
        nav.append('<li><a href="#%s">%s <span>%d</span></a></li>' % (chapter["id"], escape(chapter["title"]), len(mine)))
        out = ['<section class="chapter" id="%s"><header><h2>%s</h2><p>%s</p></header>' % (chapter["id"], escape(chapter["title"]), escape(chapter["intro"]))]
        for topic in chapter["topics"]:
            items = sorted((d for d in mine if d["topic"] == topic), key=lambda d: (d["order"], d["id"]))
            if items:
                out.append('<section class="topic"><h3>%s</h3>%s</section>' % (escape(topic), "\n".join(decision(d, rows[d["id"]]) for d in items)))
        body.append("\n".join(out) + "</section>")
    html, number = unwanted()
    nav.append('<li><a href="#yok">Bilerek yapılmayacaklar <span>%d</span></a></li>' % number)
    body.append('<section class="chapter" id="yok"><header><h2>Bilerek yapılmayacaklar</h2><p>Kararların öbür yüzü: oyuna girmeyecek şeyler ve nedenleri.</p></header>%s</section>' % html)
    chips = '<button type="button" data-f="" aria-pressed="true">Hepsi <span>%d</span></button>' % len(rows)
    chips += "".join('<button type="button" data-f="%s" aria-pressed="false">%s <span>%d</span></button>' % (key, WHO[key], counts[key]) for key in ("sen", "bekler", "temmuz", "yetki"))
    values = {"NAV": "".join(nav), "BODY": "\n".join(body), "CHIPS": chips, "TOTAL": str(len(rows)), "WAIT": str(counts["bekler"]),
              "SEN": str(counts["sen"]), "TEMMUZ": str(counts["temmuz"]), "YETKI": str(counts["yetki"]), "DATE": day(max(row["approved_at"] for row in rows.values()))}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], SHELL.read_text(encoding="utf-8"))


def main(args):
    if "--damga" in args:
        rows, texts = log_rows(), json.loads(TEXTS.read_text(encoding="utf-8"))
        for item in texts["decisions"]:
            if item["id"] in rows:
                item["stamp"] = stamp(rows[item["id"]])
        TEXTS.write_text(json.dumps(texts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    found = problems()
    if found:
        print("\n".join(found))
        return 1
    PAGE.write_text(page(), encoding="utf-8")
    print("yazıldı: %s" % PAGE.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
