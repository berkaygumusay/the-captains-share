#!/usr/bin/env python3
"""Validator for everything under prototypes/foundation/.

  python3 tools/verify_foundation.py             errors, warnings, missing files, content counts
  python3 tools/verify_foundation.py --strict    missing files, waiting references and floors are errors too
  python3 tools/verify_foundation.py --json      the same report as JSON
  python3 tools/verify_foundation.py --pacing    long run of the reference Watch scheduler
  python3 tools/verify_foundation.py --root DIR  another repository root

Exit code: 0 when there is no error, 1 when there is one.
The rules come from docs/foundation/00-omurga.md section 10 and
prototypes/foundation/content/SCHEMA.md. The last step compares the data with the
documents that repeat a part of it: names, tables and layers (check_documents).
Standard library only, Python 3.9.
"""
import argparse
import collections
import csv
import difflib
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

BASE = "prototypes/foundation"
SYSTEM_TEXTS = "content/system_texts.json"
GLOSSARY = "content/glossary.json"
EXPECTED = ["economy.json", "politics.json", "pressure.json", "recovery.json", "run.json",
            "voyage.json", "progression.json", "difficulty.json", "accessibility.json",
            "combat/cards.json", "combat/enemies.json", "combat/conditions.json",
            "content/ports.json", "content/characters.json", SYSTEM_TEXTS, GLOSSARY]

DOCUMENTS = {"tech": "docs/foundation/07-teknik-temel.md", "art": "docs/foundation/08-gorsel-ses-arayuz.md", "schema": BASE + "/content/SCHEMA.md",
             "assets": "docs/foundation/ilk-dilim-varlik-listesi.csv", "packages": "docs/foundation/gelistirme-paketleri.csv",
             "production": "docs/foundation/09-uretim-ve-hazirlik.md", "ledger": "prototypes/economy/ledger-rules.json"}

# ------------------------------------------------------------------ vocabulary
CREW = ["crew.mercer", "crew.shaw", "crew.baptiste", "crew.cole", "crew.rooke"]
COHORTS = ["cohort.deckhands", "cohort.gunners", "cohort.artisans"]
PEOPLE = CREW + COHORTS
PILLARS = ["fairness", "fortune", "courage", "seamanship"]
OPERATORS = ["equals", "not_equals", "less_than", "less_than_or_equal", "greater_than", "greater_than_or_equal"]
ORDERED = OPERATORS[2:]
VISIBILITY = ["public", "witnesses_only", "private", "record_only"]
GRADES = ["treatment", "incapacitation", "permanent_loss"]
INT_STATES = {
    "ship.hull": (0, 40), "ship.rigging": (0, 30), "ship.crew": (0, 60), "ship.readiness": (0, 10),
    "ship.powder": (0, 20), "ship.provisions": (0, 40), "company.cash": (0, 5000), "company.reserve": (0, 5000),
    "company.debt": (0, 500), "captain.share": (0, 500), "pressure.value": (0, 20), "pressure.stage": (1, 5),
    "run.voyage": (1, 60), "run.watch": (1, 300)}
INT_STATES.update({"pillar." + p: (-5, 5) for p in PILLARS})
INT_STATES.update({"trust." + w: (-5, 5) for w in PEOPLE})
BOOL_STATES = ["alive." + c for c in CREW]
MONEY = ["company.cash", "company.reserve", "captain.share"]
RESOURCE_BOUNDS = {
    "ship.hull": (-6, 6), "ship.rigging": (-5, 5), "ship.crew": (-6, 8), "ship.readiness": (-4, 4),
    "ship.powder": (-4, 4), "ship.provisions": (-6, 10), "company.cash": (-60, 60), "company.reserve": (-40, 40),
    "company.debt": (-40, 60), "captain.share": (-20, 10)}
EFFECT_FIELDS = {
    "resource": ["target", "delta"], "pillar": ["pillar", "delta"], "trust": ["who", "delta"],
    "pressure": ["delta"], "promise": ["id", "to", "due_watches", "text"], "resolve_promise": ["id", "result"],
    "grievance": ["definition", "owner", "severity"], "resolve_grievance": ["definition"],
    "fact": ["id", "visibility"], "flag": ["id", "value"], "schedule": ["kind", "id", "after_watches"],
    "card": ["action", "id"], "injury": ["count", "grade"], "cargo": ["units", "value"]}
OPTIONAL_EFFECT_FIELDS = {"cargo": ["cargo_class"]}
FIRST_RUN_TEXT = "text_first_run"                                       # content/origin.json only: an option and its promise
SCHEDULE_WINDOW = 3
SCHEDULE_PREFIX = {"event": "event", "crew_scene": "scene", "contact": "contact"}
ID_PREFIXES = ["event", "scene", "contact", "card", "enemy", "port", "region", "equipment", "background", "recovery",
               "chain", "observation", "epilogue", "fact", "grievance", "promise", "flag", "ambition", "aftermath", "term"]
ID_RE = re.compile(r"^(%s)\.[a-z][a-z0-9]*(_[a-z0-9]+)*$" % "|".join(ID_PREFIXES))
SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
# Names a text may use. Case forms follow docs/foundation/07-teknik-temel.md TK-08.
PLACEHOLDERS = ["captain_name", "ship", "port", "region", "speaker", "other", "third", "enemy", "count", "amount",
                "watches", "to", "promise_text", "value", "threshold", "percent", "services", "name", "date", "place"]
ENGLISH_ONLY = ["captain.they", "captain.them", "captain.their"]
CASES = ["nom", "acc", "dat", "loc", "abl", "gen"]
PLACEHOLDER_RE = re.compile(r"\{([^{}]*)\}")

LISTS = {"events": "event", "chains": "chain", "crew_scenes": "scene", "contacts": "contact",
         "recovery_scenes": "recovery", "observations": "observation", "epilogues": "epilogue"}
FIELDS = {  # required, optional
    "events": (["id", "family", "pool", "chain", "eligible", "participants", "art", "title", "body", "options"],
               ["weight", "run_cap", "cooldown_watches", "voyages", "region_any", "tags_any", "ports_any", "relevance", "bust", "content_tags"]),
    "chains": (["id", "title", "key_people", "min_watches_to_finish", "steps", "if_broken"], ["last_opening_voyage"]),
    "crew_scenes": (["id", "type", "speaker", "place", "chain", "eligible", "art", "title", "setting", "lines", "options"],
                    ["others", "arc_step", "ports_any", "weight", "voyages", "content_tags"]),
    "contacts": (["id", "pool", "tier", "enemy", "stance", "chain", "eligible", "flag_shown", "flag_art", "first_sight",
                  "identified", "cargo_class", "outcomes"],
                 ["weight", "voyages", "region_any", "tags_any", "parley", "content_tags"]),
    "recovery_scenes": (["id", "state", "place", "eligible", "art", "title", "body", "exit_results"], ["weight", "content_tags"]),
    "observations": (["id", "reveals", "speaker", "eligible", "text"], ["weight"]),
    "epilogues": (["id", "slot", "results", "eligible", "priority", "fallback", "text"], ["exit_any"])}
LIST_FIELDS = ["eligible", "relevance", "participants", "options", "lines", "others", "region_any", "tags_any", "ports_any", "content_tags",
               "key_people", "steps", "results", "exit_any"]
EVENT_POOLS = ["standard", "evergreen", "chain_opener", "follow_up", "first_run"]
SCENE_TYPES = ["arc", "clash", "ordinary", "final", "follow_up"]
SCENE_PLACES = ["port", "sea", "any", "final"]
INTENTS = ["reassure", "promise", "threaten", "concede", "lie", "investigate", "defer", "refuse"]
CONTACT_POOLS = ["standard", "first_run", "follow_up", "final_temptation", "final_hunter"]
STANCES = ["quarry", "wary", "hunter"]
CHASE_ROLES = {"quarry": "pursue", "hunter": "evade"}                   # chase_plan.player_role a stance needs; a wary ship may have either
TIERS = ["soft", "normal", "hard", "patrol"]
OUTCOMES = ["taken", "sunk", "enemy_escaped", "player_escaped", "player_surrendered", "declined"]
EPILOGUE_SLOTS = ["company", "crew", "world"]
RUN_RESULTS = ["victory", "sunk_in_combat", "deposed_by_vote"]
LIMITS = {"title": 6, "body": 60, "label": 14, "result": 35, "line": 25, "setting": 35, "short": 8, "note": 25, "hint": 20}  # words
# System texts, SCHEMA.md section 14. Everything else that must have words comes from the system files.
PETITION_ENDS = ["settled", "waiting", "refused"]                       # a cohort's answer when it brings the paper itself
LATE_EXPOSURE = ["open_the_books", "buy_a_mess"]                        # last actions that can go wrong
CHALLENGE_CALLERS = ["crew.mercer", "crew.cole", "log"]
CHALLENGE_RESULTS = ["held", "lost", "held_again"]
CONCEALED_ANSWERS = ["pay", "refuse"]
CONCEALED = {"rooke_silent": [], "rooke_names_price": ["amount", "watches"], "rooke_speaks": [], "mercer_finds_it": []}
MOMENTS = {"first_surrender": CREW, "retreat_saved": [], "retreat_early": [], "first_prize": CREW, "first_death": CREW,
           "promise_kept": PEOPLE, "promise_broken": PEOPLE}             # who must have a line; the others may
NAMED_LINES = {"injured": ["name", "watches"], "recovered": ["name"], "dead": ["name"]}     # one of the five is hurt, back, or dead
COMBAT_LINES = {"named_risk": ["name", "threshold"], "named_risk_again": ["name", "threshold"]}   # shown before the loss that hits a named person
PRIZE_CHOICES = ["keep", "strip", "release", "scuttle"]                 # ChoosePrizeDisposition, 07-teknik-temel.md TK-04
RANGES = ["chase", "gun", "alongside"]
PROMISE_ANSWERS = ["pay", "refuse"]                                     # AnswerOpenPromise, run.json settlement.promise_rule
FACE_CHARACTERS = 70                                                    # combat/cards.json face, 08-gorsel-ses-arayuz.md section 7.1
READY_NAMES = 12                                                        # content/characters.json captain.ready_names
LAYER_FIELDS = (["asset", "state", "anchor", "x", "y"], ["repeat", "when"])       # voyage.json event_art, section 7.3 there
ANCHORS = ["top_left", "center", "top_center", "bottom_center", "waterline"]
# 07-teknik-temel.md TK-07: an English sentence of these files is a rule and needs a handler, or it stands in a field that only explains.
RULE_FILES = ["economy.json", "politics.json", "pressure.json", "recovery.json", "run.json", "voyage.json", "progression.json", "difficulty.json",
              "combat/cards.json", "combat/enemies.json", "combat/conditions.json"]
NOT_IN_THE_PACK = {"run.json": ["simulation", "acceptance"], "recovery.json": ["proof"], "voyage.json": ["text_time_budget"]}
EXPLAINS = re.compile(r"^(authority|mechanics|explained_in|note|owner|principles|fixed|shape|chosen|same_number_as|.*_note|.*_owner)$")
HANDLER_RE = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")
VARIANT_RE = re.compile(r"^([a-z_]+?)_if_([a-z0-9_]+)$")                 # text_if_<case>, if_lost_if_<case>
CONTENT_TAGS = ["slavery", "colonial_violence", "coercion", "medical"]
# docs/design/articles-contract.md section 8.1: the one Article action an option can carry, and a hint for writers who forgot it.
ARTICLE_ACTIONS = ["irreversible_punishment_without_quartermaster_concurrence"]
PUNISHMENT_RE = re.compile(r"\b(maroon|maim|keelhaul|(hang|shoot|execute|brand|drown) (him|her|them|the (man|men|woman|thief|deserter|traitor)))\b", re.I)
ECHO_FLAGS = "flag.echo_"
GAME_FLAG_RE = re.compile(r"^flag\.(purse_hidden|arrested|flagship_changed|arc_(%s)_[12])$" % "|".join(c.split(".")[1] for c in CREW))   # the game writes them, content only reads
TERMS = (60, 85)                                                        # content/glossary.json
NAMED_RE = re.compile(r"\b(%s)\b" % "|".join(c.split(".")[1].capitalize() for c in CREW))   # a line that names one of the five
COUNTS = [  # name, target, floor
    ("regions", 3, 2), ("ports", 6, 4), ("events", 144, 108), ("chains", 24, 18), ("contacts", 20, 16),
    ("cards", 108, 84), ("enemies", 14, 10), ("equipment", 32, 24), ("crew_scenes", 40, 30),
    ("recovery_scenes", 14, 7), ("observations", 30, 20), ("epilogues", 24, 9), ("backgrounds", 6, 6), ("glossary", TERMS[1], TERMS[0])]

BROKEN = (KeyError, TypeError, AttributeError, IndexError, StopIteration, ValueError)
ERROR, WARNING, MISSING = "error", "warning", "missing"
RANK = {ERROR: 0, WARNING: 1, MISSING: 2}


# --------------------------------------------------------------------- report
class Report:
    def __init__(self):
        self.items = set()
        self.counts = {}

    def add(self, level, code, file, pointer, message):
        self.items.add((level, code, file, pointer, message))

    def error(self, code, at, message):
        self.add(ERROR, code, at[0], at[1], message)

    def warn(self, code, at, message):
        self.add(WARNING, code, at[0], at[1], message)

    def sorted(self):
        return sorted(self.items, key=lambda i: (RANK[i[0]], i[2], pointer_key(i[3]), i[1], i[4]))

    def codes(self, level=None):
        return sorted(i[1] for i in self.items if level in (None, i[0]))


def pointer_key(pointer):
    return tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in pointer.split("/"))


def at(where, *parts):
    return (where[0], where[1] + "".join("/" + str(p) for p in parts))


# --------------------------------------------------------------------- reading
class DuplicateKey(ValueError):
    pass


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise DuplicateKey(key)
        out[key] = value
    return out


def parse_text(text):
    return json.loads(text, object_pairs_hook=_pairs)


def load_all(root, report):
    base, files = Path(root) / BASE, {}
    for name in EXPECTED:
        if not (base / name).is_file():
            report.add(MISSING, "CNT-FILE-001", BASE + "/" + name, "", "dosya henüz yok")
    for path in sorted(base.rglob("*.json")) if base.is_dir() else []:
        rel = path.relative_to(root).as_posix()
        try:
            files[path.relative_to(base).as_posix()] = parse_text(path.read_text(encoding="utf-8"))
        except DuplicateKey as exc:
            report.error("CNT-JSON-002", (rel, ""), "aynı alan iki kez yazılmış: %s" % exc)
        except (ValueError, OSError) as exc:
            report.error("CNT-JSON-001", (rel, ""), "okunamadı: %s" % exc)
    return files


def authored(name, data):
    """True for a content file that holds at least one of the seven lists. System files use some of the same words as keys."""
    return name.startswith("content/") and isinstance(data, dict) and any(key in data for key in LISTS)


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_text(node):
    return isinstance(node, dict) and bool(node) and set(node) <= {"tr", "en"}


def walk(node, pointer=""):
    """Every node with its pointer, parents before children, in the order of the file."""
    waiting = [(pointer, node)]
    while waiting:
        pointer, node = item = waiting.pop()
        yield item
        if isinstance(node, dict):
            waiting.extend([(pointer + "/" + str(key), value) for key, value in node.items()][::-1])
        elif isinstance(node, list):
            waiting.extend([(pointer + "/" + str(index), value) for index, value in enumerate(node)][::-1])


def in_lists(name, data, pointer):
    return authored(name, data) and pointer.split("/")[1:2] and pointer.split("/")[1] in LISTS


def bare_sentences(node, key, holder, pointer, out):
    """Pointers of the English sentences that no handler covers and that do not stand in a field that only explains."""
    if isinstance(node, dict):
        if "handler" not in node and not is_text(node):
            for k, value in node.items():
                bare_sentences(value, k, node, pointer + "/" + k, out)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            bare_sentences(value, key, holder, "%s/%d" % (pointer, i), out)
    elif isinstance(node, str) and len(node.split()) >= 4 and not EXPLAINS.match(key) and not (key == "when" and "id" in holder):
        out.append(pointer)


def survey(name, data):
    """One pass over a file: empty texts, defined IDs, fractions, flags and whole-string IDs. Judging them comes later."""
    found = {"empty": [], "defines": [], "fractions": [], "flags": set(), "flag_values": set(), "mentions": [], "handlers": [], "sentences": [], "objects": []}
    content, written = name.startswith("content/"), json.dumps(data)
    if not content and not re.search(r'"(tr|en|id)"|"[a-z]+\.[a-z]', written):
        return found                                                    # the battle table: numbers only
    found["handlers"] = root_handlers(data)
    if name in RULE_FILES and isinstance(data, dict):
        root = data.get("handlers") if isinstance(data.get("handlers"), dict) else {}
        for key, node in data.items():
            if key not in NOT_IN_THE_PACK.get(name, []) and key not in root:
                bare_sentences(node, key, data, "/" + key, found["sentences"])
    lists = authored(name, data)
    for pointer, node in walk(data):
        if is_text(node) and not (name == GLOSSARY and pointer.endswith("/match")):      # lists of word beginnings, not a text
            for lang in ("tr", "en"):
                if not isinstance(node.get(lang), str) or not node[lang].strip():
                    found["empty"].append(pointer + "/" + lang)
        if isinstance(node, dict) and "handler" in node:
            found["handlers"].append((pointer + "/handler", node["handler"]))
        if content and not lists and isinstance(node, dict):
            found["objects"].append((pointer, node))
        if isinstance(node, dict) and isinstance(node.get("id"), str) and "op" not in node:
            prefix, depth = node["id"].split(".")[0], pointer.split("/")
            nested = lists and not (depth[1:2] and depth[1] in LISTS and len(depth) == 3)
            if prefix in ID_PREFIXES and "." in node["id"] and not nested and depth[1:2] not in (["promise_rules"], ["memory_facts"]):
                found["defines"].append((prefix, node["id"], pointer))
        elif isinstance(node, float) and content:
            found["fractions"].append(pointer)
        elif isinstance(node, str) and ID_RE.match(node) and not in_lists(name, data, pointer):
            found["mentions"].append((pointer, node))
            if node.startswith("flag."):
                found["flags"].add(node)
                found["flag_values"].add(node)
    if not lists:
        found["flags"].update(re.findall(r"\bflag\.[a-z][a-z0-9_]*", written))
    return found


READ_ONLY = {}      # name -> [data, its survey or None]


def read_only(files):
    """The caller promises to edit only copies of these files. Their survey is then made once, which keeps the tests fast."""
    READ_ONLY.update({name: [data, None] for name, data in files.items()})


def survey_of(name, data):
    known = READ_ONLY.get(name)
    if not known or known[0] is not data:
        return survey(name, data)
    known[1] = known[1] or survey(name, data)
    return known[1]


