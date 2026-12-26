#!/usr/bin/env python3
"""Projenin beyni: oturum başında okutur, oturum sonunda değişenlerin işlenmesini sağlar.

Komutlar
  oturum    Kanca (SessionStart): güncel durumu ve işlenmemiş değişiklikleri bağlama verir.
  bitis     Kanca (Stop): işlenmemiş değişiklik varsa yapay zekâdan beyni güncellemesini ister.
  degisen   Son kayıttan beri değişen dosyaları listeler.
  isle "…"  Günlüğe bir satır ekler ve bugünkü hali "işlendi" sayar.
  kontrol   Beynin eksik veya çelişkili yerlerini bulur.
"""
import csv
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

BRAIN = "beyin"
STATE = "durum.json"
PAGES = ("simdi.md", "kararlar.md", "planlananlar.md", "istenmeyenler.md", "acik-sorular.md", "gunluk.md")
LOG_MARK = "<!-- yeni kayıtlar buraya -->"
CONTEXT_LIMIT = 6000


def find_root(start):
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=str(start), capture_output=True, text=True)
    return Path(out.stdout.strip()) if out.returncode == 0 else None


def fingerprint(root):
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=str(root), capture_output=True)
    result = {}
    for name in sorted(set(out.stdout.decode("utf-8", "surrogateescape").split("\0"))):
        path = root / name
        if not name or name.startswith(BRAIN + "/") or path.is_symlink() or not path.is_file():
            continue
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return result


def recorded(root):
    try:
        data = json.loads((root / BRAIN / STATE).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def changes(root):
    old, new = recorded(root), fingerprint(root)
    return (
        sorted(set(new) - set(old)),
        sorted(name for name in new if name in old and new[name] != old[name]),
        sorted(set(old) - set(new)),
    )


def describe(diff, limit=25):
    lines = []
    for title, names in zip(("yeni", "değişti", "silindi"), diff):
        lines += ["- %s: %s" % (title, name) for name in names]
    hidden = len(lines) - limit
    return "\n".join(lines[:limit] + (["- … ve %d dosya daha" % hidden] if hidden > 0 else []))


def read(root, page):
    try:
        return (root / BRAIN / page).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def last_entries(text, count=5):
    return "\n".join([line for line in text.split(LOG_MARK)[-1].splitlines() if line.startswith("- ")][:count])


def session_context(root):
    diff = changes(root)
    parts = [
        "Bu projenin beyni `beyin/` klasöründedir. Kullanıcıyla Türkçe konuş. Aşağıdaki güncel durumdur.",
        read(root, "simdi.md"),
        "## Son günlük kayıtları\n" + (last_entries(read(root, "gunluk.md")) or "- kayıt yok"),
    ]
    if any(diff):
        parts.append("## Beyne işlenmemiş değişiklikler\nBunlar son kayıttan sonra yapılmış. Ne olduklarını anla ve beyne işle.\n" + describe(diff))
    text = "\n\n".join(part for part in parts if part)
    return text if len(text) <= CONTEXT_LIMIT else text[:CONTEXT_LIMIT] + "\n… devamı beyin/ klasöründe."


def stop_reason(root, event):
    if event.get("stop_hook_active"):
        return None
    if any(task.get("status") == "running" for task in event.get("background_tasks") or [] if isinstance(task, dict)):
        return None
    diff = changes(root)
    if not any(diff):
        return None
    return (
        "Beyin güncel değil. Bitirmeden önce:\n"
        "1. Değişen duruma göre beyin/simdi.md, kararlar.md, planlananlar.md, istenmeyenler.md ve acik-sorular.md dosyalarından ilgili olanları güncelle.\n"
        "2. `python3 tools/beyin.py isle \"ne yapıldı ve neden, tek cümle\"` çalıştır.\n"
        "Değişiklik önemsizse yalnızca 2. adımı yap.\n\nİşlenmemiş değişiklikler:\n" + describe(diff)
    )


def record(root, summary, today=None):
    summary = " ".join(summary.split())
    if not summary:
        return "Tek cümlelik bir özet gerekli."
    log = root / BRAIN / "gunluk.md"
    text = log.read_text(encoding="utf-8")
    if LOG_MARK not in text:
        return "gunluk.md içinde '%s' satırı yok." % LOG_MARK
    count = sum(len(group) for group in changes(root))
    day = today or datetime.date.today().isoformat()
    log.write_text(text.replace(LOG_MARK, "%s\n- **%s** %s (%d dosya)" % (LOG_MARK, day, summary, count), 1), encoding="utf-8")
    (root / BRAIN / STATE).write_text(json.dumps(fingerprint(root), ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    return None


def problems(root):
    found = ["eksik sayfa: %s/%s" % (BRAIN, page) for page in PAGES if not read(root, page)]
    log = root / "docs/production/decision-log.csv"
    if log.is_file():
        with log.open(encoding="utf-8", newline="") as handle:
            known = [row["decision_id"] for row in csv.DictReader(handle)]
        text = read(root, "kararlar.md")
        mentioned = set(re.findall(r"DEC-[A-Z0-9]+-\d+", text))
        for prefix, first, last in re.findall(r"(DEC-[A-Z0-9]+)-(\d+)…(\d+)", text):
            mentioned |= {"%s-%03d" % (prefix, number) for number in range(int(first), int(last) + 1)}
        found += ["kararlar.md içinde yok: %s" % item for item in known if item not in mentioned]
        found += ["kayıtta olmayan karar: %s" % item for item in sorted(mentioned - set(known))]
    for page in PAGES:
        for target in re.findall(r"\]\((?!https?:|#)([^)#]+)", read(root, page)):
            if not (root / BRAIN / target).exists():
                found.append("kırık bağlantı: %s → %s" % (page, target))
    return found


def main(argv):
    command = argv[1] if len(argv) > 1 else ""
    event = {}
    if command in ("oturum", "bitis") and not sys.stdin.isatty():
        try:
            event = json.loads(sys.stdin.read() or "{}")
        except ValueError:
            event = {}
        event = event if isinstance(event, dict) else {}
    root = find_root(event.get("cwd") or Path(__file__).resolve().parent)
    if root is None or not (root / BRAIN).is_dir():
        return 0 if command in ("oturum", "bitis") else 1
    if command == "oturum":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": session_context(root)}}, ensure_ascii=False))
        return 0
    if command == "bitis":
        reason = stop_reason(root, event)
        if reason:
            print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
        return 0
    if command == "degisen":
        print(describe(changes(root), 500) or "Her şey beyne işlenmiş.")
        return 0
    if command == "isle":
        error = record(root, " ".join(argv[2:]))
        print(error or "Beyne işlendi.")
        return 1 if error else 0
    if command == "kontrol":
        found = problems(root)
        print("\n".join(found) or "Beyin tutarlı.")
        return 1 if found else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