# ------------------------------------------------------------------- validator
class Validator:
    def __init__(self, files, report, pacing=True):
        self.f, self.r, self.pacing = files, report, pacing
        self.defined = collections.defaultdict(dict)     # prefix -> id -> where
        self.items = {key: [] for key in LISTS}          # list name -> [(item, where)]
        self.by_id = {}
        self.flag_sets, self.flag_reads = {}, {}
        self.system_flags = set()
        self.promises, self.resolved = {}, collections.defaultdict(set)
        self.promise_rules, self.memory_facts = {}, set()
        self.scheduled = collections.defaultdict(list)
        self.surveys = {}                                # file name -> survey()
        voyage = files.get("voyage.json", {})
        self.tags = voyage.get("route_tags") or []
        self.families = [x.get("id") for x in voyage.get("event_selector", {}).get("families", [])]
        self.reveals = {x.get("id"): x.get("placeholders", []) for x in voyage.get("observations", {}).get("kinds", [])}
        self.politics = files.get("politics.json", {})
        self.facts = {x.get("id"): x for x in self.politics.get("facts", [])}
        self.grievances = {x.get("id"): x for x in self.politics.get("grievances", {}).get("definitions", [])}

    # ---- helpers
    def where(self, name, pointer=""):
        return (BASE + "/" + name, pointer)

    def fields(self, item, required, optional, where):
        if not isinstance(item, dict):
            self.r.error("CNT-TYPE-001", where, "nesne olmalı")
            return False
        for key in required:
            if key not in item:
                self.r.error("CNT-JSON-004", where, "eksik alan: %s" % key)
        for key in item:
            if key not in required and key not in optional:
                self.r.error("CNT-JSON-003", at(where, key), "bilinmeyen alan: %s" % key)
        return all(key in item for key in required)

    def one_of(self, value, allowed, where, what):
        if value not in allowed:
            self.r.error("CNT-TYPE-005", where, "%s listede yok: %s" % (what, value))
            return False
        return True

    def whole(self, value, low, high, where, what):
        if not is_int(value):
            self.r.error("CNT-TYPE-006" if isinstance(value, float) else "CNT-TYPE-001", where, "%s tam sayı olmalı" % what)
            return False
        if not low <= value <= high:
            self.r.error("CNT-RANGE-001", where, "%s %s ile %s arasında olmalı: %s" % (what, low, high, value))
            return False
        return True

    def text(self, node, where, limit=None):
        if not isinstance(node, dict) or set(node) - {"tr", "en"}:
            self.r.error("CNT-LOC-001", where, "metin yalnızca tr ve en içermeli")
            return
        names = {}
        for lang in ("tr", "en"):
            value = node.get(lang)
            if not isinstance(value, str) or not value.strip():
                self.r.error("CNT-LOC-001", at(where, lang), "metin boş veya yok")
                continue
            names[lang] = self.placeholders(value, lang, at(where, lang))
            size, words = LIMITS.get(limit), len(value.split())
            if size and words > size:
                self.r.warn("CNT-LOC-005", at(where, lang), "metin uzun: %d sözcük, sınır %d" % (words, size))
        if len(names) == 2 and names["tr"] != names["en"]:
            self.r.error("CNT-LOC-002", where, "yer tutucular iki dilde farklı: %s / %s" % (
                sorted(names["tr"]), sorted(names["en"])))

    def placeholders(self, value, lang, where):
        found = set()
        for match in PLACEHOLDER_RE.finditer(value):
            body = match.group(1)
            name = re.split(r"[:|]", body)[0]
            if body in ENGLISH_ONLY and lang == "en":
                continue
            found.add(name)
            if name not in PLACEHOLDERS:
                self.r.error("CNT-LOC-003", where, "bilinmeyen yer tutucu: {%s}" % body)
            elif ":" in body and (body.split(":", 1)[1] not in CASES or name == "captain_name"):
                self.r.error("CNT-LOC-003", where, "yer tutucunun hâli geçersiz: {%s}" % body)
            tail = value[match.end():match.end() + 2]
            if lang == "tr" and re.match(r"['’]?[a-zçğıöşü]", tail):
                self.r.error("CNT-LOC-004", where, "yer tutucuya ek yapıştırılmış: {%s}%s" % (body, tail))
        return found

    # ---- conditions and effects
    def condition(self, node, where):
        if not self.fields(node, ["state", "operator", "value"], [], where):
            return
        state, operator, value = node["state"], node["operator"], node["value"]
        if operator not in OPERATORS:
            self.r.error("CNT-TYPE-004", at(where, "operator"), "tanınmayan işleç: %s" % operator)
            return
        if not isinstance(state, str):
            self.r.error("CNT-TYPE-003", at(where, "state"), "durum yolu metin olmalı")
            return
        equality = operator in OPERATORS[:2]
        if state in INT_STATES:
            low, high = INT_STATES[state]
            self.whole(value, low, high, at(where, "value"), state)
        elif state in BOOL_STATES:
            if not equality or not isinstance(value, bool):
                self.r.error("CNT-TYPE-001", where, "%s yalnızca true/false ile eşitlenir" % state)
        elif state.startswith("flag."):
            if not ID_RE.match(state):
                self.r.error("CNT-ID-001", at(where, "state"), "bayrak adı biçimsiz: %s" % state)
            self.flag_reads.setdefault(state, at(where, "state"))
            if not (isinstance(value, bool) and equality or is_int(value)):
                self.r.error("CNT-TYPE-001", at(where, "value"), "bayrak değeri true/false veya tam sayı olmalı")
        elif state == "route.region":
            if not equality:
                self.r.error("CNT-TYPE-004", at(where, "operator"), "bölge yalnızca eşitlenir")
            self.ref("region", value, at(where, "value"))
        elif state == "route.tag":
            if not equality:
                self.r.error("CNT-TYPE-004", at(where, "operator"), "rota etiketi yalnızca eşitlenir")
            if self.tags:
                self.one_of(value, self.tags, at(where, "value"), "rota etiketi")
        else:
            self.r.error("CNT-TYPE-003", at(where, "state"), "tanınmayan durum yolu: %s" % state)

    def conditions(self, nodes, where):
        if not isinstance(nodes, list):
            self.r.error("CNT-TYPE-001", where, "koşullar liste olmalı")
            return
        for i, node in enumerate(nodes):
            self.condition(node, at(where, i))

    def ref(self, prefix, value, where):
        """Report an unknown reference. A namespace nobody has written yet is only a warning."""
        if not isinstance(value, str) or not value.startswith(prefix + ".") or not ID_RE.match(value):
            self.r.error("CNT-ID-001", where, "%s kimliği bekleniyordu: %s" % (prefix, value))
        elif not self.defined.get(prefix):
            self.r.warn("CNT-REF-003", where, "%s dosyası henüz yok, denetlenemedi: %s" % (prefix, value))
        elif value not in self.defined[prefix]:
            self.r.error("CNT-REF-001", where, "bilinmeyen kimlik: %s" % value)
        else:
            return True
        return False

    def effects(self, nodes, where, requires=(), bounded=True, content=True):
        if not isinstance(nodes, list):
            self.r.error("CNT-TYPE-001", where, "etkiler liste olmalı")
            return
        for i, node in enumerate(nodes):
            self.effect(node, at(where, i), requires, bounded, content)
        if content:
            self.double_count(nodes, where)

    def effect(self, node, where, requires, bounded, content):
        if not isinstance(node, dict) or node.get("op") not in EFFECT_FIELDS:
            self.r.error("CNT-TYPE-002", where, "tanınmayan etki: %s" % (node.get("op") if isinstance(node, dict) else node))
            return
        op = node["op"]
        required = ["op"] + EFFECT_FIELDS[op]
        optional = OPTIONAL_EFFECT_FIELDS.get(op, []) + ([] if content else ["every_watches", "visibility"])
        if op == "promise" and where[0].endswith("content/origin.json"):
            optional.append(FIRST_RUN_TEXT)
        if not content and op == "fact":
            required = ["op", "id"]
        if not self.fields(node, required, optional, where):
            return
        wide = not bounded
        if op == "resource":
            if self.one_of(node["target"], list(RESOURCE_BOUNDS), at(where, "target"), "kaynak"):
                low, high = RESOURCE_BOUNDS[node["target"]]
                self.delta(node["delta"], *((-150, 150) if wide else (low, high)), where=where, what=node["target"])
                if requires is not None and node["target"] in MONEY and is_int(node["delta"]) and node["delta"] < 0:
                    self.affordable(node, requires, where)
        elif op == "pillar":
            self.one_of(node["pillar"], PILLARS, at(where, "pillar"), "sütun")
            self.delta(node["delta"], *((-5, 5) if wide else (-2, 2)), where=where, what="sütun")
        elif op == "trust":
            self.one_of(node["who"], PEOPLE, at(where, "who"), "kişi")
            self.delta(node["delta"], *((-5, 5) if wide else (-2, 2)), where=where, what="güven")
        elif op == "pressure":
            self.delta(node["delta"], *((-20, 20) if wide else (-3, 3)), where=where, what="Baskı")
        elif op == "promise":
            self.known_id("promise", node["id"], at(where, "id"))
            self.one_of(node["to"], PEOPLE, at(where, "to"), "kişi")
            self.whole(node["due_watches"], 4, 12, at(where, "due_watches"), "söz süresi")
            self.text(node["text"], at(where, "text"), "label")
            self.promises.setdefault(node["id"], at(where, "id"))
        elif op == "resolve_promise":
            self.known_id("promise", node["id"], at(where, "id"))
            if self.one_of(node["result"], ["kept", "broken"], at(where, "result"), "söz sonucu"):
                self.resolved[node["id"]].add((node["result"], at(where, "id")))
        elif op == "grievance":
            if self.ref("grievance", node["definition"], at(where, "definition")):
                owner = self.grievances.get(node["definition"], {}).get("owner")
                if owner in PEOPLE and owner != node["owner"]:
                    self.r.error("CNT-REF-002", at(where, "owner"), "bu derdin sahibi %s olmalı" % owner)
            self.one_of(node["owner"], PEOPLE, at(where, "owner"), "kişi")
            self.whole(node["severity"], 1, 3 if bounded else 5, at(where, "severity"), "şiddet")
        elif op == "resolve_grievance":
            self.ref("grievance", node["definition"], at(where, "definition"))
        elif op == "fact":
            self.fact(node["id"], at(where, "id"), content)
            if "visibility" in node:
                self.one_of(node["visibility"], VISIBILITY, at(where, "visibility"), "görünürlük")
        elif op == "flag":
            self.known_id("flag", node["id"], at(where, "id"))
            if not isinstance(node["value"], bool) and not is_int(node["value"]):
                self.r.error("CNT-TYPE-001", at(where, "value"), "bayrak değeri true/false veya tam sayı olmalı")
            self.flag_sets.setdefault(node["id"], at(where, "id"))
            if GAME_FLAG_RE.match(str(node["id"])) and "/content/" in where[0]:
                self.r.error("CNT-FLAG-003", at(where, "id"), "bu bayrağı oyunun kendisi yazar, içerik yalnızca okur: %s" % node["id"])
        elif op == "schedule":
            self.whole(node["after_watches"], 1, 8, at(where, "after_watches"), "bekleme")
            if self.one_of(node["kind"], list(SCHEDULE_PREFIX), at(where, "kind"), "tür"):
                prefix = SCHEDULE_PREFIX[node["kind"]]
                if str(node["id"]).split(".")[0] != prefix:
                    self.r.error("CNT-REF-002", at(where, "id"), "%s türü %s. ile başlayan kimlik ister" % (node["kind"], prefix))
                elif self.ref(prefix, node["id"], at(where, "id")):
                    self.scheduled[node["id"]].append(where)
        elif op == "card":
            self.one_of(node["action"], ["add", "remove"], at(where, "action"), "kart işlemi")
            self.ref("card", node["id"], at(where, "id"))
        elif op == "injury":
            self.whole(node["count"], 1, 4, at(where, "count"), "yaralı")
            self.one_of(node["grade"], GRADES, at(where, "grade"), "yara derecesi")
        elif op == "cargo":
            self.whole(node["units"], 0, 4, at(where, "units"), "yük birimi")
            self.whole(node["value"], 5, 120, at(where, "value"), "yük değeri")
            if "cargo_class" in node:
                self.one_of(node["cargo_class"], self.f.get("economy.json", {}).get("cargo_demand", {}).get("classes", []), at(where, "cargo_class"), "yük sınıfı")

    def fact(self, value, where, named):
        """A fact is either in politics.json, which gives it effects, or a named memory of the file that uses it."""
        if not self.known_id("fact", value, where) or not self.facts or value in self.facts or value in self.memory_facts:
            return
        near = difflib.get_close_matches(value, list(self.facts), 1, 0.88)
        if near:
            self.r.error("CNT-REF-001", where, "bilinmeyen olgu: %s, şunu mu demek istedin: %s" % (value, near[0]))
        elif named:
            self.r.error("CNT-REF-001", where, "olgu politics.json içinde yok, memory_facts içinde de adı yok: %s" % value)

    def delta(self, value, low, high, where, what):
        if self.whole(value, low, high, at(where, "delta"), what) and value == 0:
            self.r.error("CNT-RANGE-001", at(where, "delta"), "%s etkisi 0 olamaz" % what)

    def affordable(self, node, requires, where):
        need = -node["delta"]
        for c in requires or []:
            if isinstance(c, dict) and c.get("state") == node["target"] and is_int(c.get("value")):
                have = c["value"] + (1 if c.get("operator") == "greater_than" else 0)
                if c.get("operator") in ("greater_than", "greater_than_or_equal") and have >= need:
                    return
        self.r.error("CNT-OPT-003", where, "ödeme için koşul yok: %s en az %d olmalı" % (node["target"], need))

    def double_count(self, nodes, where):
        nodes = [n for n in nodes if isinstance(n, dict)]
        pillars = {n.get("pillar") for n in nodes if n.get("op") == "pillar"}
        trusted = {n.get("who") for n in nodes if n.get("op") == "trust"}
        for n in nodes:
            fact = self.facts.get(n.get("id"), {}) if n.get("op") == "fact" else {}
            for pillar in sorted(set(fact.get("pillars", {})) & {p for p in pillars if p}):
                self.r.warn("CNT-POL-001", where, "%s zaten %s sütununu değiştirir" % (n["id"], pillar))
            if n.get("op") == "promise" and n.get("to") in trusted:
                self.r.warn("CNT-POL-001", where, "söz vermek %s güvenini zaten değiştirir" % n["to"])

    def known_id(self, prefix, value, where):
        if not isinstance(value, str) or not value.startswith(prefix + ".") or not ID_RE.match(value):
            self.r.error("CNT-ID-001", where, "%s kimliği biçimsiz: %s" % (prefix, value))
            return False
        return True

    # ---- collecting IDs
    def collect(self):
        for name, data in sorted(self.f.items()):
            found = self.surveys[name] = survey_of(name, data)
            for pointer in found["empty"]:
                self.r.error("CNT-LOC-001", self.where(name, pointer), "metin boş veya yok")
            for prefix, value, pointer in found["defines"]:
                self.define(prefix, value, name, pointer)
            for pointer in found["fractions"]:
                self.r.error("CNT-TYPE-006", self.where(name, pointer), "ondalık sayı kullanılmaz")
            self.system_flags |= found["flags"]

    def define(self, prefix, value, name, pointer):
        where = self.where(name, pointer + "/id")
        if not ID_RE.match(value) and not value.startswith("enemy."):        # enemy intents carry a second dot
            self.r.error("CNT-ID-001", where, "kimlik biçimsiz: %s" % value)
        if value.count(".") > 1:
            return
        if value in self.defined[prefix]:
            self.r.error("CNT-ID-002", where, "kimlik iki kez tanımlı: %s" % value)
        else:
            self.defined[prefix][value] = where

    def root_lists(self):
        """memory_facts and promise_rules may stand at the root of any file."""
        for name, data in sorted(self.f.items()):
            if not isinstance(data, dict):
                continue
            for i, node in enumerate(data.get("memory_facts") or []):
                where = self.where(name, "/memory_facts/%d" % i)
                if self.fields(node, ["id", "name"], [], where) and self.known_id("fact", node["id"], at(where, "id")):
                    self.text(node["name"], at(where, "name"), "title")
                    self.memory_facts.add(node["id"])
        for name, data in sorted(self.f.items()):
            for i, node in enumerate((data.get("promise_rules") or []) if isinstance(data, dict) else []):
                where = self.where(name, "/promise_rules/%d" % i)
                if not self.fields(node, ["id"], ["kept_by_facts", "kept_when", "broken_by_facts", "note"] + (["kept_by_facts_first_run"] if name == "voyage.json" else []), where):
                    continue
                self.known_id("promise", node["id"], at(where, "id"))
                self.promise_rules[node["id"]] = where
                if not node.get("kept_by_facts") and not node.get("kept_when"):
                    self.r.error("CNT-PROM-001", where, "sözün tutulma koşulu yok: %s" % node["id"])
                self.conditions(node.get("kept_when", []), at(where, "kept_when"))
                for key in ("kept_by_facts", "kept_by_facts_first_run", "broken_by_facts"):
                    for j, fact in enumerate(node.get(key, [])):
                        self.fact(fact, at(where, key, j), True)

    def story_files(self):
        """Files with their own shape, such as origin.json: every option and effect still follows the common rules."""
        for name, data in sorted(self.f.items()):
            if not name.startswith("content/") or not isinstance(data, dict) or authored(name, data):
                continue
            for pointer, node in self.surveys[name]["objects"]:
                where = self.where(name, pointer)
                if "article_action" in node:
                    self.r.error("CNT-JSON-003", at(where, "article_action"), "yalnızca events ve crew_scenes seçeneklerinde kullanılır")
                if FIRST_RUN_TEXT in node and name != "content/origin.json":
                    self.r.error("CNT-JSON-003", at(where, FIRST_RUN_TEXT), "ilk turun metni yalnızca kökende bulunur")
                options = node.get("options")
                if isinstance(options, list) and options and all(isinstance(o, dict) and "effects" in o for o in options):
                    if not 2 <= len(options) <= 5:
                        self.r.error("CNT-OPT-001", at(where, "options"), "2 ile 5 arasında seçenek olmalı")
                    if not any(o.get("requires", []) == [] for o in options):
                        self.r.error("CNT-OPT-002", at(where, "options"), "her zaman açık seçenek yok")
                    self.visible(options, where)
                self.variants(node, where)
                for key, value in node.items():
                    if isinstance(value, list) and value and all(isinstance(v, dict) and v.get("op") in EFFECT_FIELDS for v in value):
                        self.effects(value, at(where, key), None, bounded=False, content=False)
                    if key in ("requires", "eligible") and isinstance(value, list):
                        self.conditions(value, at(where, key))

    def variants(self, node, where):
        """characters.json notes.text_variants: a second text for the case that a flag is set or a person is gone. And Harrow's last line."""
        for key in node:
            match = VARIANT_RE.match(key)
            if match:
                base, case = match.groups()
                who = "crew." + case[:-len("_absent")] if case.endswith("_absent") else None
                if base not in node:
                    self.r.error("CNT-JSON-004", at(where, key), "yanında asıl metin yok: %s" % base)
                if who and who not in CREW or not who and "flag." + case not in self.flag_sets and "flag." + case not in self.system_flags:
                    self.r.error("CNT-REF-001", at(where, key), "tanınmayan hâl: %s" % case)
                found = [{re.split(r"[:|]", m.group(1))[0] for text in (t.values() if is_text(t) else ()) for m in PLACEHOLDER_RE.finditer(str(text))} for t in (node.get(base), node[key])]
                if found[0] != found[1]:
                    self.r.error("CNT-LOC-002", at(where, key), "yer tutucular asıl metinden farklı: %s / %s" % (sorted(found[1]), sorted(found[0])))
        if "harrow_line" in node or "harrow_line_rule" in node:
            if self.fields(node, ["harrow_line", "harrow_line_rule"], list(node), where) and isinstance(node["harrow_line"], dict):
                fates = [r["flag"] for r in self.f.get("voyage.json", {}).get("event_selector", {}).get("harrow_return", {}).get("by_flag", [])]
                for flag in sorted(set(fates) - set(node["harrow_line"])):
                    self.r.error("CNT-SYS-001", at(where, "harrow_line"), "Harrow'un bu sonu için cümle yok: %s" % flag)
                for flag, line in node["harrow_line"].items():
                    self.text(line, at(where, "harrow_line", flag), "result")
                    if flag not in self.flag_sets and not any(flag in found["flag_values"] for found in self.surveys.values()):
                        self.r.error("CNT-FLAG-001", at(where, "harrow_line", flag), "bayrak okunuyor ama hiç yazılmıyor: %s" % flag)

    # ---- authored content
    def content(self):
        for name, data in sorted(self.f.items()):
            if not name.startswith("content/") or not isinstance(data, dict):
                continue
            for key, prefix in LISTS.items():
                if key not in data:
                    continue
                if not isinstance(data[key], list):
                    self.r.error("CNT-TYPE-001", self.where(name, "/" + key), "liste olmalı")
                    continue
                for i, item in enumerate(data[key]):
                    where = self.where(name, "/%s/%d" % (key, i))
                    if isinstance(item, dict) and isinstance(item.get("id"), str):
                        item = dict(item)
                        for field in LIST_FIELDS:
                            if field in item and not isinstance(item[field], list):
                                self.r.error("CNT-TYPE-001", at(where, field), "liste olmalı")
                                item[field] = []
                        self.by_id[item["id"]] = (key, item, where)
                        self.items[key].append((item, where))
                        if not item["id"].startswith(prefix + "."):
                            self.r.error("CNT-ID-001", at(where, "id"), "kimlik %s. ile başlamalı" % prefix)
                    else:
                        self.r.error("CNT-JSON-004", where, "eksik alan: id")
        for key in LISTS:
            check = getattr(self, "check_" + key)
            for item, where in self.items[key]:
                if self.fields(item, FIELDS[key][0], FIELDS[key][1], where):
                    try:
                        self.common(item, where)
                        check(item, where)
                    except BROKEN as exc:
                        self.r.error("CNT-TYPE-001", where, "beklenen yapı bozuk: %s" % exc)
        self.links()

    def common(self, item, where):
        if "eligible" in item:
            self.conditions(item["eligible"], at(where, "eligible"))
        if "relevance" in item:
            self.conditions(item["relevance"], at(where, "relevance"))
        if "title" in item:
            self.text(item["title"], at(where, "title"), "title")
        if "weight" in item:
            self.whole(item["weight"], 1, 30, at(where, "weight"), "ağırlık")
        if "run_cap" in item:
            self.whole(item["run_cap"], 1, 3, at(where, "run_cap"), "tur sınırı")
        if "cooldown_watches" in item:
            self.whole(item["cooldown_watches"], 0, 24, at(where, "cooldown_watches"), "bekleme")
        if "voyages" in item and self.fields(item["voyages"], ["min", "max"], [], at(where, "voyages")):
            low, high = item["voyages"]["min"], item["voyages"]["max"]
            if self.whole(low, 1, 60, at(where, "voyages"), "sefer") and self.whole(high, 1, 60, at(where, "voyages"), "sefer") and low > high:
                self.r.error("CNT-RANGE-001", at(where, "voyages"), "min, max'tan büyük")
        for i, region in enumerate(item.get("region_any", [])):
            self.ref("region", region, at(where, "region_any", i))
        for i, tag in enumerate(item.get("tags_any", [])):
            if self.tags:
                self.one_of(tag, self.tags, at(where, "tags_any", i), "rota etiketi")
        if "ports_any" in item:
            for i, port in enumerate(item["ports_any"]):
                self.ref("port", port, at(where, "ports_any", i))
            if not item["ports_any"] or len(set(map(str, item["ports_any"]))) != len(item["ports_any"]):
                self.r.error("CNT-RANGE-001", at(where, "ports_any"), "en az bir liman yazılır, her liman bir kez")
        for i, tag in enumerate(item.get("content_tags", [])):
            self.one_of(tag, CONTENT_TAGS, at(where, "content_tags", i), "içerik uyarısı")
        if item.get("chain") is not None:
            self.ref("chain", item["chain"], at(where, "chain"))
        if "art" in item:
            self.picture(item["art"], at(where, "art"))
        if "bust" in item:
            self.bust(item["bust"], at(where, "bust"), ["harrow"])

    def picture(self, art, where):
        if self.fields(art, ["scene", "props"], [], where):
            stage = self.f.get("voyage.json", {}).get("event_art")
            props = art["props"]
            if not isinstance(props, list):
                self.r.error("CNT-TYPE-001", at(where, "props"), "eşya listesi olmalı")
            elif stage:
                self.one_of(art["scene"], [s["id"] for s in stage["scenes"]], at(where, "scene"), "zemin sahnesi")
                for i, prop in enumerate(props):
                    self.one_of(prop, stage["props"], at(where, "props", i), "eşya")
                if len(props) > stage["props_max"] or len(set(map(str, props))) != len(props):
                    self.r.error("CNT-RANGE-001", at(where, "props"), "en çok %d farklı eşya olur" % stage["props_max"])

    def faces(self, who):
        """The IDs of a person's drawn faces: content/characters.json visual.expressions. The captain has one face and no list."""
        cast = self.f.get("content/characters.json", {})
        people = {c["id"]: c for c in cast.get("core_crew", [])}
        people["harrow"] = cast.get("harrow", {})
        return [e["id"] for e in people.get(who, {}).get("visual", {}).get("expressions", [])]

    def bust(self, node, where, people):
        if node is None and "harrow" not in people[:1] or not self.fields(node, ["who", "expression"], [], where):
            return
        if self.one_of(node["who"], people, at(where, "who"), "yüzü gösterilen") and "content/characters.json" in self.f:
            self.one_of(node["expression"], self.faces(node["who"]), at(where, "expression"), "yüz ifadesi")

    def options(self, item, where, scene=False):
        options = item["options"]
        if not isinstance(options, list) or not 2 <= len(options) <= 5:
            self.r.error("CNT-OPT-001", at(where, "options"), "2 ile 5 arasında seçenek olmalı")
            if not isinstance(options, list):
                return
        seen, free = set(), False
        required = ["id", "label", "requires", "effects"] + (["intent", "reply"] if scene else ["result"])
        for i, option in enumerate(options):
            here = at(where, "options", i)
            if not self.fields(option, required, ["needs_role", "risk", "ends_chain", "article_action", "deaths"], here):
                continue
            if not isinstance(option["id"], str) or not SLUG_RE.match(option["id"]) or option["id"] in seen:
                self.r.error("CNT-ID-002", at(here, "id"), "seçenek kimliği biçimsiz veya tekrar: %s" % option["id"])
            seen.add(option["id"]) if isinstance(option["id"], str) else None
            self.text(option["label"], at(here, "label"), "label")
            self.conditions(option["requires"], at(here, "requires"))
            self.effects(option["effects"], at(here, "effects"), option["requires"])
            if option["effects"] == [] and "risk" not in option:
                self.r.error("CNT-OPT-004", here, "seçeneğin hiçbir etkisi yok")
            if option["requires"] == [] and "needs_role" not in option and "article_action" not in option:
                free = True
            if "article_action" in option:
                self.one_of(option["article_action"], ARTICLE_ACTIONS, at(here, "article_action"), "Madde işlemi")
            elif isinstance(option["label"], dict) and PUNISHMENT_RE.search(str(option["label"].get("en"))):
                self.r.warn("CNT-OPT-006", here, "geri dönüşü olmayan bir ceza gibi görünüyor: article_action gerekli mi?")
            if "needs_role" in option:
                roles = [p.get("role") for p in item.get("participants", []) if isinstance(p, dict)]
                self.one_of(option["needs_role"], roles, at(here, "needs_role"), "rol")
            if scene:
                self.one_of(option["intent"], INTENTS, at(here, "intent"), "niyet")
                self.text(option["reply"], at(here, "reply"), "result")
            else:
                self.text(option["result"], at(here, "result"), "result")
            if "ends_chain" in option and option["ends_chain"] is not True:
                self.r.error("CNT-TYPE-001", at(here, "ends_chain"), "yalnızca true yazılır")
            self.deaths(option, option["effects"], here)
            if "risk" in option and self.fields(option["risk"], ["percent", "effects", "result"], ["deaths"], at(here, "risk")):
                self.deaths(option["risk"], option["effects"] + option["risk"]["effects"], at(here, "risk"))
                self.whole(option["risk"]["percent"], 10, 60, at(here, "risk", "percent"), "risk yüzdesi")
                self.effects(option["risk"]["effects"], at(here, "risk", "effects"), option["requires"])
                self.text(option["risk"]["result"], at(here, "risk", "result"), "result")
        if options and not free:
            self.r.error("CNT-OPT-002", at(where, "options"), "her zaman açık seçenek yok: requires boş, needs_role ve article_action yok")
        parts = [p for p in item.get("participants", []) if isinstance(p, dict)]
        self.visible(options, where, item.get("eligible", []), [item.get("speaker")] + item.get("others", []) + [p.get("who") for p in parts if p.get("if_absent") == "block"],
                     [p.get("role") for p in parts if p.get("if_absent") == "drop"])
        self.dominated(options, where)

    def deaths(self, node, effects, where):
        """SCHEMA.md 3.7: the field only raises the run's count of dead, so an effect of the same option must lower the Crew by as many."""
        if "deaths" in node and self.whole(node["deaths"], 1, 4, at(where, "deaths"), "ölü sayısı"):
            lost = -sum(e["delta"] for e in effects if isinstance(e, dict) and e.get("target") == "ship.crew" and is_int(e.get("delta")))
            if lost < node["deaths"]:
                self.r.error("CNT-OPT-008", at(where, "deaths"), "%d ölü yazıyor ama Tayfa yalnız %d azalıyor" % (node["deaths"], max(lost, 0)))

    def visible(self, options, where, eligible=(), present=(), roles=()):
        """SCHEMA.md 3.7: an option whose flag or alive condition fails is hidden. In every state at least two must stay in sight.
        present: people without whom the item does not play. roles: optional roles, whose options hide with the person."""
        def ties(nodes):
            return [c for c in nodes if isinstance(c, dict) and isinstance(c.get("state"), str) and c["state"].startswith(("flag.", "alive.")) and c.get("operator") in OPERATORS]

        def holds(c, value):
            a, b = int(value), int(c["value"])                          # a flag nobody has set is false, and false is 0
            return {"equals": a == b, "not_equals": a != b, "less_than": a < b, "less_than_or_equal": a <= b,
                    "greater_than": a > b, "greater_than_or_equal": a >= b}[c["operator"]]
        plain = [o for o in options if isinstance(o, dict)]
        rows = [(ties(o.get("requires") or []), o.get("needs_role") if o.get("needs_role") in roles else None) for o in plain]
        fixed = ties(eligible)
        states = {c["state"]: {0} for row, _ in rows for c in row}
        for c in [c for row, _ in rows for c in row] + [c for c in fixed if c["state"] in states]:
            if not is_int(c["value"]) and not isinstance(c["value"], bool):
                return                                                  # a wrong type has its own message
            states[c["state"]] |= {0, 1} if isinstance(c["value"], bool) else {c["value"] - 1, c["value"], c["value"] + 1}
        for who in present:
            if "alive." + str(who) in states:
                states["alive." + who] = {1}
        names = sorted(states) + sorted({role for _, role in rows if role})
        for values in itertools.product(*[sorted(states.get(n, {0, 1})) for n in names]):
            now = dict(zip(names, values))
            if all(holds(c, now[c["state"]]) for c in fixed if c["state"] in now) and \
                    sum(all(holds(c, now[c["state"]]) for c in row) and (role is None or bool(now[role])) for row, role in rows) < 2:
                self.r.error("CNT-OPT-007", at(where, "options"), "bayrak ya da kişi koşulları öbürlerini gizleyince 2'den az seçenek kalıyor")
                return

    def dominated(self, options, where):
        """Warn when one plain option is at least as good as another in every number."""
        vectors = []
        for i, option in enumerate(options):
            if not isinstance(option, dict) or option.get("requires") or "risk" in option or not isinstance(option.get("effects"), list):
                continue
            vector, plain = collections.Counter(), True
            for e in option["effects"]:
                key = e.get("target") or e.get("pillar") or e.get("who") or e.get("op") if isinstance(e, dict) else None
                if not isinstance(e, dict) or e.get("op") not in ("resource", "pillar", "trust", "pressure") or not is_int(e.get("delta")):
                    plain = False
                    break
                vector[key] += -e["delta"] if key in ("company.debt", "pressure") else e["delta"]
            if plain:
                vectors.append((i, vector))
        for i, a in vectors:
            for j, b in vectors:
                if i != j and a != b and all(a[k] >= b[k] for k in set(a) | set(b)):
                    self.r.warn("CNT-OPT-005", at(where, "options", j), "seçenek %s her bakımdan daha iyi" % options[i].get("id"))

    def check_events(self, item, where):
        if self.families:
            self.one_of(item["family"], self.families, at(where, "family"), "aile")
        self.one_of(item["pool"], EVENT_POOLS, at(where, "pool"), "havuz")
        self.text(item["body"], at(where, "body"), "body")
        roles = []
        for i, p in enumerate(item["participants"] if isinstance(item["participants"], list) else []):
            here = at(where, "participants", i)
            if not self.fields(p, ["role", "who", "if_absent"], ["stand_in"], here):
                continue
            self.one_of(p["role"], ["speaker", "other", "third"], at(here, "role"), "rol")
            self.one_of(p["who"], PEOPLE, at(here, "who"), "kişi")
            if p["role"] in roles:
                self.r.error("CNT-ID-002", at(here, "role"), "rol iki kez kullanılmış: %s" % p["role"])
            roles.append(p["role"])
            if self.one_of(p["if_absent"], ["block", "substitute", "drop"], at(here, "if_absent"), "yokluk kuralı"):
                if (p["if_absent"] == "substitute") != ("stand_in" in p):
                    self.r.error("CNT-JSON-004", here, "stand_in yalnızca ve mutlaka substitute ile yazılır")
                if "stand_in" in p:
                    self.one_of(p["stand_in"], PEOPLE, at(here, "stand_in"), "kişi")
        if item["pool"] == "evergreen" and (item["eligible"] or item.get("region_any") or item.get("tags_any")
                                             or any(p.get("if_absent") == "block" for p in item["participants"])):
            self.r.error("CNT-OPT-002", where, "evergreen olay koşulsuz ve katılımcıdan bağımsız olmalı")
        if (item["pool"] == "chain_opener") and item["chain"] is None:
            self.r.error("CNT-CHAIN-003", where, "zincir açan olayın chain alanı boş")
        self.options(item, where)

    def check_crew_scenes(self, item, where):
        self.one_of(item["type"], SCENE_TYPES, at(where, "type"), "sahne türü")
        self.one_of(item["speaker"], CREW, at(where, "speaker"), "konuşan")
        self.one_of(item["place"], SCENE_PLACES, at(where, "place"), "yer")
        if (item["type"] == "final") != (item["place"] == "final"):
            self.r.error("CNT-TYPE-005", at(where, "place"), "final türü ile final yeri birlikte yazılır")
        if (item["type"] == "arc") != ("arc_step" in item):
            self.r.error("CNT-JSON-004", where, "arc_step yalnızca ve mutlaka arc sahnesinde yazılır")
        if "arc_step" in item:
            self.whole(item["arc_step"], 1, 3, at(where, "arc_step"), "yay adımı")
        if "ports_any" in item and item["place"] != "port":
            self.r.error("CNT-TYPE-005", at(where, "ports_any"), "liman listesi yalnızca place port olan sahnede yazılır")
        others = item.get("others", [])
        for i, who in enumerate(others):
            self.one_of(who, PEOPLE, at(where, "others", i), "kişi")
        if item["type"] == "clash" and not any(o in CREW and o != item["speaker"] for o in others):
            self.r.error("CNT-JSON-004", at(where, "others"), "çatışma sahnesi ikinci bir ana karakter ister")
        self.text(item["setting"], at(where, "setting"), "setting")
        lines = item["lines"]
        if not isinstance(lines, list) or not 1 <= len(lines) <= 5:
            self.r.error("CNT-RANGE-001", at(where, "lines"), "1 ile 5 arasında konuşma satırı olmalı")
            lines = []
        for i, line in enumerate(lines):
            if self.fields(line, ["who", "text"], ["expression"], at(where, "lines", i)):
                if "expression" in line and "content/characters.json" in self.f:
                    self.one_of(line["expression"], self.faces(line["who"]), at(where, "lines", i, "expression"), "konuşanın yüz ifadesi")
                self.one_of(line["who"], [item["speaker"], "captain.player"] + list(others), at(where, "lines", i, "who"), "konuşan")
                self.text(line["text"], at(where, "lines", i, "text"), "line")
        self.options(item, where, scene=True)

    def check_contacts(self, item, where):
        self.one_of(item["pool"], CONTACT_POOLS, at(where, "pool"), "havuz")
        self.one_of(item["tier"], TIERS, at(where, "tier"), "kademe")
        self.one_of(item["stance"], STANCES, at(where, "stance"), "duruş")
        for key, limit in (("flag_shown", "short"), ("first_sight", "setting"), ("identified", "setting")):
            self.text(item[key], at(where, key), limit)
        flags, drawn = self.f.get("voyage.json", {}).get("event_art", {}).get("flags"), item["flag_art"]
        if not isinstance(drawn, list) or len(drawn) > 2 or len(set(map(str, drawn))) != len(drawn):
            self.r.error("CNT-RANGE-001", at(where, "flag_art"), "en çok iki farklı bayrak, bayrak yoksa boş liste olmalı")
        elif flags:
            for i, flag in enumerate(drawn):
                self.one_of(flag, flags, at(where, "flag_art", i), "bayrak")
        classes = self.f.get("economy.json", {}).get("cargo_demand", {}).get("classes")
        if classes and item["cargo_class"] is not None:
            self.one_of(item["cargo_class"], classes, at(where, "cargo_class"), "yük sınıfı")
        if item["tier"] == "patrol" and item["stance"] != "hunter":
            self.r.error("CNT-TYPE-005", at(where, "stance"), "devriye her zaman hunter'dır")
        if self.ref("enemy", item["enemy"], at(where, "enemy")):
            enemy = next((e for e in self.f.get("combat/enemies.json", {}).get("enemies", []) if e.get("id") == item["enemy"]), {})
            role = (enemy.get("chase_plan") or {}).get("player_role")
            if role and item["stance"] != "wary" and role != CHASE_ROLES.get(item["stance"]):
                self.r.error("CNT-REF-002", at(where, "stance"), "%s kovalamacada %s rolü ister" % (item["enemy"], role))
            allowed = self.enemy_tiers(item["tier"], item["stance"])
            if allowed and enemy.get("tier") and enemy["tier"] not in allowed:
                self.r.warn("CNT-REF-002", at(where, "enemy"), "%s düşmanı %s kademesine göre alışılmadık" % (enemy["tier"], item["tier"]))
        if (item["stance"] == "wary") != ("parley" in item):
            self.r.error("CNT-JSON-004", where, "parley yalnızca ve mutlaka wary duruşunda yazılır")
        needed = [k for k in OUTCOMES if k != "declined" or item["stance"] != "hunter"]
        if self.fields(item["outcomes"], needed, [], at(where, "outcomes")):
            for key in needed:
                self.closing(item["outcomes"][key], at(where, "outcomes", key))
        if "parley" in item:
            self.closing(item["parley"], at(where, "parley"))

    def enemy_tiers(self, tier, stance):
        """voyage.json contact_tiers: the tiers of enemies.json behind a contact of this worth. No easy ship hunts, so a hunter may have a line of its own."""
        rule = self.f.get("voyage.json", {}).get("contact_tiers", {})
        return (rule.get("hunter_combat_tier", {}).get(tier) if stance == "hunter" else None) or rule.get("combat_tier", {}).get(tier)

    def closing(self, node, where):
        if self.fields(node, ["text", "effects"], [], where):
            self.text(node["text"], at(where, "text"), "result")
            self.effects(node["effects"], at(where, "effects"))

    def check_recovery_scenes(self, item, where):
        states = {s.get("id"): s for s in self.f.get("recovery.json", {}).get("states", [])}
        self.text(item["body"], at(where, "body"), "body")
        if not self.one_of(item["place"], ["sea", "port"], at(where, "place"), "yer") or not isinstance(item["exit_results"], dict):
            return
        for key, node in item["exit_results"].items():
            self.text(node, at(where, "exit_results", key), "result")
        if states and self.one_of(item["state"], list(states), at(where, "state"), "çöküş durumu"):
            exits = {e["id"] for e in states[item["state"]]["exits"] if e.get("place") in (item["place"], "any")}
            if item["place"] not in states[item["state"]].get("places", []):
                self.r.error("CNT-RECOV-001", at(where, "place"), "bu durum burada oluşmaz")
            for key in sorted(exits - set(item["exit_results"])):
                self.r.error("CNT-RECOV-001", at(where, "exit_results"), "çıkışın sonucu yazılmamış: %s" % key)
            for key in sorted(set(item["exit_results"]) - exits):
                self.r.error("CNT-RECOV-001", at(where, "exit_results", key), "böyle bir çıkış yok: %s" % key)

    def check_observations(self, item, where):
        if self.reveals:
            if self.one_of(item["reveals"], list(self.reveals), at(where, "reveals"), "bilgi türü") and isinstance(item["text"], dict):
                for name in self.reveals[item["reveals"]]:
                    if not re.search(r"\{%s[:|}]" % name, str(item["text"].get("tr"))):
                        self.r.error("CNT-LOC-003", at(where, "text"), "gözlem bilgisini taşımıyor, eksik yer tutucu: {%s}" % name)
        echoes = [c for c in item["eligible"] if isinstance(c, dict) and str(c.get("state")).startswith(ECHO_FLAGS)]
        if item["reveals"] == "echo_remark" and [(c.get("operator"), c.get("value")) for c in echoes] != [("equals", True)]:
            self.r.error("CNT-JSON-004", at(where, "eligible"), "echo_remark tam bir flag.echo_* koşulu ister: equals true")
        elif item["reveals"] == "echo_remark" and item["speaker"] is not None:
            self.r.error("CNT-TYPE-005", at(where, "speaker"), "echo_remark konuşanı null olur: adı olan biri o gün yok olabilir")
        elif echoes and item["reveals"] != "echo_remark":
            self.r.error("CNT-REF-002", at(where, "reveals"), "Harrow yankısı ayrı türdür: reveals echo_remark yaz, {value} ve {watches} kullanma")
        if item["speaker"] is not None:
            self.one_of(item["speaker"], CREW, at(where, "speaker"), "konuşan")
        self.text(item["text"], at(where, "text"), "note")

    def check_epilogues(self, item, where):
        self.one_of(item["slot"], EPILOGUE_SLOTS, at(where, "slot"), "yuva")
        self.whole(item["priority"], 1, 100, at(where, "priority"), "öncelik")
        self.text(item["text"], at(where, "text"), "result")
        if not isinstance(item["results"], list) or not item["results"]:
            self.r.error("CNT-JSON-004", at(where, "results"), "en az bir sonuç yazılmalı")
        for i, result in enumerate(item["results"] if isinstance(item["results"], list) else []):
            self.one_of(result, RUN_RESULTS, at(where, "results", i), "sonuç")
        exits = [e.get("key") for e in self.f.get("content/ports.json", {}).get("final_exits", [])]
        for i, key in enumerate(item.get("exit_any", [])):
            if exits:
                self.one_of(key, exits, at(where, "exit_any", i), "çıkış")
        if not isinstance(item["fallback"], bool):
            self.r.error("CNT-TYPE-001", at(where, "fallback"), "true veya false olmalı")
        elif item["fallback"] and (item["eligible"] or item.get("exit_any")):
            self.r.error("CNT-OPT-002", where, "yedek kapanış koşulsuz olmalı")

    def check_chains(self, item, where):
        self.whole(item["min_watches_to_finish"], 1, 16, at(where, "min_watches_to_finish"), "gereken vardiya")
        if "last_opening_voyage" in item:
            self.whole(item["last_opening_voyage"], 1, 4, at(where, "last_opening_voyage"), "son açılış seferi")
        for i, who in enumerate(item["key_people"]):
            self.one_of(who, PEOPLE, at(where, "key_people", i), "kişi")
        self.closing(item["if_broken"], at(where, "if_broken"))
        steps = item["steps"]
        numbers = []
        if not isinstance(steps, list) or not 2 <= len(steps) <= 6:
            self.r.error("CNT-CHAIN-001", at(where, "steps"), "2 ile 6 arasında halka olmalı")
            return
        order = {}
        for i, step in enumerate(steps):
            here = at(where, "steps", i)
            if not self.fields(step, ["step", "kind", "id"], [], here):
                continue
            self.whole(step["step"], 1, 4, at(here, "step"), "halka sırası")
            numbers.append(step["step"])
            if self.one_of(step["kind"], list(SCHEDULE_PREFIX), at(here, "kind"), "tür") and self.ref(SCHEDULE_PREFIX[step["kind"]], step["id"], at(here, "id")):
                order[step["id"]] = step["step"]
        if sorted(set(numbers)) != list(range(1, len(set(numbers)) + 1)):
            self.r.error("CNT-CHAIN-001", at(where, "steps"), "halka sırası 1'den başlayıp atlamadan gitmeli")
        first = [k for k, n in order.items() if n == 1]
        if len(first) != 1 or self.by_id.get(first[0], ("", {}))[1].get("pool") != "chain_opener":
            self.r.error("CNT-CHAIN-003", at(where, "steps"), "ilk halka tek bir chain_opener olayı olmalı")
        last, reached = max(numbers or [0]), set(first)
        for step_id in sorted(order, key=lambda k: (order[k], k)):
            if step_id not in self.by_id:
                continue
            key, node, node_where = self.by_id[step_id]
            if node.get("chain") != item["id"]:
                self.r.error("CNT-CHAIN-003", at(node_where, "chain"), "%s zincirinin halkası ama chain alanı farklı" % item["id"])
            for branch, branch_where, ends in self.branches(node, node_where):
                targets = [e["id"] for e in branch if isinstance(e, dict) and e.get("op") == "schedule" and e.get("id") in order]
                for target in targets:
                    if order[target] <= order[step_id]:
                        self.r.error("CNT-CHAIN-002", branch_where, "zincir geriye dönüyor: %s" % target)
                    elif step_id in reached:
                        reached.add(target)
                if not targets and order[step_id] < last and not ends:
                    self.r.error("CNT-CHAIN-001", branch_where, "zincir burada kopuyor: schedule veya ends_chain yaz")
        for step_id in sorted(set(order) - reached):
            self.r.error("CNT-CHAIN-003", at(where, "steps"), "bu halkaya hiçbir seçenek götürmüyor: %s" % step_id)

    @staticmethod
    def branches(node, where):
        """Every way out of an item: (effects, where, ends the chain on purpose)."""
        def listed(holder):
            value = holder.get("effects") if isinstance(holder, dict) else None
            return [e for e in value if isinstance(e, dict)] if isinstance(value, list) else []

        for i, option in enumerate(node.get("options") or []):
            if isinstance(option, dict):
                yield listed(option) + listed(option.get("risk")), at(where, "options", i), option.get("ends_chain") is True
        outcomes = node.get("outcomes")
        for key, closing in sorted(outcomes.items()) if isinstance(outcomes, dict) else []:
            yield listed(closing), at(where, "outcomes", key), True

    def links(self):
        """Promises, flags and follow-ups that hang in the air."""
        for key in ("events", "crew_scenes", "contacts"):
            for item, where in self.items[key]:
                for effects, here, _ in self.branches(item, where):
                    self.promise_answers(effects, here)
                kind = item.get("pool") if key != "crew_scenes" else item.get("type")
                if kind == "follow_up" and item["id"] not in self.scheduled:
                    self.r.error("CNT-CHAIN-004", where, "hiçbir seçenek bu devam içeriğini çağırmıyor")
        for promise, results in sorted(self.resolved.items()):
            if promise not in self.promises:
                self.r.error("CNT-PROM-002", min(w for _, w in results), "bu söz hiçbir yerde verilmiyor: %s" % promise)
        for flag, where in sorted(self.flag_reads.items()):
            if flag not in self.flag_sets and flag not in self.system_flags and not GAME_FLAG_RE.match(flag):
                self.r.error("CNT-FLAG-001", where, "bayrak okunuyor ama hiç yazılmıyor: %s" % flag)
        for flag, where in sorted(self.flag_sets.items()):
            if flag not in self.flag_reads and flag not in self.system_flags:
                self.r.warn("CNT-FLAG-002", where, "bayrak yazılıyor ama hiç okunmuyor: %s" % flag)

    def promise_answers(self, effects, where):
        for e in effects:
            if not isinstance(e, dict) or e.get("op") != "promise" or not is_int(e.get("due_watches")):
                continue
            answered = False
            for s in effects:
                if not isinstance(s, dict) or s.get("op") != "schedule" or s.get("id") not in self.by_id or not is_int(s.get("after_watches")):
                    continue
                node = self.by_id[s["id"]][1]
                results = {x.get("result") for branch, _, _ in self.branches(node, ("", "")) for x in branch
                           if isinstance(x, dict) and x.get("op") == "resolve_promise" and x.get("id") == e.get("id")}
                if results >= {"kept", "broken"} and s["after_watches"] + SCHEDULE_WINDOW < e["due_watches"]:
                    answered = True
            if not answered and e.get("id") not in self.promise_rules:
                self.r.error("CNT-PROM-001", where, "söz askıda: %s için ne promise_rules ne de süresinden önce gelen, hem kept hem broken içeren bir schedule var" % e.get("id"))

    # ---- system files
    def people_lines(self, items, where):
        """A line that names one of the five needs a second line for when that person is gone."""
        for i, item in enumerate(items):
            here, line = at(where, i), item.get("line")
            named = {"crew." + n.lower() for text in line.values() for n in NAMED_RE.findall(str(text))} if is_text(line) else set()
            if not named and "line_person" not in item and "line_without" not in item:
                continue
            if self.fields(item, ["line_person", "line_without"], list(item), here):
                if named != {item["line_person"]}:
                    self.r.error("CNT-REF-002", at(here, "line_person"), "satırda geçen kişi değil: %s" % item["line_person"])
                self.text(item["line_without"], at(here, "line_without"), "setting")
                if NAMED_RE.search(json.dumps(item["line_without"], ensure_ascii=False)):
                    self.r.error("CNT-REF-002", at(here, "line_without"), "kişi yokken okunan satır yine bir kişinin adını söylüyor")

    def systems(self):
        for promise, where in sorted(self.promises.items()):
            if promise not in self.promise_rules and promise not in self.resolved:
                self.r.error("CNT-PROM-001", where, "sözün nasıl tutulacağı yazılmamış: %s" % promise)
        given = {o.get("promise") for o in self.politics.get("last_actions", {}).get("options", [])}
        for promise, where in sorted(self.promise_rules.items()):
            if promise not in self.promises and promise not in given:
                self.r.error("CNT-PROM-002", where, "kuralı var ama bu sözü hiçbir seçenek vermiyor: %s" % promise)
        self.references()
        if isinstance(self.f.get("recovery.json"), dict):
            guard(self, "recovery.json", lambda _: self.recovery())
        if isinstance(self.f.get("voyage.json"), dict):
            guard(self, "voyage.json", self.voyage)
        for name in ("progression.json", "difficulty.json", "accessibility.json"):
            if isinstance(self.f.get(name), dict):
                guard(self, name, getattr(self, name[:-5]))
        if isinstance(self.f.get("economy.json"), dict):
            guard(self, "economy.json", self.prizes)
        if isinstance(self.f.get("politics.json"), dict):
            guard(self, "politics.json", self.named_crew)
            guard(self, "politics.json", self.petition_promises)
            guard(self, "politics.json", self.openers)
        if all(isinstance(self.f.get(n), dict) for n in ("economy.json", "politics.json", "recovery.json", "run.json", "voyage.json", "progression.json")):
            guard(self, "voyage.json", self.rules_of_two_files)
        for name, check in (("content/ports.json", self.memory_lines), (GLOSSARY, self.glossary), ("combat/cards.json", self.cards), ("run.json", self.settlement), ("content/origin.json", self.origin), ("content/characters.json", self.cast)):
            if isinstance(self.f.get(name), dict):
                guard(self, name, check)
        self.handlers()
        if isinstance(self.f.get(SYSTEM_TEXTS), dict):
            self.system_texts()

    def references(self):
        """Whole-string references in the system and world files."""
        checked = ["card", "enemy", "port", "region", "equipment", "background", "grievance", "ambition", "aftermath"]
        waiting = ["scene", "event", "contact", "chain", "observation", "epilogue"]
        for name in sorted(self.f):
            if name not in EXPECTED and not name.startswith("content/"):
                continue                                        # generated tables and interface colours use other names
            for pointer, node in self.surveys[name]["mentions"]:
                prefix, where = node.split(".")[0], self.where(name, pointer)
                if prefix in ("enemy", "aftermath") and name.startswith("combat/"):
                    continue                                    # enemy.hull, aftermath.outcome and friends are combat state paths
                if prefix == "fact":
                    self.fact(node, where, False)
                elif prefix in checked and self.defined.get(prefix) and node not in self.defined[prefix]:
                    self.r.error("CNT-REF-001", where, "bilinmeyen kimlik: %s" % node)
                elif prefix in waiting and node not in self.defined[prefix]:
                    self.r.warn("CNT-REF-003", where, "yazılmayı bekliyor: %s" % node)

    # ---- rules written as sentences
    def handlers(self):
        """07-teknik-temel.md TK-07. One handler covers the object it stands in and what lies below. A sentence at the root of a file has its handler in the root table handlers."""
        seen = {}
        for name, data in sorted(self.f.items()):
            for pointer, handler in self.surveys[name]["handlers"]:
                where = self.where(name, pointer)
                if not isinstance(handler, str) or not HANDLER_RE.match(handler):
                    self.r.error("CNT-HANDLER-002", where, "işleyici kimliği biçimsiz: %s" % handler)
                elif seen.setdefault(handler, where) != where:
                    self.r.error("CNT-HANDLER-002", where, "bu işleyici başka bir yerde de yazılı: %s" % handler)
        for name in RULE_FILES:
            data = self.f.get(name)
            if not isinstance(data, dict):
                continue
            root = data.get("handlers") if isinstance(data.get("handlers"), dict) else {}
            for key in sorted(set(root) - set(data)):
                self.r.error("CNT-HANDLER-002", self.where(name, "/handlers/" + key), "kökte böyle bir alan yok: %s" % key)
            for pointer in self.surveys[name]["sentences"]:
                self.r.error("CNT-HANDLER-001", self.where(name, pointer), "kural cümlesinin işleyicisi yok; kural değilse alanın adı _note ile bitmeli")

    def sentence_at(self, name, *path):
        node = self.f[name]
        for key in path:
            node = node.get(key) if isinstance(node, dict) else None
        if not isinstance(node, str) or not node.strip():
            self.r.error("CNT-JSON-004", self.where(name, "/" + "/".join(path)), "bu kural yazılmamış: %s" % path[-1])

    def cards(self, data):
        if "reward_rules" in data:
            self.r.error("CNT-DUP-001", self.where("combat/cards.json", "/reward_rules"), "kart teklifinin tek sahibi progression.json deck ve training")
        for i, card in enumerate(data["cards"]):
            for path in ((), ("upgrade",)):
                here = self.where("combat/cards.json", "/cards/%d" % i + "".join("/" + p for p in path))
                node = card["upgrade"] if path else card
                if "face" not in node:
                    self.r.error("CNT-JSON-004", here, "eksik alan: face")
                    continue
                self.text(node["face"], at(here, "face"))
                for lang, value in node["face"].items() if isinstance(node["face"], dict) else ():
                    if len(str(value)) > FACE_CHARACTERS:
                        self.r.error("CNT-LOC-005", at(here, "face", lang), "kart yüzü uzun: %d karakter, sınır %d" % (len(value), FACE_CHARACTERS))

    def settlement(self, u):
        """run.json settlement: the answers that come too late are real answers, and the way out without an open exit is a real exit."""
        where = self.where("run.json", "/settlement")
        self.whole(u["settlement"]["promise_price"], 1, 60, at(where, "promise_price"), "sözün bedeli")
        known = {r["id"] for g in self.grievances.values() for r in g["resolutions"]}
        kinds = {r["kind"] for g in self.grievances.values() for r in g["resolutions"]}
        for i, row in enumerate(u["settlement"]["closed_answers"]):
            here = at(where, "closed_answers", i)
            self.text(row["reason"], at(here, "reason"), "line")
            for j, key in enumerate(row.get("resolution_ids", [])):
                if self.grievances and key not in known:
                    self.r.error("CNT-REF-001", at(here, "resolution_ids", j), "böyle bir dilekçe cevabı yok: %s" % key)
            if "kind" in row and self.grievances:
                self.one_of(row["kind"], kinds, at(here, "kind"), "cevap türü")
        spare = self.f.get("voyage.json", {}).get("final_voyage", {}).get("exit_fallback")
        if spare:
            self.one_of(spare["exit"], list(u["final_voyage"]["exits"]), self.where("voyage.json", "/final_voyage/exit_fallback/exit"), "çıkış")

    def petition_promises(self, p):
        """politics.json: a promise made as the answer to a petition stands in the same lists as every other promise, so it needs its sentence."""
        for i, grievance in enumerate(p["grievances"]["definitions"]):
            for j, answer in enumerate(grievance["resolutions"]):
                if answer["kind"] == "promise" and self.fields(answer, ["promise", "due_watches", "text"], list(answer), self.where("politics.json", "/grievances/definitions/%d/resolutions/%d" % (i, j))):
                    self.text(answer["text"], self.where("politics.json", "/grievances/definitions/%d/resolutions/%d/text" % (i, j)), "label")
                    for key in ("kept_by_facts", "broken_by_facts"):
                        for k, fact in enumerate(answer.get(key, [])):
                            if fact not in self.facts:
                                self.r.error("CNT-REF-001", self.where("politics.json", "/grievances/definitions/%d/resolutions/%d/%s/%d" % (i, j, key, k)), "bilinmeyen olgu: %s" % fact)

    def openers(self, p):
        """Every grievance is opened by something: a fact, a stance, an origin or a written effect. A definition alone never reaches the player."""
        named = {node for name in self.f if name != SYSTEM_TEXTS and (name in EXPECTED or name.startswith("content/"))
                 for pointer, node in self.surveys[name]["mentions"] if not pointer.startswith("/grievances/definitions")}
        named |= {"grievance." + key.split("_after_")[0] for key in p["grievances"] if "_after_" in key}      # empty_chest_after_voyages_without_division
        for i, grievance in enumerate(p["grievances"]["definitions"]):
            if grievance["id"] not in named:
                self.r.error("CNT-REF-002", self.where("politics.json", "/grievances/definitions/%d/id" % i), "bu derdi hiçbir olgu, tutum ya da içerik açmıyor: %s" % grievance["id"])
            for j, answer in enumerate(grievance["resolutions"]):
                if "then" in answer and not (is_int(answer.get("severity_delta_at_division")) and answer["severity_delta_at_division"] < 0):
                    self.r.error("CNT-JSON-004", self.where("politics.json", "/grievances/definitions/%d/resolutions/%d/severity_delta_at_division" % (i, j)), "sonraki bölüşmeye bırakılan yarının sayısı yazılmamış")

    def rules_of_two_files(self, v):
        """Rules that one file states and another one carries out. Each was once written on one side only."""
        for name, path in RULES_OF_TWO_FILES:
            self.sentence_at(name, *path)
        e, plan, last = self.f["economy.json"], v["route_generation"], v["final_voyage"]
        reward = next(s for s in e["division_stances"] if s["id"] == "reward_one")
        self.whole(reward["rival_grievance_severity"], 1, reward["rival_grievance_severity_max"], self.where("economy.json", "/division_stances/reward_one/rival_grievance_severity"), "rakibin derdi")
        self.whole(reward["rival_grievance_severity_max"], 1, self.politics["grievances"]["maximum_severity"], self.where("economy.json", "/division_stances/reward_one/rival_grievance_severity_max"), "rakibin derdi")
        for i, state in enumerate(self.f["recovery.json"]["states"]):    # a flag that opens a collapse and closes the departure must fall with its exit
            flag = str(state["trigger"].get("state"))
            if flag.startswith("flag.") and {"id": flag, "value": False} not in state.get("sets_flags_on_any_exit", []):
                self.r.error("CNT-RECOV-001", self.where("recovery.json", "/states/%d/sets_flags_on_any_exit" % i), "çıkış seçilince bu bayrak false olmalı, yoksa gemi limanda kilitlenir: %s" % flag)
        commands, closed = [c["id"] for c in v["captain_commands"]["commands"]], plan["first_voyage_closed"]
        for key, node in (("/route_generation/first_voyage_closed/commands", closed["commands"]), ("/final_voyage/closed_commands/commands", last["closed_commands"]["commands"])):
            for i, command in enumerate(node):
                self.one_of(command, commands, self.where("voyage.json", key + "/%d" % i), "buyruk")
            if not {"command.press_on", "command.change_heading"} <= set(node):
                self.r.error("CNT-DUP-001", self.where("voyage.json", key), "seferin uzunluğu sabit, onu değiştiren iki buyruk da kapalı olmalı")
        if not {"command.send_for_officer", "command.answer_grievance"} <= set(last["closed_commands"]["commands"]):
            self.r.error("CNT-DUP-001", self.where("voyage.json", "/final_voyage/closed_commands/commands"), "son seferin hafif vardiyasından sonra sahne gelmez, sahne çağıran iki buyruk da kapalı olmalı")
        if "patrol_percent_add" not in str(v["contact_tiers"]["patrol_rule"]):
            self.r.error("CNT-DUP-001", self.where("voyage.json", "/contact_tiers/patrol_rule"), "devriye kuralı bölgenin payını (economy.json patrol_percent_add) anmıyor")
        self.same(sorted(closed["variants"]), sorted(r["id"] for r in v["route_variants"] if r["watches"]), self.where("voyage.json", "/route_generation/first_voyage_closed/variants"), "1. seferde kapalı rota biçimleri")
        if v["watch_scheduler"]["priority"][0]["id"] != "final_slot":
            self.r.error("CNT-DUP-001", self.where("voyage.json", "/watch_scheduler/priority/0"), "son seferde yalnızca final_voyage.slots karar verir; bu satır en üstte durmalı")
        for scene in sorted(set(NO_SHELF) - set(v["event_art"]["prop_places"]["crew_scene"]["not_in"])):
            self.r.error("CNT-DUP-001", self.where("voyage.json", "/event_art/prop_places/crew_scene/not_in"), "bu sahnede raf yok, mürettebat sahnesinin eşyası çizilmez: %s" % scene)
        late = next(f for f in self.politics["facts"] if f["id"] == "fact.overlong_cruise")
        cost = (str(next(g for g in self.politics["grievances"]["definitions"] if g["id"] == late["grievance"])["severity"]), "−%d" % -late["pillars"]["fairness"])
        line = self.f["progression.json"]["between_runs"]["abandoned_run"]["port_line_ninth"]
        for lang in ("tr", "en"):
            if not all(number in line[lang] for number in cost):
                self.r.error("CNT-DUP-001", self.where("progression.json", "/between_runs/abandoned_run/port_line_ninth/" + lang), "dokuzuncu kalkışın derdi ve Adaleti politics.json ile aynı değil: %s" % ", ".join(cost))

    def memory_lines(self, ports):
        """The end screen: every line a slot can pick is written, and every written line can be picked."""
        endings = ports["endings"]
        self.covered(endings["memory_lines"], {pick["line"] for slot in endings["memory_slots"] for pick in slot["pick_first"]}, self.where("content/ports.json", "/endings/memory_lines"), "hatıra satırı")

    def glossary(self, g):
        """content/glossary.json, SCHEMA.md section 18. IDs and empty texts are judged with all the others."""
        self.fields(g, ["schema_version", "id", "authority", "notes", "terms"], [], self.where(GLOSSARY))
        if not TERMS[0] <= len(g["terms"]) <= TERMS[1]:
            self.r.error("CNT-RANGE-001", self.where(GLOSSARY, "/terms"), "%d ile %d arasında terim olmalı: %d" % (TERMS + (len(g["terms"]),)))
        for i, term in enumerate(g["terms"]):
            where = self.where(GLOSSARY, "/terms/%d" % i)
            if not self.fields(term, ["id", "name", "match", "text"], [], where):
                continue
            self.known_id("term", term["id"], at(where, "id"))
            for lang in ("tr", "en"):
                starts = term["match"].get(lang)
                if not isinstance(starts, list) or not starts or not all(isinstance(s, str) and s.strip() and s == s.lower() for s in starts):
                    self.r.error("CNT-LOC-006", at(where, "match", lang), "en az bir sözcük başı, küçük harfle")
                if len(str(term["text"].get(lang)).split()) > LIMITS["note"]:
                    self.r.error("CNT-LOC-005", at(where, "text", lang), "açıklama en çok %d sözcük" % LIMITS["note"])
                if PLACEHOLDER_RE.search(str(term["text"].get(lang)) + str(term["name"].get(lang))):
                    self.r.error("CNT-LOC-003", at(where, "text", lang), "sözlükte yer tutucu olmaz")

    def first_run_words(self, option, where):
        """A second wording for the first run: on the button and on the promise, or on neither, and only for a promise the first run keeps in its own way."""
        promises = [(e, at(where, "effects", i)) for i, e in enumerate(option["effects"]) if e["op"] == "promise"]
        if FIRST_RUN_TEXT not in option and not any(FIRST_RUN_TEXT in e for e, _ in promises):
            return
        own = {r["id"] for r in self.f.get("voyage.json", {}).get("promise_rules", []) if r.get("kept_by_facts_first_run")}
        for node, here in [(option, where)] + promises:
            if FIRST_RUN_TEXT not in node:
                self.r.error("CNT-JSON-004", here, "eksik alan: %s (düğmede ve sözde birlikte yazılır)" % FIRST_RUN_TEXT)
            else:
                self.text(node[FIRST_RUN_TEXT], at(here, FIRST_RUN_TEXT), "label")
        if not any(e["id"] in own for e, _ in promises):
            self.r.error("CNT-REF-002", at(where, FIRST_RUN_TEXT), "voyage.json promise_rules bu söz için kept_by_facts_first_run yazmıyor")

    def origin(self, o):
        """The first pictures of the game: every origin decision and the election have a picture and say whose face is seen."""
        where = self.where("content/origin.json")
        places = [(d, at(where, "templates", i, "decisions", j)) for i, t in enumerate(o["templates"]) for j, d in enumerate(t["decisions"])]
        for node, here in places + [(o["election"], at(where, "election"))]:
            for key in ("art", "bust"):
                if key not in node:
                    self.r.error("CNT-JSON-004", here, "eksik alan: %s" % key)
            if "art" in node:
                self.picture(node["art"], at(here, "art"))
            if node.get("bust") is not None:
                self.bust(node["bust"], at(here, "bust"), CREW + ["harrow"])
            for i, option in enumerate(node["options"]):
                self.first_run_words(option, at(here, "options", i))

    def cast(self, c):
        """content/characters.json and the port people: accent colours come from the world ramps, faces have IDs, the captain has names to pick from."""
        ramps = self.f.get("ui-tokens.json", {}).get("world_ramps", {})
        colours = {str(x).upper() for ramp in ramps.values() if isinstance(ramp, list) for x in ramp}
        people = [(p, self.where("content/characters.json", "/core_crew/%d" % i)) for i, p in enumerate(c["core_crew"])]
        people += [(c[key], self.where("content/characters.json", "/" + key)) for key in ("harrow", "captain")]
        for i, port in enumerate(self.f.get("content/ports.json", {}).get("ports", [])):
            people += [(p, self.where("content/ports.json", "/ports/%d/people/%d" % (i, j))) for j, p in enumerate(port["people"]) if "visual" in p]
        for person, where in people:
            accent, faces = person["visual"]["accent_colour"], [e["id"] for e in person["visual"].get("expressions", [])]
            if colours and str(accent).upper() not in colours:
                self.r.error("CNT-TYPE-005", at(where, "visual", "accent_colour"), "vurgu rengi dünya rampalarında yok: %s" % accent)
            if len(set(faces)) != len(faces):
                self.r.error("CNT-ID-002", at(where, "visual", "expressions"), "yüz ifadesi iki kez yazılmış")
        for person, where in people[:len(c["core_crew"]) + 1] if ramps else ():      # the five and Harrow: an artist may not have to guess a skin
            for lang, line in person["visual"]["costume"].items():
                if not any("`%s`" % ramp in line for ramp in ramps if ramp.startswith("skin_")):
                    self.r.error("CNT-REF-002", at(where, "visual", "costume", lang), "ten rampası yazılmamış (ui-tokens.json world_ramps)")
        names, where = c["captain"]["ready_names"], self.where("content/characters.json", "/captain/ready_names")
        if len(names) != READY_NAMES:
            self.r.error("CNT-RANGE-001", where, "%d hazır ad olmalı: %d" % (READY_NAMES, len(names)))
        taken = {part for person, _ in people for part in str(person.get("name", "")).split()}
        if len(set(names)) != len(names) or set(names) & taken:
            self.r.error("CNT-ID-002", where, "hazır ad tekrar ediyor ya da oyundaki bir kişinin adı")

    def layers(self, stage, where):
        """voyage.json event_art: every scene is a whole stack of layers, each with a place."""
        wide, high = stage["stage"]["canvas"]
        left, top = (stage["stage"]["safe_area"][0] - wide) // 2, (stage["stage"]["safe_area"][1] - high) // 2
        for i, scene in enumerate(stage["scenes"]):
            here = at(where, "scenes", i)
            for port in scene.get("back_by_port", {}):
                self.ref("port", port, at(here, "back_by_port", port))
            for region in scene.get("sea_by_region", {}):
                self.ref("region", region, at(here, "sea_by_region", region))
            if not scene.get("layers"):
                self.r.error("CNT-JSON-004", here, "sahnenin katmanı yok")
            for j, layer in enumerate(scene.get("layers", [])):
                spot = at(here, "layers", j)
                if not self.fields(layer, LAYER_FIELDS[0], LAYER_FIELDS[1], spot):
                    continue
                self.one_of(layer["anchor"], ANCHORS, at(spot, "anchor"), "dayanak")
                self.one_of(layer.get("repeat", "x"), ["x", "xy"], at(spot, "repeat"), "yineleme")
                if str(layer["state"]).startswith("by_"):
                    self.one_of(layer["state"], stage["state_words"], at(spot, "state"), "durum sözü")
                for x in layer["x"] if isinstance(layer["x"], list) and layer["x"] else [layer["x"]]:
                    self.whole(x, left, left + wide, at(spot, "x"), "x")
                self.whole(layer["y"], top - 8, top + high, at(spot, "y"), "y")       # a back layer may stand a few pixels higher than the canvas
                self.conditions(layer.get("when", []), at(spot, "when"))
        for key, group in stage["prop_places"].items():
            for x in group["x"]:
                self.whole(x, left, left + wide, at(where, "prop_places", key, "x"), "x")
            for scene in group.get("scenes", []) + group.get("not_in", []):
                self.one_of(scene, [s["id"] for s in stage["scenes"]], at(where, "prop_places", key), "zemin sahnesi")

    def recovery(self):
        self.sentence_at("recovery.json", "port_moment")
        for i, state in enumerate(self.f.get("recovery.json", {}).get("states", [])):
            where = self.where("recovery.json", "/states/%d" % i)
            for place in state.get("places", []):
                exits = [e for e in state.get("exits", []) if e.get("place") in (place, "any")]
                if len(exits) < 2:
                    self.r.error("CNT-RECOV-001", where, "%s için en az iki çıkış olmalı: %s" % (place, state.get("id")))
                if not any(e.get("requires") == [] for e in exits):
                    self.r.error("CNT-RECOV-001", where, "%s için koşulsuz çıkış yok: %s" % (place, state.get("id")))
            self.people_lines(state.get("exits", []), at(where, "exits"))
            for j, e in enumerate(state.get("exits", [])):
                here = at(where, "exits", j)
                self.conditions(e.get("requires", []), at(here, "requires"))
                self.effects(e.get("effects", []), at(here, "effects"), e.get("requires", []), bounded=False, content=False)
                if not any(isinstance(x, dict) and is_int(x.get("delta")) and ((x["delta"] < 0) != (x.get("target") == "company.debt" or x["op"] == "pressure"))
                           or x.get("op") in ("fact", "injury") for x in e.get("effects", [])):
                    self.r.error("CNT-RECOV-001", here, "çıkışın bedeli yok: %s" % e.get("id"))

    def prizes(self, e):
        """economy.json prize_disposition: the four choices exist, are priced from real sources, and one is never closed."""
        for path in (("share_blocks", "account_rule"), ("share_blocks", "divisible_rule"), ("ledger_extension", "payment_order"), ("ledger_extension", "journal_rule"),
                     ("fees", "rule"), ("cargo_defaults", "rule"), ("injury_compensation", "due_rule")):
            self.sentence_at("economy.json", *path)
        if "fees" not in e["reserve"]["may_pay_for"]:
            self.r.error("CNT-DUP-001", self.where("economy.json", "/reserve/may_pay_for"), "fees.rule liman masrafını ihtiyattan da ödetir, bu listede fees yok")
        for key, field in (("sunk_enemy", "cargo_class_when_null"), ("effect_cargo", "cargo_class_when_missing")):
            self.one_of(e["cargo_defaults"][key][field], e["cargo_demand"]["classes"], self.where("economy.json", "/cargo_defaults/%s/%s" % (key, field)), "yük sınıfı")
        node, where = e["prize_disposition"], self.where("economy.json", "/prize_disposition")
        self.covered([o["id"] for o in node["options"]], PRIZE_CHOICES, at(where, "options"), "ganimet kararı")
        self.covered(node["prize_crew_hands"], TIERS, at(where, "prize_crew_hands"), "ganimet mürettebatı")
        for tier, hands in node["prize_crew_hands"].items():
            self.whole(hands, 0, 12, at(where, "prize_crew_hands", tier), "ganimet mürettebatı")
        self.one_of(node["cargo_class_when_null"], e["cargo_demand"]["classes"], at(where, "cargo_class_when_null"), "yük sınıfı")
        pressure = self.f.get("pressure.json", {})
        known = {"source": [x["id"] for x in pressure.get("sources", [])], "sink": [x["id"] for x in pressure.get("sinks", [])]}
        for i, o in enumerate(node["options"]):
            here = at(where, "options", i)
            self.text(o["name"], at(here, "name"), "label")
            self.text(o["line"], at(here, "line"), "line")
            for key in ("drawbacks", "good_when"):
                if not str(o.get(key) or "").strip():
                    self.r.error("CNT-JSON-004", at(here, key), "ne zaman seçileceği ve bedeli yazılmalı")
            for key, value in (o["pressure"] or {}).items():
                if key == "tiers":
                    for j, tier in enumerate(value):
                        self.one_of(tier, TIERS, at(here, "pressure", key, j), "kademe")
                elif pressure and value not in known.get(key, []):
                    self.r.error("CNT-REF-001", at(here, "pressure", key), "bilinmeyen Baskı kaynağı: %s" % value)
            self.effects(o["effects"], at(here, "effects"), (), bounded=False, content=False)
            for j, e in enumerate(o["effects"]):
                if e["op"] == "fact" and self.facts and e["id"] not in self.facts:
                    self.r.error("CNT-REF-001", at(here, "effects", j, "id"), "bilinmeyen olgu: %s" % e["id"])
            for j, reason in enumerate(o["closed_when"]):
                self.text(reason["reason"], at(here, "closed_when", j, "reason"), "line")
            if o["id"] == node["always_open"] and o["closed_when"]:
                self.r.error("CNT-OPT-002", at(here, "closed_when"), "her zaman açık karar kapatılamaz: %s" % o["id"])
        if node["always_open"] not in [o["id"] for o in node["options"]]:
            self.r.error("CNT-OPT-002", at(where, "always_open"), "her zaman açık ganimet kararı yok")

    def named_crew(self, p):
        """politics.json named_crew_state: every state is one a rule can set, and every list of absent people agrees with it."""
        node, where = p["named_crew_state"], self.where("politics.json", "/named_crew_state")
        states = [s["id"] for s in node["states"]]
        away = sorted(s["id"] for s in node["states"] if s["on_duty"] is False)
        for i, s in enumerate(node["states"]):
            self.text(s["name"], at(where, "states", i, "name"), "short")
        self.same(sorted(p["vote"]["named_ineligible"]), away, self.where("politics.json", "/vote/named_ineligible"), "oy veremeyen hâller")
        voyage = self.f.get("voyage.json", {}).get("event_selector", {}).get("participant_states")
        if voyage:
            self.same(sorted(voyage["unavailable"]), away, self.where("voyage.json", "/event_selector/participant_states"), "görevde olmayan hâller")
            self.same(sorted(voyage["available"]), sorted(set(states) - set(away)), self.where("voyage.json", "/event_selector/participant_states"), "görevdeki hâller")
        for key in ("first_hit", "next_hit"):
            self.one_of(node[key]["state"], away, at(where, key, "state"), "kişinin hâli")
        hit = node["hit"]
        self.whole(hit["crew_lost_at_least"], 1, 48, at(where, "hit", "crew_lost_at_least"), "Tayfa kaybı")
        self.covered(hit["range_post"], RANGES, at(where, "hit", "range_post"), "mesafe")
        for key, who in hit["range_post"].items():
            self.one_of(who, CREW, at(where, "hit", "range_post", key), "kişi")
        self.covered(hit["next_on_duty"], CREW, at(where, "hit", "next_on_duty"), "kişi")
        self.whole(node["first_hit"]["off_duty_watches_when_tended"], 1, node["first_hit"]["off_duty_watches"], at(where, "first_hit"), "yatılan vardiya")

    def same(self, left, right, where, what):
        if left is not None and right is not None and left != right:
            self.r.error("CNT-DUP-001", where, "%s iki dosyada farklı: %s / %s" % (what, left, right))

    def voyage(self, v):
        w = lambda pointer: self.where("voyage.json", pointer)
        run, shape = self.f.get("run.json", {}), v["run_shape"]
        structure = run.get("structure", {})
        for key in ("target_voyages", "successful_voyages", "target_watches"):
            self.same(shape[key], structure.get(key), w("/run_shape/" + key), key)
        for key in ("contacts_per_run", "full_combats_per_run"):
            self.same({k: shape[key][k] for k in ("min", "max")}, run.get(key), w("/run_shape/" + key), key)
        bag = v["watch_scheduler"]["bag"]
        total = sum(bag.values())
        mix = {k: 100 * n / total for k, n in bag.items()}
        self.same(mix, {k: float(x) for k, x in run["watch_mix_percent"].items()} if "watch_mix_percent" in run else None,
                  w("/watch_scheduler/bag"), "vardiya karışımı")
        self.same({"event_or_contact": 45, "quiet_command": 20, "systemic_observation": 15, "crew_politics": 20},
                  {k: round(x) for k, x in mix.items()}, w("/watch_scheduler/bag"), "omurga karışımı")
        for i, c in enumerate(v["captain_commands"]["commands"]):
            here = w("/captain_commands/commands/%d" % i)
            self.conditions(c["requires"] + c.get("requires_any", []), at(here, "requires"))
            self.effects(c["effects"], at(here, "effects"), c["requires"])
        self.people_lines(v["captain_commands"]["commands"], w("/captain_commands/commands"))
        self.aftermath(v["aftermath_orders"], w("/aftermath_orders"))
        self.layers(v["event_art"], w("/event_art"))
        self.observation_rules(v["observations"], w("/observations"))
        self.contact_rules(v["contact_flow"], w("/contact_flow"))
        self.contact_ships(w("/contact_tiers"))
        self.harrow_return(v["event_selector"]["harrow_return"], w("/event_selector/harrow_return"))
        self.flagship(v["flagship_change"], w("/flagship_change"))
        if not any(c["requires"] == [] and "requires_any" not in c and "system_requires" not in c for c in v["captain_commands"]["commands"]):
            self.r.error("CNT-OPT-002", w("/captain_commands"), "her zaman açık buyruk yok")
        for i, a in enumerate(v["port"]["actions"]):
            here = w("/port/actions/%d" % i)
            self.conditions(a["requires"], at(here, "requires"))
            self.effects(a["effects"], at(here, "effects"), a["requires"], bounded=False)
            self.whole(a["captain_actions"], 0, 1, at(here, "captain_actions"), "kaptan işi")
            if a["service"] is not None:
                self.one_of(a["service"], list(v["port"]["service_levels"]), at(here, "service"), "hizmet")
        for i, port in enumerate(self.f.get("content/ports.json", {}).get("ports", [])):
            for service in port.get("services", {}):
                self.one_of(service, list(v["port"]["service_levels"]), self.where("content/ports.json", "/ports/%d/services/%s" % (i, service)), "hizmet")
        budget = v["text_time_budget"]
        for name, minutes in minute_totals(budget).items():
            low, high = budget["target_minutes"]["min"], budget["target_minutes"]["max"]
            if not low <= minutes["typical"] <= high:
                self.r.error("CNT-PACE-001", w("/text_time_budget/profiles/" + name), "olağan süre bandın dışında: %.1f" % minutes["typical"])
        if run and self.pacing:
            stats = simulate_pacing(v, run, self.f.get("pressure.json", {}), runs=400)
            for code, message in pacing_problems(stats, v):
                self.r.error(code, w("/watch_scheduler"), message)

    def aftermath(self, node, where):
        """voyage.json aftermath_orders: each order has words and changes something. Its IDs share a prefix with the rules of conditions.json."""
        for i, order in enumerate(node["orders"]):
            here = at(where, "orders", i)
            if not self.fields(order, ["id", "name", "line", "requires", "effects", "system", "good_when"], ["handler", "line_person", "line_without"], here):
                continue
            self.known_id("aftermath", order["id"], at(here, "id"))
            self.text(order["name"], at(here, "name"), "label")
            self.text(order["line"], at(here, "line"), "line")
            self.conditions(order["requires"], at(here, "requires"))
            self.effects(order["effects"], at(here, "effects"), order["requires"])
            if not order["effects"] and not order["system"]:
                self.r.error("CNT-OPT-004", here, "emrin hiçbir etkisi yok")
        self.people_lines(node["orders"], at(where, "orders"))

    def observation_rules(self, node, where):
        for i, kind in enumerate(node["kinds"]):
            here = at(where, "kinds", i, "formats")
            for name in sorted(set(kind["placeholders"]) - set(kind.get("formats", {}))):
                self.r.error("CNT-JSON-004", here, "yer tutucunun biçimi yazılmamış: {%s}" % name)
            for name in sorted(set(kind.get("formats", {})) - set(kind["placeholders"])):
                self.r.error("CNT-JSON-003", at(here, name), "bu türün böyle bir yer tutucusu yok: {%s}" % name)

    def contact_rules(self, node, where):
        """One order per stance is never closed, so a contact cannot lock."""
        orders = {o["id"]: o for o in node["orders"]}
        for stance in STANCES:
            order = node["always_legal_order"].get(stance)
            if order is None:
                self.r.error("CNT-JSON-004", at(where, "always_legal_order"), "her zaman açık emir yazılmamış: %s" % stance)
            elif order not in orders or str(orders[order][stance]).startswith("Closed"):
                self.r.error("CNT-REF-002", at(where, "always_legal_order", stance), "%s duruşunda bu emir kapalı: %s" % (stance, order))

    def contact_ships(self, where):
        """contact_tiers.empty_rule: whatever the content files hold, the game finds a ship for every tier and stance that the rules can ask for."""
        ships, run = self.f.get("combat/enemies.json", {}).get("enemies", []), self.f.get("run.json", {})
        if not ships or not run:
            return
        drawn = {tier for plan in run["hunt_plans"].values() if isinstance(plan, dict) for tier, percent in plan["tier_percent"].items() if percent}
        drawn |= {run["learning_voyage"]["replacement"], run["final_voyage"]["temptation"]["tier"]}
        for tier, stance in [(t, s) for t in sorted(drawn) for s in STANCES] + [("patrol", "hunter")]:      # hunts ask for quarry and wary, an escort for a hunter of the same tiers
            tiers = self.enemy_tiers(tier, stance) or []
            if not any(e.get("tier") in tiers and (stance not in CHASE_ROLES or (e.get("chase_plan") or {}).get("player_role") == CHASE_ROLES[stance]) for e in ships):
                self.r.error("CNT-REF-002", at(where, "hunter_combat_tier" if stance == "hunter" else "combat_tier"), "bu kademe ve duruş için hiçbir düşman yok: %s, %s" % (tier, stance))

    def harrow_return(self, node, where):
        for i, row in enumerate(node["by_flag"]):
            self.whole(row["due_voyage"], 1, 5, at(where, "by_flag", i, "due_voyage"), "sefer")
            event = self.by_id.get(row["event"])
            if event and not any(isinstance(c, dict) and (c.get("state"), c.get("operator"), c.get("value")) == (row["flag"], "equals", True) for c in event[1]["eligible"]):
                self.r.error("CNT-REF-002", at(where, "by_flag", i, "event"), "%s olayı %s koşulunu taşımıyor" % (row["event"], row["flag"]))

    def flagship(self, node, where):
        ships = {e.get("id"): e for e in self.f.get("combat/enemies.json", {}).get("enemies", [])}
        limits = self.f.get("economy.json", {}).get("ship_limits")
        if "economy.json" in self.f and not limits:
            self.r.error("CNT-JSON-004", self.where("economy.json", "/ship_limits"), "gemi sınırları yok")
        for i, row in enumerate(node["eligible_enemies"]):
            here = at(where, "eligible_enemies", i)
            if ships and ships.get(row["enemy"], {}).get("ship_class") != node["ship_class"]:
                self.r.error("CNT-REF-002", at(here, "enemy"), "yeni gemi %s sınıfından olmalı: %s" % (node["ship_class"], row["enemy"]))
            for key in row["maximum_change"] if limits else ():
                self.one_of(key, ["ship." + k for k in limits], at(here, "maximum_change", key), "gemi sınırı")
            changes = list(row["maximum_change"].values())
            if not (min(changes) < 0 < max(changes)):
                self.r.error("CNT-RANGE-001", at(here, "maximum_change"), "fark iki yönlü olmalı: biri artar, biri azalır")
            self.text(row["text"], at(here, "text"), "label")

    def progression(self, p):
        w = lambda pointer: self.where("progression.json", pointer)
        rules = self.f.get("combat/cards.json", {}).get("deck_rules", {})
        deck = p["deck"]
        self.same([deck["start"], deck["healthy"]["min"], deck["healthy"]["max"], deck["hard_ceiling"]],
                  [rules[k] for k in ("starter_size", "healthy_min", "healthy_max", "hard_cap")] if len(rules) >= 4 else None,
                  w("/deck"), "deste sınırları")
        for column in ("low", "typical", "high"):
            size = sum(row[column] for row in deck["budget"]["rows"])
            if not deck["healthy"]["min"] <= size <= (deck["healthy"]["max"] if column != "high" else deck["hard_ceiling"]):
                self.r.error("CNT-RANGE-001", w("/deck/budget"), "%s bütçe %d kartta bitiyor" % (column, size))
        for i, source in enumerate(p["equipment"]["sources"]):
            if "percent_by_tier" in source:
                here = w("/equipment/sources/%d" % i)
                self.covered(source["percent_by_tier"], TIERS, at(here, "percent_by_tier"), "kademe")
                self.covered(source["item_tier_by_tier"], [t for t, n in source["percent_by_tier"].items() if n], at(here, "item_tier_by_tier"), "parçanın kademesi")
                for j, choice in enumerate(source["dispositions"]):
                    self.one_of(choice, PRIZE_CHOICES, at(here, "dispositions", j), "ganimet kararı")
        slots, vocabulary = [s["id"] for s in p["equipment"]["slots"]], p["equipment"]["effect_vocabulary"]
        pool = p["equipment"]["starter_pool"]
        if len(pool) != 8 or any(sum(e["slot"] == s for e in pool) != 2 for s in slots):
            self.r.error("CNT-RANGE-001", w("/equipment/starter_pool"), "8 parça, her yuvada 2 parça olmalı")
        for i, e in enumerate(pool):
            here = w("/equipment/starter_pool/%d" % i)
            self.one_of(e["slot"], slots, at(here, "slot"), "yuva")
            for side in ("gives", "costs"):
                if not e[side]:
                    self.r.error("CNT-OPT-004", at(here, side), "her parça bir şey verir ve bir şey ister")
                for j, x in enumerate(e[side]):
                    self.one_of(x["op"], list(vocabulary), at(here, side, j), "donanım etkisi")
                    if x["op"] == "rule":
                        self.one_of(x["id"], list(p["equipment"]["rules"]), at(here, side, j), "donanım kuralı")
        between = p["between_runs"]
        opened, last = collections.Counter(between["base_pool"]), 0
        for i, step in enumerate(between["order"]):
            if step["at_pages"] <= last:
                self.r.error("CNT-RANGE-001", w("/between_runs/order/%d" % i), "sayfa sayısı artmalı")
            last = step["at_pages"]
            opened.update(step["opens"])
        self.same(dict(opened), between["target_pool"], w("/between_runs/target_pool"), "açılan içerik toplamı")
        self.same(between["base_pool"]["articles"] + between["articles_unwritten"], between["target_pool"]["articles"], w("/between_runs/articles_unwritten"), "yazılmış ve yazılacak Madde toplamı")
        leave = str(between["abandoned_run"]["rule"])
        if "at any time" not in leave or "in any port call" in leave:
            self.r.error("CNT-DUP-001", w("/between_runs/abandoned_run/rule"), "tur her an bırakılır (difficulty.json ve 06 Bölüm 3.1 ile aynı kural)")
        people = p["backgrounds"]["list"]
        steps = {s["id"] for s in between["order"]} | {"start"}
        if len(people) != between["target_pool"]["backgrounds"] or sum(b["unlock"] == "start" for b in people) != between["base_pool"]["backgrounds"]:
            self.r.error("CNT-RANGE-001", w("/backgrounds/list"), "geçmiş sayısı açılış sırasıyla uyuşmuyor")
        for i, b in enumerate(people):
            here = w("/backgrounds/list/%d" % i)
            self.one_of(b["unlock"], steps, at(here, "unlock"), "açılış")
            for side in ("strength", "liability"):
                for j, x in enumerate(b[side]["changes"]):
                    if x["op"] != "rule":
                        self.effect(x, at(here, side, "changes", j), [{"state": x.get("target"), "operator": "greater_than_or_equal", "value": 999}], True, True)

    def difficulty(self, d):
        w = lambda pointer: self.where("difficulty.json", pointer)
        run = self.f.get("run.json", {})
        ids = [x["id"] for x in d["levels"]]
        self.same(sorted(ids), sorted(run["difficulties"]) if "difficulties" in run else None, w("/levels"), "zorluk listesi")
        target = run.get("acceptance", {}).get("R1_competent_win_percent")
        self.same(next(x for x in d["levels"] if x["id"] == "normal")["planned_win_percent"], target, w("/levels"), "olağan kazanma bandı")
        for i, row in enumerate(d["visibility"]["rows"]):
            here = w("/visibility/rows/%d" % i)
            self.one_of(row["level"], list(d["visibility"]["levels"]), at(here, "level"), "görünürlük")
            how = row["how"]                                            # {min} and {max}: the two ends of a range on the voyage card, SCHEMA.md section 3.2
            self.text({lang: str(line).replace("{min}", "").replace("{max}", "") for lang, line in how.items()} if is_text(how) else how, at(here, "how"))
        listed = {r["value"] for r in d["visibility"]["rows"]}
        if len(listed) != len(d["visibility"]["rows"]):
            self.r.error("CNT-ID-002", w("/visibility/rows"), "aynı değer iki kez yazılmış")
        for value in sorted(set(SEEN_BEFORE_THE_CHOICE) - listed):
            self.r.error("CNT-SYS-001", w("/visibility/rows"), "seçmeden önce görünmesi gereken değerin satırı yok: %s" % value)

    def accessibility(self, a):
        w = lambda pointer: self.where("accessibility.json", pointer)
        seen = set()
        for i, s in enumerate(a["settings"]):
            here = w("/settings/%d" % i)
            if s["id"] in seen:
                self.r.error("CNT-ID-002", at(here, "id"), "ayar iki kez yazılmış: %s" % s["id"])
            seen.add(s["id"])
            if s["type"] in ("toggle", "percent", "choice") and s["default"] not in s["values"]:
                self.r.error("CNT-TYPE-005", at(here, "default"), "başlangıç değeri listede yok")
        for key in sorted(set(PROMISED_SETTINGS) - seen):
            self.r.error("CNT-SYS-001", w("/settings"), "08 belgesinin söz verdiği ayar yok: %s" % key)
        for i, key in enumerate(a["first_launch_questions"]):
            self.one_of(key, seen, w("/first_launch_questions/%d" % i), "ayar")
        scale = next((s for s in a["settings"] if s["id"] == "accessibility.text_scale"), {"values": [0]})
        if max(scale["values"]) < 200:
            self.r.error("CNT-RANGE-001", w("/settings"), "yazı yüzde 200'e kadar büyümeli")

    # ---- system texts
    def system_texts(self):
        """Every grievance, answer, voter, stance, stage and first-run note has its words, and no line stands twice."""
        parts = ["petitions", "cohort_petitions", "closed_by_deed", "challenge", "division", "pressure", "settlement", "moments", "contact", "named_crew", "combat", "content_note", "tutorial"]
        data, where = self.f[SYSTEM_TEXTS], self.where(SYSTEM_TEXTS)
        self.fields(data, ["schema_version", "id", "authority", "notes"] + parts, [], where)
        for part in parts:
            if part in data:
                check = getattr(self, "texts_" + part)
                guard(self, SYSTEM_TEXTS, lambda _: check(data[part], at(where, part)))
        seen = {}
        for pointer, node in walk({k: data[k] for k in parts if k in data}):
            for lang, value in node.items() if is_text(node) else ():
                first = seen.setdefault((lang, str(value).strip()), pointer)
                if first != pointer:
                    self.r.error("CNT-SYS-003", at(where, *(pointer.split("/")[1:] + [lang])), "aynı metin iki yerde: %s" % first)

    def covered(self, found, needed, where, what, allowed=None):
        """Report what has no text yet and what has a text nobody asks for."""
        found = list(found)
        for key in sorted(set(needed) - set(found)):
            self.r.error("CNT-SYS-001", where, "%s için metin yok: %s" % (what, key))
        for key in sorted({str(k) for k in found if k not in (allowed or needed)}):
            self.r.error("CNT-SYS-002", where, "%s listede yok: %s" % (what, key))
        for key in sorted({str(k) for k in found if found.count(k) > 1}):
            self.r.error("CNT-SYS-002", where, "%s iki kez yazılmış: %s" % (what, key))

    def words(self, node, where, limit, fills=()):
        """One text. fills names the placeholders the rule behind this line can fill in; the captain's name always works."""
        self.text(node, where, limit)
        for lang, value in node.items() if is_text(node) else ():
            for match in PLACEHOLDER_RE.finditer(str(value)):
                name = re.split(r"[:|]", match.group(1))[0]
                if name in PLACEHOLDERS and name != "captain_name" and name not in fills:
                    self.r.error("CNT-LOC-003", at(where, lang), "bu satırda doldurulamayan yer tutucu: {%s}" % name)

    def spoken(self, node, needed, where, limit="line", fills=(), what="konuşan", allowed=None):
        self.covered(node, needed, where, what, allowed)
        for key, line in node.items():
            self.words(line, at(where, key), limit, fills)

    def texts_petitions(self, items, where):
        stand_in = self.f[SYSTEM_TEXTS]["cohort_petitions"]["speaks_for"]
        self.covered([p["grievance"] for p in items], self.grievances, where, "dert")
        for i, item in enumerate(items):
            here, rule = at(where, i), self.grievances.get(item["grievance"])
            if not self.fields(item, ["grievance", "presented", "answers", "refuse"], [], here) or rule is None:
                continue
            owner = rule["owner"]                                       # a person, or "beneficiary" and "rival": anyone
            self.spoken(item["presented"], [owner, stand_in[owner]] if owner in CREW else PEOPLE, at(here, "presented"))
            answering = [owner] if owner in CREW else CREW
            self.covered([a["resolution"] for a in item["answers"]], [x["id"] for x in rule["resolutions"]], at(here, "answers"), "çözüm yolu")
            for j, answer in enumerate(item["answers"]):
                self.answer(answer, ["resolution", "label", "reply"], answering, at(here, "answers", j))
            self.answer(item["refuse"], ["label", "reply"], answering, at(here, "refuse"))

    def answer(self, node, fields, speakers, where):
        if self.fields(node, fields, [], where):
            self.words(node["label"], at(where, "label"), "label")
            self.spoken(node["reply"], speakers, at(where, "reply"), "result", ["threshold"])

    def texts_cohort_petitions(self, node, where):
        if not self.fields(node, ["speaks_for", "replies"], [], where):
            return
        self.covered(node["speaks_for"], CREW, at(where, "speaks_for"), "dert sahibi")
        for who, cohort in node["speaks_for"].items():
            led = self.politics.get("crew", {}).get(who, {}).get("leads")
            self.one_of(cohort, [led] if led else COHORTS, at(where, "speaks_for", who), "sahibin grubu")
        self.covered(node["replies"], COHORTS, at(where, "replies"), "grup")
        for cohort, replies in node["replies"].items():
            self.spoken(replies, PETITION_ENDS, at(where, "replies", cohort), "result", what="cevap")

    def texts_closed_by_deed(self, node, where):
        self.spoken(node, PEOPLE, where, "result")

    def texts_challenge(self, node, where):
        if not self.fields(node, ["warning", "stood_down", "openings", "last_actions", "call", "votes", "results", "after_held", "after_lost"], [], where):
            return
        rules = self.politics
        challengers = rules["challenge"]["challenger_order"] + ["cohort"]
        self.words(node["warning"], at(where, "warning"), "result", ["name", "watches"])
        self.words(node["stood_down"], at(where, "stood_down"), "result", ["name"])
        for key in ("openings", "after_held", "after_lost"):
            self.spoken(node[key], challengers, at(where, key), what="aday")
        self.spoken(node["call"], CHALLENGE_CALLERS, at(where, "call"), "result")
        self.covered(node["votes"], PEOPLE, at(where, "votes"), "oy veren")
        for who, sides in node["votes"].items():
            self.spoken(sides, ["with", "against"], at(where, "votes", who), fills=["value"], what="oy")
        self.spoken(node["results"], CHALLENGE_RESULTS, at(where, "results"), "result", ["name"], "sonuç")
        self.covered([a["action"] for a in node["last_actions"]], [o["id"] for o in rules["last_actions"]["options"]], at(where, "last_actions"), "son hamle")
        for i, action in enumerate(node["last_actions"]):
            here, ways = at(where, "last_actions", i), [(action, ())]
            if action["action"] == "stand_on_the_record":
                if not self.fields(action, ["action", "by_pillar"], [], here):
                    continue
                self.covered(action["by_pillar"], PILLARS, at(here, "by_pillar"), "sütun")
                ways = [(way, ("by_pillar", pillar)) for pillar, way in action["by_pillar"].items()]
            for way, path in ways:
                fields = ["say", "answer"] + (["exposed"] if action["action"] in LATE_EXPOSURE else [])
                if self.fields(way, fields + ([] if path else ["action"]), [], at(here, *path)):
                    for key in fields:
                        self.words(way[key], at(here, *(path + (key,))), "line" if key == "say" else "result", ["name", "to", "amount", "watches"])

    def texts_division(self, node, where):
        if not self.fields(node, ["reactions", "reward", "concealed", "concealed_answers"], [], where):
            return
        stances = self.f["economy.json"]["division_stances"]
        reward, rivals = node["reward"], [v for s in stances for v in s.get("rivals", {}).values()]
        self.fields(reward, ["stances", "receives", "passed_over", "looks_on"], [], at(where, "reward"))
        self.covered([s for part in node["reactions"] + [reward] for s in part["stances"]], [s["id"] for s in stances], where, "bölüşme tutumu")
        for i, part in enumerate(node["reactions"]):
            if self.fields(part, ["stances", "lines"], [], at(where, "reactions", i)):
                self.spoken(part["lines"], PEOPLE, at(where, "reactions", i, "lines"))
        for key, people in (("receives", CREW), ("passed_over", rivals), ("looks_on", COHORTS)):
            self.spoken(reward[key], people, at(where, "reward", key))
        self.covered(node["concealed"], CONCEALED, at(where, "concealed"), "saklama satırı")
        for key, line in node["concealed"].items():
            self.words(line, at(where, "concealed", key), "result", CONCEALED.get(key, ()))
        answers = at(where, "concealed_answers")                         # the two buttons under rooke_names_price
        self.covered(node["concealed_answers"], CONCEALED_ANSWERS, answers, "Rooke'a cevap")
        for key, answer in node["concealed_answers"].items():
            if self.fields(answer, ["label", "reply"], [], at(answers, key)):
                self.words(answer["label"], at(answers, key, "label"), "label", CONCEALED["rooke_names_price"])
                self.words(answer["reply"], at(answers, key, "reply"), "result", CONCEALED["rooke_names_price"])

    def texts_pressure(self, node, where):
        if not self.fields(node, ["rises", "falls", "late_voyage"], [], where):
            return
        if self.fields(node["late_voyage"], ["speaker", "text"], [], at(where, "late_voyage")):
            self.one_of(node["late_voyage"]["speaker"], CREW, at(where, "late_voyage", "speaker"), "konuşan")
            self.words(node["late_voyage"]["text"], at(where, "late_voyage", "text"), "line")
        stages = sorted(self.f["pressure.json"]["stages"], key=lambda s: s["index"])
        for key, needed in (("rises", stages), ("falls", stages[:-1])):    # nobody falls into the highest stage
            self.covered([x["stage"] for x in node[key]], [s["id"] for s in needed], at(where, key), "Baskı aşaması")
            for i, item in enumerate(node[key]):
                if self.fields(item, ["stage", "speaker", "text"], [], at(where, key, i)):
                    self.one_of(item["speaker"], CREW, at(where, key, i, "speaker"), "konuşan")
                    self.words(item["text"], at(where, key, i, "text"), "line")

    def texts_settlement(self, node, where):
        """The two buttons under a promise that is still open when the account is closed."""
        if not self.fields(node, ["open_promise"], [], where):
            return
        self.covered(node["open_promise"], PROMISE_ANSWERS, at(where, "open_promise"), "söze cevap")
        for key, answer in node["open_promise"].items():
            here = at(where, "open_promise", key)
            if self.fields(answer, ["label", "reply"], [], here):
                self.words(answer["label"], at(here, "label"), "label", ["amount", "to"])
                self.words(answer["reply"], at(here, "reply"), "result", ["amount", "to"])

    def texts_moments(self, items, where):
        self.covered([m["moment"] for m in items], MOMENTS, where, "an")
        for i, item in enumerate(items):
            here = at(where, i)
            if not self.fields(item, ["moment", "facts", "lines"], [], here):
                continue
            if not item["lines"] or not item["facts"] and item["moment"] != "first_death":
                self.r.error("CNT-SYS-001", here, "anın olgusu veya konuşanı yok: %s" % item["moment"])
            for j, fact in enumerate(item["facts"]):
                if fact not in self.facts:
                    self.r.error("CNT-REF-001", at(here, "facts", j), "bilinmeyen olgu: %s" % fact)
            self.spoken(item["lines"], MOMENTS.get(item["moment"], ()), at(here, "lines"), allowed=PEOPLE)

    def texts_named_crew(self, node, where):
        self.filled(node, NAMED_LINES, where, "kişinin hâli")

    def texts_contact(self, node, where):
        self.filled(node, {"unknown_sail": [], "unknown_flag": []}, where, "yalın temas")
        if "unknown_flag" in node:
            self.text(node["unknown_flag"], at(where, "unknown_flag"), "short")                     # it stands where flag_shown of a written contact stands

    def texts_combat(self, node, where):
        self.filled(node, COMBAT_LINES, where, "savaş uyarısı")

    def texts_content_note(self, node, where):
        self.text(node, where, "result")
        if any(PLACEHOLDER_RE.search(str(value)) for value in node.values()):
            self.r.error("CNT-LOC-003", where, "içerik notunda yer tutucu olmaz")

    def filled(self, node, needed, where, what):
        """Lines of the log that carry a fact: every placeholder of the rule must stand in the text."""
        self.covered(node, needed, where, what)
        for key, line in node.items():
            self.words(line, at(where, key), "result", needed.get(key, ()))
            for name in needed.get(key, ()):
                if is_text(line) and not re.search(r"\{%s[:|}]" % name, str(line.get("tr"))):
                    self.r.error("CNT-LOC-003", at(where, key), "satır bilgisini taşımıyor, eksik yer tutucu: {%s}" % name)

    def texts_tutorial(self, items, where):
        points = {p["at"]: p["opens"] for p in self.f["voyage.json"]["first_run"]["disclosure"]}
        self.covered([p["at"] for p in items], points, where, "öğretici anı")
        for i, item in enumerate(items):
            here = at(where, i)
            if not self.fields(item, ["at", "notes"], [], here):
                continue
            opens = [n["opens"] for n in item["notes"]]                  # one opened thing may take several notes
            self.covered(sorted(set(opens)), points.get(item["at"], []), at(here, "notes"), "açılan şey")
            for j, note in enumerate(item["notes"]):
                if self.fields(note, ["opens", "speaker", "text"], [], at(here, "notes", j)):
                    self.one_of(note["speaker"], ["crew.mercer", None], at(here, "notes", j, "speaker"), "konuşan")
                    self.words(note["text"], at(here, "notes", j, "text"), "hint", ["threshold"] if note["opens"] == "the goal" else ())

    # ---- counts
    def count(self):
        sizes = {name: len(self.items[name]) for name in LISTS}
        sizes.update(regions=len(self.defined["region"]), ports=len(self.defined["port"]), cards=len(self.defined["card"]),
                     enemies=len(self.defined["enemy"]), equipment=len(self.defined["equipment"]), backgrounds=len(self.defined["background"]), glossary=len(self.defined["term"]))
        for name, target, floor in COUNTS:
            self.r.counts[name] = {"have": sizes[name], "target": target, "floor": floor}
        if self.items["epilogues"]:
            for slot in EPILOGUE_SLOTS:
                for result in RUN_RESULTS:
                    if not any(e.get("slot") == slot and e.get("fallback") is True and result in e.get("results", []) for e, _ in self.items["epilogues"]):
                        self.r.add(MISSING, "CNT-BUDGET-002", BASE + "/content", "", "yedek kapanış yok: %s, %s" % (slot, result))
        if self.items["events"]:
            evergreen = {e.get("family") for e, _ in self.items["events"] if e.get("pool") == "evergreen"}
            for family in sorted(set(self.families) - evergreen):
                self.r.add(MISSING, "CNT-BUDGET-002", BASE + "/content", "", "evergreen olayı olmayan aile: %s" % family)


def guard(validator, name, check):
    """A system file with an unexpected shape gives one clear error instead of a crash."""
    try:
        check(validator.f[name])
    except BROKEN as exc:
        validator.r.error("CNT-JSON-004", validator.where(name), "beklenen yapı bozuk: %s %s" % (type(exc).__name__, exc))


# ------------------------------------------------------------------ documents
def handler_list(data):
    """(pointer, handler ID) for every handler key and every row of a root table handlers."""
    return root_handlers(data) + [(pointer + "/handler", node["handler"]) for pointer, node in walk(data) if isinstance(node, dict) and "handler" in node]


def root_handlers(data):
    root = data.get("handlers") if isinstance(data, dict) else None
    return [("/handlers/" + key, value) for key, value in (root.items() if isinstance(root, dict) else ())]


def rule_names(files):
    """Handler IDs that have no handler key of their own: equipment and background effects of op rule, and the oaths."""
    names = {o["id"] for o in files.get("difficulty.json", {}).get("oaths", {}).get("list", [])}
    for _, node in walk(files.get("progression.json", {})):
        if isinstance(node, dict) and node.get("op") == "rule" and isinstance(node.get("id"), str):
            names.add(node["id"])
    return names


def load_documents(root):
    return {key: (Path(root) / name).read_text(encoding="utf-8-sig") for key, name in DOCUMENTS.items() if (Path(root) / name).is_file()}


def part(text, start, stop):
    """The lines from the heading start up to the heading stop."""
    begin = text.find(start)
    end = text.find(stop, begin + 1)
    return text[max(begin, 0):end if end > 0 else len(text)] if begin >= 0 else ""


def table_rows(text):
    return [[c.strip() for c in line.strip().strip("|").replace("\\|", "\0").split("|")] for line in text.splitlines()
            if line.startswith("|") and not set(line) <= set("|-: ")]


def ticked(text):
    return re.findall(r"`([^`]+)`", text)


CAMEL_RE = re.compile(r"\b(?:[A-Z][a-z]+){2,}\b")
SCENE_GROUPS = {"Deniz": None, "Liman açığı": "harbour", "Rıhtım": "quay", "Güverte, odalar ve masalar": ""}
SEA_SCENES = ["open_sea", "storm_sea", "shoal_water", "wreck_ground"]
NO_SHELF = SEA_SCENES + ["main_deck", "quay", "harbour", "chart_table", "capstan_head"]       # 08 section 7.3: a crew scene draws no prop here


def layers_of_the_table(text):
    """08-gorsel-ses-arayuz.md section 7.3: scene -> layers, in the shape of voyage.json event_art.scenes[].layers."""
    out, group = collections.defaultdict(list), None
    for line in text.splitlines():
        title = re.match(r"\*([^*:]+)(:.*)?\*$", line)
        if title:
            group = title.group(1).strip() if title.group(1).strip() in SCENE_GROUPS else None
        cells = table_rows(line)
        if not cells or group is None or not re.match(r"^\d+$", cells[0][1 if SCENE_GROUPS[group] == "" else 0]):
            continue
        cells = cells[0]
        if SCENE_GROUPS[group] is None:
            scenes, cells = SEA_SCENES if cells[1] == "hepsi" else ticked(cells[1]), cells[2:]
        elif SCENE_GROUPS[group] == "":
            scenes, cells = ticked(cells[0]), cells[2:]
        else:
            scenes, cells = [SCENE_GROUPS[group]], cells[1:]
        numbers = [[int(n) for n in re.findall(r"-?\d+", c.replace("−", "-"))] for c in cells[3:5]]
        layer = {"asset": ticked(cells[0])[0].replace("env_sea_<bölge>", "env_sea_bahama").replace("port_<liman>_back", "port_harbour_back"), "state": ticked(cells[1])[0],
                 "anchor": ticked(cells[2])[0], "x": numbers[0] if len(numbers[0]) > 1 else numbers[0][0], "y": numbers[1][0]}
        if ticked(cells[5]):
            layer["repeat"] = ticked(cells[5])[0]
        words = ticked(cells[6])
        if words[:1] == ["route.tag"]:
            layer["when"] = [{"state": "route.tag", "operator": "equals", "value": words[1]}]
        elif words:
            limits = [int(n) for n in re.findall(r"\d+", cells[6])]
            low = [{"state": words[0], "operator": "greater_than_or_equal", "value": limits[0]}] if "≤" not in cells[6] else []
            high = [{"state": words[0], "operator": "less_than_or_equal", "value": limits[-1]}] if "≤" in cells[6] or len(limits) == 2 else []
            layer["when"] = low + high
        for scene in scenes:
            out[scene].append(layer)
    return out


RULES_OF_TWO_FILES = [                                                  # sentences without which one of the two sides has to guess
    ("economy.json", ("injury_compensation", "berth_rule")), ("economy.json", ("ledger_extension", "equipment_postings", "rule")), ("politics.json", ("challenge", "timing_rule")),
    ("politics.json", ("challenge", "forced_rule")), ("voyage.json", ("route_generation", "when")), ("voyage.json", ("final_voyage", "closed_commands", "rule")),
    ("run.json", ("settlement", "share_floor", "rule")), ("run.json", ("final_voyage", "opening_fire_rule")),
    ("voyage.json", ("contact_tiers", "empty_rule")), ("voyage.json", ("watch_scheduler", "contact_plan", "percent_max_rule")),
    ("economy.json", ("concealment", "warning", "reset_rule")), ("politics.json", ("grievances", "decay", "rule"))]


SEEN_BEFORE_THE_CHOICE = ["the grievance a choice opens", "income band of a voyage", "wounds, deaths and cards of an option"]
PROMISED_SETTINGS = ["display.language", "display.window", "display.resolution", "accessibility.mono", "accessibility.mute_in_background"]
POSTING_RE = re.compile(r"([a-z_]+) x ([a-z_]+): ((?:[^;.]|\.(?=[a-z]))+)")


def check_postings(economy, ledger, report):
    """economy.json ledger_extension: every posting that a sentence spells out stands on a path that the ledger allows, version 1 and 2 together."""
    more, first = economy["ledger_extension"], json.loads(ledger)["legal_stage_kind_accounts"]
    for table in ("effect_postings", "equipment_postings"):
        for key, line in more[table].items():
            for stage, kind, postings in POSTING_RE.findall(line):
                legal = first.get(stage, {}).get(kind, []) + more["legal_stage_kind_accounts"].get(stage, {}).get(kind, [])
                for account in re.findall(r"((?:company|captain|crew|ship|external)\.[a-z_]+) [-+]", postings):
                    if account not in legal:
                        report.error("CNT-REF-002", (BASE + "/economy.json", "/ledger_extension/%s/%s" % (table, key)), "defter bu kaydı kabul etmez: %s x %s %s" % (stage, kind, account))


def check_packages(text, production, report):
    """gelistirme-paketleri.csv is a plan that can be walked: every package waits only for packages that exist, never for itself, and its criteria are counted."""
    where = (DOCUMENTS["packages"], "")
    rows = list(csv.DictReader(text.splitlines()))
    waits = {row["package_id"]: [d for d in row["depends_on"].split("|") if d != "none"] for row in rows}
    if len(waits) != len(rows):
        report.error("CNT-ID-002", where, "paket kimliği iki kez yazılmış")
    for name, needs in sorted(waits.items()):
        for other in sorted(set(needs) - set(waits)):
            report.error("CNT-REF-004", where, "%s olmayan bir paketi bekliyor: %s" % (name, other))
    left = {name: set(needs) & set(waits) for name, needs in waits.items()}
    while any(not needs for needs in left.values()):
        done = {name for name, needs in left.items() if not needs}
        left = {name: needs - done for name, needs in left.items() if name not in done}
    if left:
        report.error("CNT-REF-004", where, "bu paketler birbirini bekliyor: %s" % ", ".join(sorted(left)))
    sizes = collections.defaultdict(collections.Counter)
    for row in rows:
        numbers = [int(n) for n in re.findall(r"(?:^|; )\((\d+)\) ", row["acceptance_criteria"])]
        if row["size"] not in ("S", "M", "L") or numbers != list(range(1, len(numbers) + 1)) or not numbers:
            report.error("CNT-REF-004", where, "%s: boy S, M, L olmalı ve ölçütler 1'den başlayıp atlamadan gitmeli" % row["package_id"])
        sizes[row["milestone"]][row["size"]] += 1
    for row in table_rows(part(production or "", "### 3.2", "### 3.3")):
        if row[0] in sizes and row[1] != ", ".join("%d %s" % (sizes[row[0]][s], s) for s in "SML"):
            report.error("CNT-DUP-001", (DOCUMENTS["production"], ""), "Bölüm 3.2'deki paket sayısı listeyle aynı değil: %s" % row[0])


def check_documents(files, docs, report):
    """What a document repeats from the data must be the same there. A document that is missing is not judged."""
    tech, art, schema = docs.get("tech"), docs.get("art"), docs.get("schema")
    here = {key: (name, "") for key, name in DOCUMENTS.items()}
    if docs.get("packages"):
        check_packages(docs["packages"], docs.get("production"), report)
    if docs.get("ledger") and "ledger_extension" in files.get("economy.json", {}):
        check_postings(files["economy.json"], docs["ledger"], report)
    data = lambda name, pointer="": (BASE + "/" + name, pointer)
    if tech:
        read = {name: list(walk(node)) for name, node in sorted(files.items()) if name.startswith("content/") or name in RULE_FILES}
        used = {handler: data(name, pointer) for name in read for pointer, handler in handler_list(files[name])}
        used.update({name: data("progression.json") for name in rule_names(files)})
        listed = [(row[0], ticked(row[1])) for row in table_rows(part(tech, "| Paket | İşleyiciler |", "\n\n"))[1:]]
        names = [n for _, row in listed for n in row]
        for name in sorted(set(used) - set(names)):
            report.error("CNT-HANDLER-001", used[name], "işleyici TK-07 kayıt listesinde yok: %s" % name)
        for name in sorted({n for n in names if n not in used or names.count(n) > 1}):
            report.error("CNT-HANDLER-002", here["tech"], "kayıt listesindeki işleyici veride yok ya da iki kez yazılmış: %s" % name)
        if docs.get("packages"):
            packages = {row["package_id"] for row in csv.DictReader(docs["packages"].splitlines())} | {"M4", "M5"}
            for package in sorted({p for p, _ in listed} - packages):
                report.error("CNT-REF-001", here["tech"], "kayıt listesinde bilinmeyen paket: %s" % package)
        commands = {n for row in table_rows(part(tech, "### Komutların tam listesi", "**Eski komut adları.**"))[1:] for n in ticked(row[0])}
        events = {n for row in table_rows(part(tech, "### Olayların tam listesi", "### Olay yükleri"))[1:] for n in ticked(row[1])}
        decisions = {n for row in table_rows(part(tech, "**Bekleyen kararlar.**", "- **Liman komutları:**"))[1:] for n in ticked(row[1])}
        outcomes = {o["command_name"] for o in files.get("voyage.json", {}).get("watch_outcomes", [])}
        known = commands | events | decisions | outcomes
        for name in read if commands and events else ():
            for pointer, node in read[name]:
                if isinstance(node, str) and pointer.split("/")[-1] not in ("tr", "en") and not (NOT_IN_THE_PACK.get(name) and pointer.split("/")[1] in NOT_IN_THE_PACK[name]):
                    for word in sorted(set(CAMEL_RE.findall(node)) - known):
                        report.error("CNT-REF-001", data(name, pointer), "07 TK-04'te böyle bir komut ya da olay yok: %s" % word)
        for line in tech.splitlines():
            if line.startswith("- **Liman komutları:**"):
                for word in sorted({"SellCargo", "ChooseDivisionStance"} & set(ticked(line.split(".")[0]))):
                    report.error("CNT-REF-002", here["tech"], "mürettebatın teklifinden sonra hesap yeniden açılmaz: %s liman komutu olamaz" % word)
        if art:
            sounds = part(art, "### 17.4", "## 18.")
            for row in table_rows(sounds):
                for word in sorted({w for w in CAMEL_RE.findall(row[1]) if "`" + w + "`" in row[1]} - known) if len(row) > 3 else ():
                    report.error("CNT-REF-001", here["art"], "sesin beklediği olay 07'de yok: %s" % word)
            shown = {n for row in table_rows(part(art, "| Bekleyen karar | Ekran |", "\n\n"))[1:] for n in ticked(row[0])}
            for word in sorted(decisions - shown) + sorted(shown - decisions - {"EndedPhase"}):
                report.error("CNT-REF-001", here["art"], "bekleyen kararın ekranı 07 ile uyuşmuyor: %s" % word)
        for name, reasons in (("economy.json", files.get("economy.json", {})), ("run.json", files.get("run.json", {}).get("settlement", {})), ("voyage.json", files.get("voyage.json", {}).get("route_generation", {}))):
            for pointer, node in walk(reasons):
                if isinstance(node, dict) and is_text(node.get("reason")) and not all("| %s |" % text in tech for text in node["reason"].values()):
                    report.error("CNT-DUP-001", data(name, {"run.json": "/settlement", "voyage.json": "/route_generation"}.get(name, "") + pointer + "/reason"), "kapalı düğmenin nedeni 07 TK-04 tablosundakiyle aynı değil")
    stage = files.get("voyage.json", {}).get("event_art")
    if stage and art:
        table = layers_of_the_table(part(art, "### 7.3", "## 8."))
        for i, scene in enumerate(stage["scenes"]):
            if scene.get("layers") != table.get(scene["id"]):
                report.error("CNT-DUP-001", data("voyage.json", "/event_art/scenes/%d/layers" % i), "katmanlar 08 Bölüm 7.3 tablosundan farklı: %s" % scene["id"])
    if stage and docs.get("assets"):
        drawn = {row["asset_id"]: [s.split("*")[0] for s in row["states"].split(";")] for row in csv.DictReader(docs["assets"].splitlines())}
        for i, scene in enumerate(stage["scenes"]):
            spare = list(scene.get("back_by_port", {}).values()) + list(scene.get("sea_by_region", {}).values())
            for asset in sorted({layer["asset"] for layer in scene["layers"]} | set(spare)):
                if asset not in drawn:
                    report.error("CNT-REF-001", data("voyage.json", "/event_art/scenes/%d" % i), "varlık listesinde böyle bir çizim yok: %s" % asset)
            for j, layer in enumerate(scene["layers"]):
                if layer["asset"] in drawn and not layer["state"].startswith("by_") and layer["state"] not in drawn[layer["asset"]]:
                    report.error("CNT-REF-001", data("voyage.json", "/event_art/scenes/%d/layers/%d/state" % (i, j)), "çizimin böyle bir durumu yok: %s %s" % (layer["asset"], layer["state"]))
        props = {s for name, states in drawn.items() if name.startswith("evt_prop_") for s in states}
        for word in sorted(props ^ set(stage["props"])):
            report.error("CNT-REF-001", data("voyage.json", "/event_art/props"), "eşya iki listede aynı değil: %s" % word)
        for word in sorted(set(stage["flags"]) - set(drawn.get("ship_flag", []))):
            report.error("CNT-REF-001", data("voyage.json", "/event_art/flags"), "bayrağın çizimi yok: %s" % word)
    if schema:
        fence = re.compile(r"```(?:text|json)\n(.*?)```", re.S)
        words, blocks = {w for tick in ticked(fence.sub("", schema)) for w in re.findall(r"[A-Za-z0-9_]+", tick)}, "\n".join(fence.findall(schema))
        words |= set(re.findall(r'"([A-Za-z0-9_]+)"', blocks))
        for name in sorted(n for n in files if n.startswith("content/")):
            for pointer, node in walk(files[name]):
                holder = pointer.split("/")[-1]
                if not isinstance(node, dict) or is_text(node) or holder == "exit_results":     # its keys are exit IDs of recovery.json
                    continue
                for key in node:
                    if "." not in key and key not in ("tr", "en") and key not in words:
                        report.error("CNT-JSON-003", data(name, pointer + "/" + key), "SCHEMA.md bu alanı anlatmıyor: %s" % key)


# --------------------------------------------------------------------- pacing
class Pcg32:
    """pcg32-v1 with the stream derivation of docs/foundation/07-teknik-temel.md TK-05."""
    M64, MUL = (1 << 64) - 1, 6364136223846793005

    def __init__(self, seed, stream, scope=0):
        digest = hashlib.sha256(("tcs-rng-v1|%016x|%s|%s" % (seed, stream, scope)).encode("ascii")).digest()
        start, seq = int.from_bytes(digest[:8], "big"), int.from_bytes(digest[8:16], "big")
        self.inc = ((seq << 1) | 1) & self.M64
        self.state = 0
        self.next()
        self.state = (self.state + start) & self.M64
        self.next()

    def next(self):
        old = self.state
        self.state = (old * self.MUL + self.inc) & self.M64
        x, rot = (((old >> 18) ^ old) >> 27) & 0xFFFFFFFF, old >> 59
        return ((x >> rot) | (x << (-rot & 31))) & 0xFFFFFFFF

    def below(self, n):
        limit = (1 << 32) % n
        while True:
            value = self.next()
            if value >= limit:
                return value % n


EVENT, CONTACT, QUIET, SEEN, CREW_POLITICS = "authored_event", "naval_contact", "quiet_command", "systemic_observation", "crew_politics"
LIGHT = (QUIET, SEEN)
TOKEN = {EVENT: "event_or_contact", CONTACT: "event_or_contact", QUIET: QUIET, SEEN: SEEN, CREW_POLITICS: CREW_POLITICS}


class WatchScheduler:
    """Reference form of voyage.json watch_scheduler. Production code must give the same choices."""

    def __init__(self, voyage, rng):
        rules = voyage["watch_scheduler"]
        self.bag, self.order, self.limits = rules["bag"], rules["draw_order"], rules["filter_values"]
        self.first = rules["contact_plan"]["contact_percent_when_drawn"]
        self.rng = rng
        self.tokens, self.debt = dict(self.bag), collections.Counter()

    def depart(self, watches, contacts_planned):
        """contacts_planned: 0, 1 or True, and 2 when the blockade adds its patrol to the voyage's own contact."""
        self.left, self.waiting, self.history = watches, min(watches, int(contacts_planned)), []

    def refill(self):
        for name, amount in self.bag.items():
            paid = min(self.debt[name], amount)
            self.debt[name] -= paid
            self.tokens[name] += amount - paid

    def tail(self, test):
        n = 0
        for outcome in reversed(self.history):
            if not test(outcome):
                break
            n += 1
        return n

    def allowed(self, outcome):
        light, h = outcome in LIGHT, self.limits
        majors = sum(o not in LIGHT for o in self.history)
        if self.tail(lambda o: o == outcome) >= h["same_type_in_a_row_max"]:
            return False
        if outcome == CONTACT and self.history[-1:] == [CONTACT]:
            return False
        if light:
            return self.tail(lambda o: o in LIGHT) < h["light_in_a_row_max"] and h["majors_per_voyage_min"] - majors < self.left
        return self.tail(lambda o: o not in LIGHT) < h["major_in_a_row_max"]

    def choose(self, politics_due=False, forced=None):
        """One Watch. politics_due: pending crew politics. forced: an overdue schedule or a recovery scene."""
        if politics_due and self.tail(lambda o: o == CREW_POLITICS) < self.limits["politics_in_a_row_max"]:
            outcome = CREW_POLITICS
        elif forced:
            outcome = forced
        elif self.waiting and self.left <= self.waiting:
            outcome = CONTACT
        else:
            outcome = self.draw()
            return self.record(outcome)
        name = TOKEN[outcome]
        if self.tokens[name] > 0:
            self.tokens[name] -= 1
        else:
            self.debt[name] += 1
        return self.record(outcome)

    def draw(self):
        contact_possible = self.waiting and self.allowed(CONTACT)
        kinds = [k for k in self.order
                 if (contact_possible or self.allowed(EVENT) if k == "event_or_contact" else self.allowed(k))]
        if not sum(self.tokens[k] for k in kinds):
            self.refill()
        pick = self.rng.below(sum(self.tokens[k] for k in kinds))
        for kind in kinds:
            if pick < self.tokens[kind]:
                break
            pick -= self.tokens[kind]
        self.tokens[kind] -= 1
        if kind != "event_or_contact":
            return kind
        if contact_possible and (not self.allowed(EVENT) or self.rng.below(100) < self.first):
            return CONTACT
        return EVENT

    def record(self, outcome):
        if outcome == CONTACT:
            self.waiting = max(0, self.waiting - 1)
        self.history.append(outcome)
        self.left -= 1
        return outcome


def final_slots(voyage, watches, hunters):
    fill = voyage["final_voyage"]["slots"]["fill_order"]
    count = max(0, watches - 2 - hunters)
    return [CONTACT] + [EVENT if fill[i % len(fill)] == "authored_event" else "light" for i in range(count)] + [CONTACT] * hunters + [CREW_POLITICS]


def minute_totals(budget):
    return {name: {level: sum(n * budget["units"][unit][level] for unit, n in counts.items()) for level in ("low", "typical", "high")}
            for name, counts in budget["profiles"].items()}


def simulate_pacing(voyage, run, pressure, runs=2000, voyages=6, politics_percent=8):
    """Plays only the rhythm of a run: which outcome each Watch brings. Players are a fixed mix of voyage choices."""
    objectives = {o["id"]: o.get("contact_percent") for o in voyage["objectives"]["list"]}
    objectives.update({k: x["contact_percent"] for k, x in run["objectives"].items()})
    mix = ["hunt"] * 60 + ["salvage"] * 18 + ["escort"] * 15 + ["travel"] * 7
    lengths = [int(k) for k, n in run["structure"]["watches_per_voyage_weights"].items() for _ in range(n)]
    stats = {"runs": runs, "contacts": [], "politics": [], "minutes": [], "outcomes": collections.Counter(), "ordinary": collections.Counter(),
             "watches": [], "bad_streaks": 0, "thin_voyages": 0, "politics_debt": 0, "major_per_voyage": collections.Counter()}
    for seed in range(runs):
        world, events, player = Pcg32(seed, "world"), Pcg32(seed, "event_selection"), Pcg32(seed, "test_player")
        scheduler, seen, watches = WatchScheduler(voyage, events), collections.Counter(), 0
        for number in range(1, voyages):
            length = 4 if number == 1 else lengths[player.below(len(lengths))]
            percent = objectives[mix[player.below(100)]]
            scheduler.depart(length, world.below(100) < percent)
            due = False
            for _ in range(length):
                due = due or player.below(100) < politics_percent
                before = scheduler.tail(lambda o: o == CREW_POLITICS)
                outcome = scheduler.choose(politics_due=due)
                if outcome == CREW_POLITICS and due and before < 2:
                    due = False
            h = scheduler.history
            seen.update(h)
            stats["ordinary"].update(h)
            watches += length
            majors = sum(o not in LIGHT for o in h)
            stats["major_per_voyage"][majors] += 1
            stats["thin_voyages"] += majors < 2
            stats["bad_streaks"] += any(all(o in LIGHT for o in h[i:i + 3]) for i in range(len(h) - 2))
        hunters = [1, 1, 1, 1, 2][player.below(5)]      # run.json final_voyage.hunters_minimum; two in the blockade
        for slot in final_slots(voyage, 4, hunters):
            seen[slot if slot != "light" else LIGHT[events.below(2)]] += 1
            watches += 1
        stats["outcomes"].update(seen)
        stats["contacts"].append(seen[CONTACT] - 1)       # the final temptation may be declined and is counted apart
        stats["politics"].append(seen[CREW_POLITICS] + voyages)
        stats["watches"].append(watches)
        stats["politics_debt"] = max(stats["politics_debt"], scheduler.debt[CREW_POLITICS])
    return stats


def share(counter):
    total = float(sum(counter.values()) or 1)
    return {"event_or_contact": 100 * (counter[EVENT] + counter[CONTACT]) / total, QUIET: 100 * counter[QUIET] / total,
            SEEN: 100 * counter[SEEN] / total, CREW_POLITICS: 100 * counter[CREW_POLITICS] / total}


def pacing_problems(stats, voyage):
    out, runs = [], stats["runs"]
    target = {k: 100.0 * n / sum(voyage["watch_scheduler"]["bag"].values()) for k, n in voyage["watch_scheduler"]["bag"].items()}
    for name, value in share(stats["ordinary"]).items():
        if abs(value - target[name]) > 3.5:
            out.append(("CNT-PACE-002", "olağan seferlerde %s payı %.1f, hedef %.0f" % (name, value, target[name])))
    band = voyage["run_shape"]["contacts_per_run"]
    if sorted(stats["contacts"])[runs // 2] not in range(band["min"], band["max"] + 1):
        out.append(("CNT-PACE-003", "ortanca temas sayısı bandın dışında"))
    if stats["bad_streaks"] or stats["thin_voyages"]:
        out.append(("CNT-PACE-004", "üç hafif vardiya üst üste geldi veya bir seferde iki büyük karar yok"))
    return out


# ------------------------------------------------------------------------ main
def verify_files(files, report=None, pacing=True):
    report = report or Report()
    step = "Validator"
    try:
        validator = Validator(files, report, pacing)
        for step in ("collect", "root_lists", "content", "story_files", "systems", "count"):
            getattr(validator, step)()
    except BROKEN as exc:                                   # a system file so badly shaped that the rest cannot be judged
        report.error("CNT-JSON-004", (BASE, ""), "denetim yarıda kaldı, bir sistem dosyasının yapısı bozuk (%s): %s %s" % (step, type(exc).__name__, exc))
    return report


def verify(root):
    report = Report()
    files = load_all(Path(root), report)
    verify_files(files, report)
    try:
        check_documents(files, load_documents(root), report)
    except BROKEN as exc:
        report.error("CNT-JSON-004", (BASE, ""), "belgelerle karşılaştırma yarıda kaldı: %s %s" % (type(exc).__name__, exc))
    return report


def render(report, strict=False):
    lines = []
    for level, code, file, pointer, message in report.sorted():
        lines.append("%-7s [%s] %s%s  %s" % (level, code, file, "#" + pointer if pointer else "", message))
    lines.append("İçerik sayımı (var / taban / hedef)")
    for name, c in report.counts.items():
        lines.append("  %-16s %4d / %3d / %3d%s" % (name, c["have"], c["floor"], c["target"], "" if c["have"] >= c["floor"] else "  tabanın altında"))
    n = collections.Counter(i[0] for i in report.items)
    lines.append("Sonuç: %d hata, %d uyarı, %d eksik" % (n[ERROR], n[WARNING], n[MISSING]))
    return "\n".join(lines)


def failed(report, strict=False):
    if any(i[0] == ERROR for i in report.items):
        return True
    return strict and (any(i[0] == MISSING or i[1] == "CNT-REF-003" for i in report.items)
                       or any(c["have"] < c["floor"] for c in report.counts.values()))


def print_pacing(root):
    files = load_all(Path(root), Report())
    voyage = files["voyage.json"]
    stats = simulate_pacing(voyage, files["run.json"], files.get("pressure.json", {}), runs=5000)
    print("Vardiya düzenleyicinin 5000 turluk denemesi (oyuncu değil, sabit karışımlı seçim)")
    print("  Olağan seferlerde pay :", {k: round(x, 1) for k, x in share(stats["ordinary"]).items()})
    print("  Son sefer dahil pay   :", {k: round(x, 1) for k, x in share(stats["outcomes"]).items()})
    for key, label in (("contacts", "Tur başına temas (son av teklifi hariç)"), ("politics", "Tur başına siyasi sahne (liman dahil)"), ("watches", "Tur başına vardiya")):
        values = sorted(stats[key])
        counts = collections.Counter(values)
        print("  %-38s: ortanca %d, yüzde 5-95: %d-%d, dağılım %s" % (
            label, values[len(values) // 2], values[len(values) // 20], values[len(values) * 19 // 20],
            {k: "%.0f%%" % (100.0 * counts[k] / len(values)) for k in sorted(counts)}))
    print("  Sefer başına büyük karar              :", {k: "%.0f%%" % (100.0 * n / sum(stats["major_per_voyage"].values())) for k, n in sorted(stats["major_per_voyage"].items())})
    print("  Üç hafif vardiya üst üste: %d, iki karardan az sefer: %d" % (stats["bad_streaks"], stats["thin_voyages"]))
    print("Süre bütçesi (dakika)")
    for name, m in minute_totals(voyage["text_time_budget"]).items():
        print("  %-14s düşük %.1f, olağan %.1f, yüksek %.1f" % (name, m["low"], m["typical"], m["high"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--pacing", action="store_true")
    args = parser.parse_args(argv)
    if args.pacing:
        print_pacing(args.root)
        return 0
    report = verify(args.root)
    if args.json:
        print(json.dumps({"diagnostics": [dict(zip(("level", "code", "file", "pointer", "message"), i)) for i in report.sorted()],
                          "counts": report.counts, "failed": failed(report, args.strict)}, ensure_ascii=False, indent=1))
    else:
        print(render(report))
    return 1 if failed(report, args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
