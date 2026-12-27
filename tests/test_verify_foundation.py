"""Tests for tools/verify_foundation.py: the worked examples of SCHEMA.md pass, broken copies of them do not."""
import copy
import json
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

sys.path.insert(0, str(ROOT / "tools" / "foundation"))
from tools import verify_foundation as V  # noqa: E402
import run_sim  # noqa: E402

SCHEMA = ROOT / V.BASE / "content" / "SCHEMA.md"


def example_blocks():
    return [V.parse_text(b) for b in re.findall(r"```json\n(.*?)```", SCHEMA.read_text(encoding="utf-8"), re.S)]


class ContentCase(unittest.TestCase):
    """The repository's system files plus the examples; authored content files are left out on purpose."""

    @classmethod
    def setUpClass(cls):
        loaded = V.load_all(ROOT, V.Report())
        cls.system = {k: v for k, v in loaded.items() if not V.authored(k, v)}
        V.read_only(cls.system)                                         # every test below edits copies
        cls.blocks = example_blocks()

    def setUp(self):
        self.files = dict(self.system)
        self.example = copy.deepcopy(self.blocks)
        for i, block in enumerate(self.example):
            self.files["content/example_%d.json" % i] = block
        self.by_list = {name: block[name] for block in self.example for name in V.LISTS if name in block}
        self.opener, self.answer = self.by_list["events"]
        self.scene = self.by_list["crew_scenes"][0]
        self.contact = self.by_list["contacts"][0]
        self.chain = self.by_list["chains"][0]

    def found(self, level=None):
        report = V.verify_files(self.files, pacing=False)
        return sorted(i[1] for i in report.items if "example" in i[2] and level in (None, i[0]))

    def assertCode(self, code, level="error"):
        self.assertIn(code, self.found(level))


class ExampleTests(ContentCase):
    def test_every_kind_has_an_example(self):
        self.assertEqual(set(self.by_list), set(V.LISTS))

    def test_examples_have_no_finding(self):
        self.assertEqual(self.found(), [])

    def test_examples_do_not_reuse_ids_of_real_content(self):
        real = set()
        for name, data in V.load_all(ROOT, V.Report()).items():
            if name.startswith("content/") and isinstance(data, dict):
                real |= {x.get("id") for key in V.LISTS for x in data.get(key, []) if isinstance(x, dict)}
        mine = {x["id"] for key in self.by_list for x in self.by_list[key]}
        self.assertEqual(real & mine, set())


class ArtTests(ContentCase):
    def test_a_missing_picture_is_an_error(self):
        del self.opener["art"]
        self.assertCode("CNT-JSON-004")

    def test_unknown_scene_and_prop_are_errors(self):
        self.opener["art"]["scene"] = "tropical_postcard"
        self.assertCode("CNT-TYPE-005")
        self.opener["art"]["scene"] = "shoal_water"
        self.scene["art"]["props"] = ["parrot"]
        self.assertCode("CNT-TYPE-005")

    def test_at_most_three_different_props(self):
        self.opener["art"]["props"] = ["cask", "boat", "net", "bell"]
        self.assertCode("CNT-RANGE-001")
        self.opener["art"]["props"] = ["cask", "cask"]
        self.assertCode("CNT-RANGE-001")


    def test_a_contact_names_the_flags_that_are_drawn(self):
        self.contact["flag_art"] = ["red_ensign_1707", "navy_pennant"]
        self.assertEqual(self.found(), [])
        self.contact["flag_art"] = ["jolly_roger"]
        self.assertCode("CNT-TYPE-005")
        self.contact["flag_art"] = ["black", "black"]
        self.assertCode("CNT-RANGE-001")
        del self.contact["flag_art"]
        self.assertCode("CNT-JSON-004")

    def test_only_harrow_has_a_face_in_an_event(self):
        self.answer["bust"] = {"who": "harrow", "expression": "ashore"}
        self.assertEqual(self.found(), [])
        self.answer["bust"]["expression"] = "smiling"
        self.assertCode("CNT-TYPE-005")
        self.answer["bust"] = {"who": "crew.shaw", "expression": "grin"}
        self.assertCode("CNT-TYPE-005")

    def test_a_line_may_name_a_face_of_its_speaker(self):
        faces = {c["id"]: [e["id"] for e in c["visual"]["expressions"]] for c in self.system["content/characters.json"]["core_crew"]}
        self.scene["lines"][0]["expression"] = faces["crew.mercer"][1]
        self.assertEqual(self.found(), [])
        self.scene["lines"][0]["expression"] = next(e for e in faces["crew.rooke"] if e not in faces["crew.mercer"])
        self.assertCode("CNT-TYPE-005")
        self.scene["lines"][0].pop("expression")
        self.scene["lines"][1]["expression"] = faces["crew.mercer"][0]              # the captain has one face
        self.assertCode("CNT-TYPE-005")


class VisibilityTests(ContentCase):
    def test_trust_words_cover_every_value_once(self):
        row = next(r for r in self.system["difficulty.json"]["visibility"]["rows"] if r["value"] == "trust")
        covered = [n for w in row["words"] for n in range(w["min"], w["max"] + 1)]
        self.assertEqual(covered, list(range(-5, 6)))


class OptionTests(ContentCase):
    def test_one_option_is_too_few(self):
        self.opener["options"] = self.opener["options"][2:]
        self.assertCode("CNT-OPT-001")

    def test_six_options_are_too_many(self):
        self.opener["options"] += [dict(copy.deepcopy(self.opener["options"][2]), id="copy_%d" % i) for i in range(3)]
        self.assertCode("CNT-OPT-001")

    def test_an_always_legal_option_is_needed(self):
        for option in self.answer["options"]:
            option["requires"] = [{"state": "company.cash", "operator": "greater_than_or_equal", "value": 10}]
        self.assertCode("CNT-OPT-002")

    def test_an_option_tied_to_a_role_is_not_always_legal(self):
        for option in self.opener["options"]:
            option["needs_role"] = "speaker"
        self.assertCode("CNT-OPT-002")

    def test_payment_needs_a_condition(self):
        self.answer["options"][0]["requires"] = []
        self.assertCode("CNT-OPT-003")

    def test_payment_condition_must_cover_the_price(self):
        self.answer["options"][0]["requires"][0]["value"] = 9
        self.assertCode("CNT-OPT-003")

    def test_option_without_effect(self):
        self.answer["options"][2]["effects"] = []
        self.assertCode("CNT-OPT-004")

    def test_deaths_are_one_to_four_and_the_crew_falls_with_them(self):
        option = self.opener["options"][1]
        option["effects"].append({"op": "resource", "target": "ship.crew", "delta": -2})
        option["deaths"] = 2
        self.assertEqual(self.found(), [])
        option["deaths"] = 3
        self.assertCode("CNT-OPT-008")
        option["deaths"] = 5
        self.assertCode("CNT-RANGE-001")

    def test_deaths_of_a_risk_count_the_effects_of_both(self):
        option = self.opener["options"][0]
        option["risk"]["deaths"] = 1
        self.assertCode("CNT-OPT-008")
        option["risk"]["effects"].append({"op": "resource", "target": "ship.crew", "delta": -1})
        self.assertEqual(self.found(), [])

    def test_article_action_marks_a_punishment_in_events_and_scenes(self):
        for item in (self.opener, self.scene):
            item["options"][0]["article_action"] = V.ARTICLE_ACTIONS[0]
        self.assertEqual(self.found(), [])
        self.scene["options"][0]["article_action"] = "bribe_from_chest"
        self.assertCode("CNT-TYPE-005")

    def test_article_action_is_closed_to_every_other_file(self):
        self.files["content/origin_example.json"] = {"choices": {"options": [
            {"id": "a", "requires": [], "effects": [], "article_action": V.ARTICLE_ACTIONS[0]}, {"id": "b", "requires": [], "effects": []}]}}
        self.assertCode("CNT-JSON-003")

    def test_a_punishment_needs_an_untagged_free_way_out(self):
        for option in self.opener["options"][:2]:
            option["article_action"] = V.ARTICLE_ACTIONS[0]
        self.opener["options"][2]["requires"] = [{"state": "ship.crew", "operator": "greater_than", "value": 9}]
        self.assertCode("CNT-OPT-002")
        self.opener["options"][2]["requires"] = []
        self.assertEqual(self.found(), [])
        self.opener["options"][2]["needs_role"] = "speaker"
        self.assertCode("CNT-OPT-002")

    def test_a_punishment_without_its_tag_is_a_warning(self):
        self.opener["options"][0]["label"] = {"tr": "Onu ıssız adaya bırak.", "en": "Maroon him on the cay."}
        self.assertCode("CNT-OPT-006", "warning")
        self.opener["options"][0]["article_action"] = V.ARTICLE_ACTIONS[0]
        self.assertEqual(self.found(), [])

    def test_dominated_option_is_a_warning(self):
        self.scene["options"][1]["effects"] = [{"op": "trust", "who": "crew.mercer", "delta": 1}]
        self.assertCode("CNT-OPT-005", "warning")


class HiddenOptionTests(ContentCase):
    """SCHEMA.md 3.7: options closed by a flag or by an absent person are hidden. Two must stay whatever the state is."""

    def tie(self, option, state, value):
        option["requires"] = option["requires"] + [{"state": state, "operator": "equals", "value": value}]

    def test_two_options_must_stay_when_flags_hide_the_rest(self):
        for option in self.answer["options"][:2]:
            self.tie(option, "flag.buoy_robbed", True)
        self.assertCode("CNT-OPT-007")

    def test_two_versions_of_one_option_are_fine(self):
        self.tie(self.answer["options"][0], "flag.buoy_robbed", True)
        self.tie(self.answer["options"][1], "flag.buoy_robbed", False)
        self.assertEqual(self.found(), [])

    def test_the_item_may_already_guarantee_the_flag(self):
        for option in self.answer["options"][:2]:
            self.tie(option, "flag.buoy_robbed", True)
        self.answer["eligible"] = [{"state": "flag.buoy_robbed", "operator": "equals", "value": True}]
        self.assertEqual(self.found(), [])

    def test_a_person_who_may_be_absent_hides_options_too(self):
        for option in self.scene["options"][:2]:
            self.tie(option, "alive.crew.shaw", True)
        self.assertCode("CNT-OPT-007")
        self.scene["others"] = ["crew.shaw"]                            # without him the scene does not play
        self.assertEqual(self.found(), [])

    def test_an_optional_role_hides_its_options(self):
        self.opener["participants"][0] = {"role": "speaker", "who": "crew.cole", "if_absent": "drop"}
        for option in self.opener["options"][:2]:
            option["needs_role"] = "speaker"
        self.assertCode("CNT-OPT-007")
        self.opener["participants"][0]["if_absent"] = "block"
        self.assertEqual(self.found(), [])

    def test_a_money_condition_only_closes(self):
        self.answer["options"][1]["requires"][0]["value"] = 30
        self.assertEqual(self.found(), [])


class VocabularyTests(ContentCase):
    def effect(self, **node):
        self.opener["options"][2]["effects"].append(node)

    def test_unknown_op(self):
        self.effect(op="teleport")
        self.assertCode("CNT-TYPE-002")

    def test_unknown_state_and_operator(self):
        self.opener["eligible"] = [{"state": "ship.speed", "operator": "equals", "value": 1}]
        self.assertCode("CNT-TYPE-003")
        self.opener["eligible"] = [{"state": "ship.hull", "operator": "about", "value": 1}]
        self.assertCode("CNT-TYPE-004")

    def test_boolean_is_not_a_number(self):
        self.effect(op="pressure", delta=True)
        self.assertCode("CNT-TYPE-001")

    def test_fraction_is_rejected(self):
        self.effect(op="pressure", delta=0.5)
        self.assertCode("CNT-TYPE-006")

    def test_effect_bounds(self):
        for node in (dict(op="pillar", pillar="courage", delta=3), dict(op="trust", who="crew.shaw", delta=0),
                     dict(op="resource", target="captain.share", delta=30), dict(op="injury", count=9, grade="treatment")):
            self.setUp()
            self.effect(**node)
            self.assertCode("CNT-RANGE-001")

    def test_cargo_may_name_its_class(self):
        self.effect(op="cargo", units=1, value=20, cargo_class="cloth")
        self.assertEqual(self.found("error"), [])
        self.effect(op="cargo", units=1, value=20, cargo_class="gold")
        self.assertCode("CNT-TYPE-005")

    def test_first_run_words_stand_only_in_the_origin(self):
        self.scene["options"][0]["effects"][0]["text_first_run"] = {"tr": "Bir gemi al.", "en": "Take a ship."}
        self.assertCode("CNT-JSON-003")

    def test_route_tag_comes_from_the_closed_list(self):
        self.opener["tags_any"] = ["moonlight"]
        self.assertCode("CNT-TYPE-005")

    def test_unknown_and_missing_fields(self):
        self.opener["mood"] = "grim"
        self.assertCode("CNT-JSON-003")
        self.setUp()
        del self.opener["family"]
        self.assertCode("CNT-JSON-004")


class ReferenceTests(ContentCase):
    def test_unknown_references(self):
        self.contact["enemy"] = "enemy.ghost_ship"
        self.assertCode("CNT-REF-001")
        self.setUp()
        self.opener["options"][2]["effects"].append({"op": "card", "action": "add", "id": "card.kraken"})
        self.assertCode("CNT-REF-001")

    def test_unknown_grievance_and_wrong_owner(self):
        effects = self.opener["options"][2]["effects"]
        effects.append({"op": "grievance", "definition": "grievance.bad_soup", "owner": "crew.shaw", "severity": 1})
        self.assertCode("CNT-REF-001")
        effects[-1] = {"op": "grievance", "definition": "grievance.coward_command", "owner": "crew.cole", "severity": 1}
        self.assertCode("CNT-REF-002")

    def test_misspelt_fact_is_caught(self):
        self.opener["options"][2]["effects"].append({"op": "fact", "id": "fact.storm_masterd", "visibility": "public"})
        self.assertCode("CNT-REF-001")

    def test_memory_fact_needs_a_name(self):
        self.opener["options"][2]["effects"].append({"op": "fact", "id": "fact.fourth_notch_cut", "visibility": "public"})
        self.assertCode("CNT-REF-001")
        self.example[0]["memory_facts"] = [{"id": "fact.fourth_notch_cut", "name": {"tr": "Dördüncü çentik", "en": "The fourth notch"}}]
        self.assertEqual(self.found("error"), [])

    def test_schedule_kind_must_match(self):
        self.opener["options"][1]["effects"][1]["kind"] = "event"
        self.assertCode("CNT-REF-002")

    def test_duplicate_id(self):
        self.answer["id"] = self.opener["id"]
        self.assertCode("CNT-ID-002")

    def test_stance_must_match_the_chase_role(self):
        self.contact["stance"] = "hunter"
        del self.contact["parley"], self.contact["outcomes"]["declined"]
        self.assertCode("CNT-REF-002")

    def test_a_soft_hunter_is_a_normal_ship(self):
        self.contact.update(tier="soft", stance="hunter", enemy="enemy.privateer_sloop")
        del self.contact["parley"], self.contact["outcomes"]["declined"]
        self.assertEqual(self.found(), [])
        self.contact["enemy"] = "enemy.hired_sloop"
        self.assertCode("CNT-REF-002", "warning")

    def test_fact_and_pillar_together_count_twice(self):
        self.opener["options"][2]["effects"].append({"op": "fact", "id": "fact.enemy_escaped", "visibility": "public"})
        self.assertCode("CNT-POL-001", "warning")


class PlaceTests(ContentCase):
    def test_a_port_scene_may_name_its_ports(self):
        self.scene.update(place="port", ports_any=["port.charles_town", "port.nassau"])
        self.assertEqual(self.found(), [])
        self.opener["ports_any"] = ["port.charles_town"]
        self.assertEqual(self.found(), [])
        self.scene["ports_any"] = ["port.lisbon"]
        self.assertCode("CNT-REF-001")

    def test_only_a_port_scene_may_name_ports(self):
        self.scene["ports_any"] = ["port.nassau"]
        self.assertCode("CNT-TYPE-005")

    def test_a_port_list_is_not_empty_and_has_no_repeat(self):
        self.scene["place"] = "port"
        for ports in ([], ["port.nassau", "port.nassau"]):
            self.scene["ports_any"] = ports
            self.assertCode("CNT-RANGE-001")

    def test_recovery_scenes_carry_content_tags(self):
        self.by_list["recovery_scenes"][0]["content_tags"] = ["coercion"]
        self.assertEqual(self.found(), [])
        self.by_list["recovery_scenes"][0]["content_tags"] = ["grim"]
        self.assertCode("CNT-TYPE-005")


class LooseEndTests(ContentCase):
    def test_promise_without_answer(self):
        self.scene["options"][0]["effects"].pop()
        self.assertCode("CNT-PROM-001")

    def test_promise_answered_too_late(self):
        self.scene["options"][0]["effects"][0]["due_watches"] = 6       # 3 + 3: the promise breaks at the start of that Watch
        self.assertCode("CNT-PROM-001")

    def test_promise_that_can_only_be_broken(self):
        self.answer["options"] = [o for o in self.answer["options"] if o["id"] == "sail_by"] * 2
        self.assertCode("CNT-PROM-001")

    def test_promise_rule_is_an_answer_too(self):
        effects = self.opener["options"][2]["effects"]
        effects.append({"op": "promise", "id": "promise.no_more_wrecks", "to": "crew.cole", "due_watches": 6,
                        "text": {"tr": "Bir av yakala.", "en": "Take a prize."}})
        self.assertCode("CNT-PROM-001")
        self.example[0]["promise_rules"] = [{"id": "promise.no_more_wrecks", "kept_by_facts": ["fact.prize_taken"]}]
        self.assertEqual(self.found("error"), [])

    def test_answer_to_a_promise_nobody_made(self):
        self.answer["options"][2]["effects"][0]["id"] = "promise.other"
        self.assertCode("CNT-PROM-002")

    def test_promise_rule_for_a_promise_nobody_gives(self):
        self.files["content/example_1.json"]["promise_rules"] = [{"id": "promise.never_given", "kept_by_facts": ["fact.wounded_paid"]}]
        self.assertCode("CNT-PROM-002")

    def test_flag_that_is_never_set(self):
        self.opener["options"][0]["effects"].pop(1)
        self.assertCode("CNT-FLAG-001")

    def test_flag_that_is_never_read_is_a_warning(self):
        self.opener["options"][2]["effects"].append({"op": "flag", "id": "flag.nobody_cares", "value": True})
        self.assertCode("CNT-FLAG-002", "warning")

    def test_a_flag_of_the_game_is_read_and_never_written(self):
        purse = {"state": "flag.purse_hidden", "operator": "equals", "value": True}
        self.answer["options"][1]["requires"].append(purse)
        self.assertEqual(self.found("error"), [])
        for flag in ("flag.purse_hidden", "flag.arrested", "flag.arc_cole_2"):
            self.setUp()
            self.opener["options"][2]["effects"].append({"op": "flag", "id": flag, "value": True})
            self.assertCode("CNT-FLAG-003")

    def test_follow_up_nobody_calls(self):
        self.opener["options"][1]["effects"].pop()
        self.assertCode("CNT-CHAIN-004")
        self.assertCode("CNT-CHAIN-003")

    def test_chain_dead_end(self):
        del self.opener["options"][2]["ends_chain"]
        self.assertCode("CNT-CHAIN-001")

    def test_chain_that_turns_back(self):
        self.scene["options"][2]["effects"].append({"op": "schedule", "kind": "event", "id": "event.marked_buoy", "after_watches": 1})
        self.assertCode("CNT-CHAIN-002")


class TextTests(ContentCase):
    def test_missing_and_empty_language(self):
        del self.opener["title"]["en"]
        self.assertCode("CNT-LOC-001")
        self.setUp()
        self.opener["title"]["tr"] = "  "
        self.assertCode("CNT-LOC-001")

    def test_placeholders(self):
        self.opener["title"] = {"tr": "{port} açıkları", "en": "Off the coast"}
        self.assertCode("CNT-LOC-002")
        self.setUp()
        self.opener["title"] = {"tr": "{kraken}", "en": "{kraken}"}
        self.assertCode("CNT-LOC-003")
        self.setUp()
        self.opener["title"] = {"tr": "{port}'a doğru", "en": "Toward {port}"}
        self.assertCode("CNT-LOC-004")

    def test_case_form_inside_the_placeholder_is_fine(self):
        self.opener["title"] = {"tr": "{port:dat} doğru", "en": "Toward {port}"}
        self.assertEqual(self.found(), [])

    def test_long_text_is_a_warning(self):
        self.opener["title"]["en"] = "a " * 9
        self.assertCode("CNT-LOC-005", "warning")

    def test_a_watched_port_names_its_closed_services(self):
        seen = self.by_list["observations"][0]
        seen.update(reveals="port_watch", text={"tr": "{port}: yüzde {percent}. Kapalı: {services}.", "en": "{port}: {percent} in a hundred. Closed: {services}."})
        self.assertEqual(self.found(), [])
        seen["text"] = {"tr": "{port}: yüzde {percent}.", "en": "{port}: {percent} in a hundred."}
        self.assertCode("CNT-LOC-003")

    def test_an_echo_remark_answers_one_echo_flag(self):
        seen = self.by_list["observations"][0]
        seen.update(reveals="echo_remark", text={"tr": "“Harrow da böyle yapardı” dedi biri.", "en": "“Harrow did it this way too,” somebody said."})
        self.assertCode("CNT-JSON-004")
        seen["eligible"] = [{"state": "flag.echo_silence", "operator": "equals", "value": True}]
        self.assertNotIn("CNT-JSON-004", self.found())
        seen["speaker"] = "crew.cole"
        self.assertCode("CNT-TYPE-005")
        seen.update(speaker=None, reveals="next_watch_sign")
        self.assertCode("CNT-REF-002")

    def test_observation_must_carry_its_information(self):
        self.by_list["observations"][0]["text"] = {"tr": "Bir şey var.", "en": "Something is up."}
        self.assertCode("CNT-LOC-003")


class OtherKindTests(ContentCase):
    def test_recovery_scene_answers_every_exit(self):
        del self.by_list["recovery_scenes"][0]["exit_results"]["run_for_shore"]
        self.assertCode("CNT-RECOV-001")

    def test_fallback_epilogue_has_no_condition(self):
        self.by_list["epilogues"][0]["fallback"] = True
        self.assertCode("CNT-OPT-002")

    def test_wrong_types_do_not_crash(self):
        for key, value in (("options", None), ("participants", {}), ("eligible", 3), ("title", []), ("id", 7), ("options", [None, 3]),
                           ("participants", ["x"]), ("voyages", 4), ("chain", 5), ("tags_any", [[]])):
            self.setUp()
            self.opener[key] = value
            self.assertTrue(self.found("error"), key)

    def test_wrong_types_in_any_field_do_not_crash(self):
        needed = ("voyage.json", "economy.json", "politics.json", "recovery.json", "combat/enemies.json")
        for name in V.LISTS:
            for key in list(self.by_list[name][0]):
                for value in (None, 7, [None], {"a": None}):
                    self.setUp()
                    self.by_list[name][0][key] = value
                    self.files = {k: v for k, v in self.files.items() if k in needed or "example" in k}
                    self.found()


class SystemFileTests(ContentCase):
    def codes(self):
        return V.verify_files(self.files, pacing=False).codes("error")

    def change(self, name):
        self.files[name] = copy.deepcopy(self.files[name])
        return self.files[name]

    def test_bag_must_keep_the_mix(self):
        self.change("voyage.json")["watch_scheduler"]["bag"]["crew_politics"] = 2
        self.assertIn("CNT-DUP-001", self.codes())

    def test_time_budget_must_stay_in_the_band(self):
        self.change("voyage.json")["text_time_budget"]["units"]["full_combat"]["typical"] = 15.0
        self.assertIn("CNT-PACE-001", self.codes())

    def test_unlock_order_must_open_everything(self):
        self.change("progression.json")["between_runs"]["order"].pop()
        self.assertIn("CNT-DUP-001", self.codes())

    def test_visibility_level_is_closed(self):
        self.change("difficulty.json")["visibility"]["rows"][0]["level"] = "maybe"
        self.assertIn("CNT-TYPE-005", self.codes())

    def test_setting_default_must_be_a_value(self):
        self.change("accessibility.json")["settings"][0]["default"] = 90
        self.assertIn("CNT-TYPE-005", self.codes())

    def test_system_files_are_read_although_they_share_words_with_content(self):
        self.change("politics.json")["facts"][0]["grievance"] = "grievance.not_there"
        self.assertIn("CNT-REF-001", self.codes())

    def test_the_battle_table_is_skipped_only_while_it_holds_numbers(self):
        self.assertNotIn("CNT-ID-002", self.codes())
        self.change("combat/outcomes.json")["extra"] = {"id": "port.nassau"}
        self.assertIn("CNT-ID-002", self.codes())
        self.files["combat/outcomes.json"] = {"extra": {"tr": "", "en": "Text"}}
        self.assertIn("CNT-LOC-001", self.codes())

    def test_every_placeholder_of_an_observation_has_a_format(self):
        kinds = self.change("voyage.json")["observations"]["kinds"]
        del next(k for k in kinds if k["id"] == "port_watch")["formats"]["services"]
        self.assertIn("CNT-JSON-004", self.codes())

    def test_every_stance_has_an_open_order(self):
        flow = self.change("voyage.json")["contact_flow"]
        flow["always_legal_order"] = {"quarry": "avoid", "wary": "avoid"}
        self.assertIn("CNT-JSON-004", self.codes())
        flow["always_legal_order"] = {"quarry": "avoid", "wary": "avoid", "hunter": "shadow"}
        self.assertIn("CNT-REF-002", self.codes())

    def test_every_tier_and_stance_the_rules_ask_for_has_a_ship(self):
        def ships():
            self.setUp()
            return {e["id"]: e for e in self.change("combat/enemies.json")["enemies"]}
        self.assertNotIn("CNT-REF-002", self.codes())
        del self.change("voyage.json")["contact_tiers"]["hunter_combat_tier"]           # an escort asks for a soft hunter, and both easy ships run
        self.assertIn("CNT-REF-002", self.codes())
        self.setUp()
        self.change("voyage.json")["contact_tiers"]["combat_tier"]["patrol"] = ["easy"]
        self.assertIn("CNT-REF-002", self.codes())
        found = ships()
        for name in ("enemy.merchant_snow", "enemy.armed_coaster"):                     # now nothing soft runs from the player
            found[name]["chase_plan"]["player_role"] = "evade"
        self.assertIn("CNT-REF-002", self.codes())

    def test_only_a_sloop_can_become_the_flagship(self):
        ships = self.change("voyage.json")["flagship_change"]["eligible_enemies"]
        ships[0]["enemy"] = "enemy.register_ship"
        self.assertIn("CNT-REF-002", self.codes())

    def test_a_new_flagship_is_never_better_in_everything(self):
        ships = self.change("voyage.json")["flagship_change"]["eligible_enemies"]
        ships[0]["maximum_change"] = {"ship.rigging": 3}
        self.assertIn("CNT-RANGE-001", self.codes())
        ships[0]["maximum_change"] = {"ship.rigging": 3, "ship.speed": -2}
        self.assertIn("CNT-TYPE-005", self.codes())

    def test_a_line_that_names_a_person_has_a_second_line(self):
        exits = self.change("recovery.json")["states"][2]["exits"]
        pawn = next(e for e in exits if e["id"] == "pawn_powder")
        del pawn["line_without"]
        self.assertIn("CNT-JSON-004", self.codes())
        pawn["line_without"] = {"tr": "Mercer bakıyor.", "en": "Mercer looks on."}
        self.assertIn("CNT-REF-002", self.codes())
        pawn["line_without"] = {"tr": "Kimse bakmıyor.", "en": "Nobody looks."}
        pawn["line_person"] = "crew.cole"
        self.assertIn("CNT-REF-002", self.codes())

    def test_a_command_line_follows_the_same_rule(self):
        commands = self.change("voyage.json")["captain_commands"]["commands"]
        del next(c for c in commands if c["id"] == "command.drill_guns")["line_person"]
        self.assertIn("CNT-JSON-004", self.codes())

    def test_harrow_comes_back_with_the_event_of_his_flag(self):
        flag = "flag.harrow_lost"
        self.opener["eligible"] = [{"state": flag, "operator": "equals", "value": True}]
        owed = self.change("voyage.json")["event_selector"]["harrow_return"]
        owed["by_flag"] = [{"flag": flag, "event": self.opener["id"], "due_voyage": 2}]
        self.assertNotIn("CNT-REF-002", self.codes())
        owed["by_flag"][0]["event"] = self.answer["id"]
        self.assertIn("CNT-REF-002", self.codes())

    def test_the_four_prize_choices_are_whole(self):
        def prize():
            self.files = dict(self.system)
            return self.change("economy.json")["prize_disposition"]
        node = prize()
        node["options"].pop()
        self.assertIn("CNT-SYS-001", self.codes())
        node = prize()
        node["options"][1]["pressure"]["source"] = "gossip"
        self.assertIn("CNT-REF-001", self.codes())
        node = prize()
        node["prize_crew_hands"].pop("hard")
        self.assertIn("CNT-SYS-001", self.codes())
        node = prize()
        next(o for o in node["options"] if o["id"] == "release")["closed_when"] = node["options"][0]["closed_when"]
        self.assertIn("CNT-OPT-002", self.codes())
        node = prize()
        node["options"][2]["effects"][0]["id"] = "fact.ship_sunk_for_fun"
        self.assertIn("CNT-REF-001", self.codes())
        node = prize()
        node["options"][0]["good_when"] = ""
        self.assertIn("CNT-JSON-004", self.codes())

    def test_the_aftermath_orders_change_something_and_name_themselves(self):
        orders = self.change("voyage.json")["aftermath_orders"]["orders"]
        orders[2]["effects"] = []
        self.assertIn("CNT-OPT-004", self.codes())
        orders[2]["effects"] = [{"op": "resource", "target": "ship.speed", "delta": 3}]
        self.assertIn("CNT-TYPE-005", self.codes())
        orders[2]["effects"] = [{"op": "resource", "target": "ship.readiness", "delta": 3}]
        orders[2]["id"] = "aftermath.prize_taken"                       # conditions.json already uses this ID for a rule
        self.assertIn("CNT-ID-002", self.codes())

    def test_a_named_person_has_only_states_a_rule_can_set(self):
        self.change("voyage.json")["event_selector"]["participant_states"]["unavailable"].append("missing")
        self.assertIn("CNT-DUP-001", self.codes())
        self.files = dict(self.system)
        self.change("politics.json")["vote"]["named_ineligible"] = ["dead"]
        self.assertIn("CNT-DUP-001", self.codes())
        self.files = dict(self.system)
        self.change("politics.json")["named_crew_state"]["hit"]["range_post"]["gun"] = "crew.harrow"
        self.assertIn("CNT-TYPE-005", self.codes())
        self.files = dict(self.system)
        self.change("politics.json")["named_crew_state"]["next_hit"]["state"] = "missing"
        self.assertIn("CNT-TYPE-005", self.codes())

    def test_the_base_pool_holds_only_written_articles(self):
        self.change("progression.json")["between_runs"]["articles_unwritten"] = 12
        self.assertIn("CNT-DUP-001", self.codes())

    def test_card_offers_have_one_owner(self):
        self.change("combat/cards.json")["reward_rules"] = {"cards_shown": 3}
        self.assertIn("CNT-DUP-001", self.codes())

    def test_the_rules_of_account_order_and_port_moment_are_written(self):
        for name, path in (("economy.json", ("share_blocks", "account_rule")), ("economy.json", ("share_blocks", "divisible_rule")),
                           ("economy.json", ("ledger_extension", "payment_order")), ("economy.json", ("ledger_extension", "journal_rule")),
                           ("economy.json", ("fees", "rule")), ("recovery.json", ("port_moment",))):
            self.setUp()
            node = self.change(name)
            for key in path[:-1]:
                node = node[key]
            del node[path[-1]]
            self.assertIn("CNT-JSON-004", self.codes(), path)

    def test_a_promise_made_in_a_petition_says_what_keeps_it(self):
        answers = [r for g in self.change("politics.json")["grievances"]["definitions"] for r in g["resolutions"] if r["kind"] == "promise"]
        self.assertGreater(len(answers), 2)
        text = answers[0].pop("text")
        self.assertIn("CNT-JSON-004", self.codes())
        answers[0]["text"] = {"tr": text["tr"], "en": ""}
        self.assertIn("CNT-LOC-001", self.codes())

    def test_the_reserve_may_pay_the_port_and_a_run_may_be_left_anywhere(self):
        self.change("economy.json")["reserve"]["may_pay_for"].remove("fees")
        self.assertIn("CNT-DUP-001", self.codes())
        self.setUp()
        self.change("progression.json")["between_runs"]["abandoned_run"]["rule"] = "The captain may leave a run in any port call."
        self.assertIn("CNT-DUP-001", self.codes())

    def test_every_grievance_is_opened_by_something(self):
        reward = next(s for s in self.change("economy.json")["division_stances"] if s["id"] == "reward_one")
        self.assertNotIn("CNT-REF-002", self.codes())
        del reward["rival_grievance"]
        self.assertIn("CNT-REF-002", self.codes())

    def test_a_petition_promise_names_known_facts_and_a_later_half_has_its_number(self):
        answers = {r["id"]: r for g in self.change("politics.json")["grievances"]["definitions"] for r in g["resolutions"]}
        answers["give_shaw_the_guns"]["broken_by_facts"].append("fact.ran_for_fun")
        self.assertIn("CNT-REF-001", self.codes())
        self.setUp()
        answers = {r["id"]: r for g in self.change("politics.json")["grievances"]["definitions"] for r in g["resolutions"]}
        del answers["restore_and_waive"]["severity_delta_at_division"]
        self.assertIn("CNT-JSON-004", self.codes())

    def test_the_rules_that_two_files_share_are_written_on_both_sides(self):
        for name, path in V.RULES_OF_TWO_FILES + [("economy.json", ("cargo_defaults", "rule")), ("economy.json", ("injury_compensation", "due_rule"))]:
            self.setUp()
            node = self.change(name)
            for key in path[:-1]:
                node = node[key]
            del node[path[-1]]
            self.assertIn("CNT-JSON-004", self.codes(), path)

    def test_an_arrest_ends_with_every_exit(self):
        state = next(s for s in self.change("recovery.json")["states"] if s["id"] == "recovery.arrested")
        self.assertNotIn("CNT-RECOV-001", self.codes())
        state["sets_flags_on_any_exit"][0]["value"] = True
        self.assertIn("CNT-RECOV-001", self.codes())

    def test_a_voyage_of_fixed_length_closes_what_would_change_it(self):
        def voyage():
            self.setUp()
            return self.change("voyage.json")
        voyage()["route_generation"]["first_voyage_closed"]["variants"].remove("cautious")
        self.assertIn("CNT-DUP-001", self.codes())
        voyage()["route_generation"]["first_voyage_closed"]["commands"].remove("command.press_on")
        self.assertIn("CNT-DUP-001", self.codes())
        voyage()["final_voyage"]["closed_commands"]["commands"].append("command.fly")
        self.assertIn("CNT-TYPE-005", self.codes())
        for command in ("command.send_for_officer", "command.answer_grievance"):       # their scene would come after the last Watch
            voyage()["final_voyage"]["closed_commands"]["commands"].remove(command)
            self.assertIn("CNT-DUP-001", self.codes(), command)
        voyage()["contact_tiers"]["patrol_rule"] = "Tested against the percent of the pressure stage."
        self.assertIn("CNT-DUP-001", self.codes())
        self.setUp()
        del self.change("content/system_texts.json")["contact"]["unknown_sail"]
        self.assertIn("CNT-SYS-001", self.codes())
        self.setUp()
        self.change("content/system_texts.json")["contact"]["unknown_flag"]["tr"] = "Uzaktaki geminin bayrağı bu ışıkta ve bu mesafeden seçilmiyor"
        self.assertIn("CNT-LOC-005", V.verify_files(self.files, pacing=False).codes("warning"))
        priority = voyage()["watch_scheduler"]["priority"]
        priority.append(priority.pop(0))                                # the slot list of the final voyage is asked first
        self.assertIn("CNT-DUP-001", self.codes())
        voyage()["event_art"]["prop_places"]["crew_scene"]["not_in"].remove("chart_table")
        self.assertIn("CNT-DUP-001", self.codes())

    def test_the_rival_and_the_ninth_sailing_keep_the_numbers_of_politics(self):
        next(s for s in self.change("economy.json")["division_stances"] if s["id"] == "reward_one")["rival_grievance_severity_max"] = 6
        self.assertIn("CNT-RANGE-001", self.codes())
        self.setUp()
        next(g for g in self.change("politics.json")["grievances"]["definitions"] if g["id"] == "grievance.overlong_cruise")["severity"] = 4
        self.assertIn("CNT-DUP-001", self.codes())

    def test_promised_rows_and_settings_stand_in_the_data(self):
        rows = self.change("difficulty.json")["visibility"]["rows"]
        rows.remove(next(r for r in rows if r["value"] == "the grievance a choice opens"))
        self.assertIn("CNT-SYS-001", self.codes())
        self.setUp()
        settings = self.change("accessibility.json")["settings"]
        settings.remove(next(s for s in settings if s["id"] == "display.language"))
        self.assertIn("CNT-SYS-001", self.codes())

    def test_every_card_has_a_short_face(self):
        cards = self.change("combat/cards.json")["cards"]
        self.assertNotIn("CNT-LOC-005", self.codes())
        cards[0]["face"]["tr"] = "x" * 71
        self.assertIn("CNT-LOC-005", self.codes())
        cards[0]["face"]["tr"] = "x" * 70
        del cards[1]["upgrade"]["face"]["en"]
        self.assertIn("CNT-LOC-001", self.codes())
        del cards[1]["upgrade"]["face"]
        self.assertIn("CNT-JSON-004", self.codes())

    def test_a_rule_sentence_needs_a_handler(self):
        economy = self.change("economy.json")
        economy["loans"].pop("handler")
        self.assertIn("CNT-HANDLER-001", self.codes())

    def test_a_handler_covers_what_lies_below_it_and_a_note_needs_none(self):
        voyage = self.change("voyage.json")
        voyage["chains"]["deep"] = {"list": ["This sentence is a rule of its own."]}
        voyage["new_note"] = "A sentence that explains something to a reader."
        self.assertNotIn("CNT-HANDLER-001", self.codes())
        voyage["new_rule"] = "A sentence at the root that nobody carries out."
        self.assertIn("CNT-HANDLER-001", self.codes())
        voyage["handlers"]["new_rule"] = "chains.new_rule"
        self.assertNotIn("CNT-HANDLER-001", self.codes())
        voyage["handlers"]["gone_rule"] = "chains.gone_rule"
        self.assertIn("CNT-HANDLER-002", self.codes())

    def test_a_handler_has_one_place_and_a_plain_name(self):
        voyage = self.change("voyage.json")
        voyage["chains"]["handler"] = "contact_flow.run"
        self.assertIn("CNT-HANDLER-002", self.codes())
        voyage["chains"]["handler"] = "Chains Run"
        self.assertIn("CNT-HANDLER-002", self.codes())

    def test_a_scene_layer_is_whole(self):
        for key, value, code in (("x", None, "CNT-TYPE-001"), ("y", 2.5, "CNT-TYPE-006"), ("anchor", "middle", "CNT-TYPE-005"), ("repeat", "y", "CNT-TYPE-005"),
                                 ("state", "by_mood", "CNT-TYPE-005"), ("x", 900, "CNT-RANGE-001"),
                                 ("when", [{"state": "sky.colour", "operator": "equals", "value": 1}], "CNT-TYPE-003")):
            self.setUp()
            layer = self.change("voyage.json")["event_art"]["scenes"][0]["layers"][0]
            layer[key] = value
            self.assertIn(code, self.codes(), key)
        self.setUp()
        scenes = self.change("voyage.json")["event_art"]["scenes"]
        del scenes[1]["layers"][2]["y"]
        self.assertIn("CNT-JSON-004", self.codes())
        scenes[1]["layers"] = []
        self.assertIn("CNT-JSON-004", self.codes())

    def test_an_answer_that_is_too_late_is_a_real_answer(self):
        closed = self.change("run.json")["settlement"]["closed_answers"]
        closed[0]["resolution_ids"].append("sing_a_song")
        self.assertIn("CNT-REF-001", self.codes())
        closed[0]["resolution_ids"].pop()
        closed[1]["reason"]["en"] = ""
        self.assertIn("CNT-LOC-001", self.codes())

    def test_the_odds_of_a_found_item_cover_every_tier(self):
        prize = next(s for s in self.change("progression.json")["equipment"]["sources"] if s["id"] == "prize")
        del prize["percent_by_tier"]["patrol"]
        self.assertIn("CNT-SYS-001", self.codes())

    def test_a_harbour_picture_belongs_to_a_real_port(self):
        scene = next(s for s in self.change("voyage.json")["event_art"]["scenes"] if s["id"] == "harbour")
        scene["back_by_port"]["port.atlantis"] = "port_atlantis_back"
        self.assertIn("CNT-REF-001", self.codes())

    def test_a_broken_recovery_file_is_an_error_too(self):
        self.change("recovery.json")["states"][1] = 7
        self.assertIn("CNT-JSON-004", self.codes())

    def test_a_broken_list_in_any_system_file_does_not_crash(self):
        for name, path in (("politics.json", ("facts", 0)), ("politics.json", ("facts", 0, "id")), ("voyage.json", ("observations", "kinds", 0)),
                           ("voyage.json", ("event_selector", "families", 0)), ("economy.json", ("ship_limits",)), ("combat/enemies.json", ("enemies", 0))):
            self.files, node = dict(self.system), None
            node = self.change(name)
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = None
            self.assertTrue(self.codes(), (name, path))

    def test_broken_system_file_is_one_error(self):
        self.files["voyage.json"] = {"schema_version": 1}
        self.assertIn("CNT-JSON-004", self.codes())


class StoryFileTests(unittest.TestCase):
    """Fields with a rule of their own in the story files. Every file is loaded, because the flags are set in all of them."""

    @classmethod
    def setUpClass(cls):
        cls.loaded = V.load_all(ROOT, V.Report())
        V.read_only(cls.loaded)

    def setUp(self):
        self.files = dict(self.loaded)

    def codes(self):
        return [c for c in V.verify_files(self.files, pacing=False).codes("error") if c.split("-")[1] in ("REF", "JSON", "LOC", "FLAG", "SYS", "TYPE", "ID", "RANGE")]

    def change(self, name):
        self.files[name] = copy.deepcopy(self.files[name])
        return self.files[name]

    def test_a_text_variant_names_a_known_case_and_a_text_beside_it(self):
        self.assertEqual(self.codes(), [])
        arc = self.change("content/characters.json")["core_crew"][2]["arc"]
        arc["if_lost_if_harrow_absent"] = {"tr": "Yok.", "en": "Gone."}
        self.assertIn("CNT-REF-001", self.codes())
        del arc["if_lost_if_harrow_absent"]
        arc["farewell_if_cole_absent"] = {"tr": "Yok.", "en": "Gone."}
        self.assertIn("CNT-JSON-004", self.codes())
        del arc["farewell_if_cole_absent"]
        arc["if_lost_if_cole_absent"]["en"] = ""
        self.assertIn("CNT-LOC-001", self.codes())

    def test_the_accent_is_a_colour_of_the_world(self):
        self.assertEqual(self.codes(), [])
        self.change("content/characters.json")["core_crew"][0]["visual"]["accent_colour"] = "#FF00FF"
        self.assertIn("CNT-TYPE-005", self.codes())

    def test_every_origin_decision_and_the_election_have_a_picture_and_a_face(self):
        origin = self.change("content/origin.json")
        del origin["templates"][0]["decisions"][0]["art"]
        self.assertIn("CNT-JSON-004", self.codes())
        self.setUp()
        del self.change("content/origin.json")["election"]["bust"]
        self.assertIn("CNT-JSON-004", self.codes())
        self.setUp()
        self.change("content/origin.json")["templates"][1]["decisions"][0]["bust"] = {"who": "crew.mercer", "expression": "ashore"}
        self.assertIn("CNT-TYPE-005", self.codes())
        self.setUp()
        self.change("content/origin.json")["templates"][1]["decisions"][0]["bust"] = None           # nobody's face is there
        self.assertEqual(self.codes(), [])

    def test_the_captain_has_twelve_ready_names_of_his_own(self):
        captain = self.change("content/characters.json")["captain"]
        captain["ready_names"][3] = "Mercer"
        self.assertIn("CNT-ID-002", self.codes())
        captain["ready_names"][3] = captain["ready_names"][4]
        self.assertIn("CNT-ID-002", self.codes())
        captain["ready_names"].pop()
        self.assertIn("CNT-RANGE-001", self.codes())

    def test_the_skin_of_the_five_and_harrow_is_written(self):
        people = self.change("content/characters.json")
        self.assertNotIn("CNT-REF-002", self.codes())
        people["harrow"]["visual"]["costume"]["tr"] = "Düz gri bir ceket."
        self.assertIn("CNT-REF-002", self.codes())

    def first_promise(self):
        return next(o for o in self.change("content/origin.json")["election"]["options"] if o["id"] == "promise_the_first_chase")

    def test_first_run_words_stand_on_the_button_and_on_the_promise(self):
        del self.first_promise()["text_first_run"]
        self.assertIn("CNT-JSON-004", self.codes())
        self.setUp()
        option = self.first_promise()
        del next(e for e in option["effects"] if e["op"] == "promise")["text_first_run"]
        self.assertIn("CNT-JSON-004", self.codes())
        self.setUp()
        self.first_promise()
        rule = next(r for r in self.change("voyage.json")["promise_rules"] if r["id"] == "promise.first_chase")
        del rule["kept_by_facts_first_run"]                             # words for the first run without a rule for it
        self.assertIn("CNT-REF-002", self.codes())

    def test_every_memory_line_is_chosen_and_the_lost_ship_comes_first(self):
        endings = self.change("content/ports.json")["endings"]
        endings["memory_slots"][-1]["pick_first"].pop(0)
        self.assertIn("CNT-SYS-002", self.codes())
        self.setUp()
        del self.change("content/ports.json")["endings"]["memory_lines"]["the_dead_sunk"]
        self.assertIn("CNT-SYS-001", self.codes())

    def glossary(self, count=60):
        term = lambda i: {"id": "term.word_%d" % i, "name": {"tr": "Söz %d" % i, "en": "Word %d" % i}, "match": {"tr": ["söz%d" % i], "en": ["word%d" % i]},
                          "text": {"tr": "Kısa bir açıklama.", "en": "A short explanation."}}
        self.files[V.GLOSSARY] = {"schema_version": 1, "id": "foundation.content.glossary", "authority": "x", "notes": {}, "terms": [term(i) for i in range(count)]}
        return self.files[V.GLOSSARY]["terms"]

    def gloss(self):
        report, data = V.Report(), self.files[V.GLOSSARY]
        validator = V.Validator({V.GLOSSARY: data}, report, pacing=False)
        validator.collect()
        validator.glossary(data)
        return report.codes("error")

    def test_a_glossary_term_is_whole_in_both_languages(self):
        self.glossary()[0]["match"]["en"] = []
        self.assertIn("CNT-LOC-006", V.verify_files(self.files, pacing=False).codes("error"))
        self.glossary()
        self.assertEqual(self.gloss(), [])
        for code, change in (("CNT-LOC-006", lambda t: t["match"].update(tr=[])), ("CNT-LOC-006", lambda t: t["match"].pop("en")),
                             ("CNT-LOC-006", lambda t: t["match"].update(en=["Word"])), ("CNT-LOC-003", lambda t: t["text"].update(tr="{count} gün.", en="{count} days.")),
                             ("CNT-LOC-005", lambda t: t["text"].update(en="word " * 26)), ("CNT-LOC-001", lambda t: t["name"].pop("en")),
                             ("CNT-ID-001", lambda t: t.update(id="term.Word")), ("CNT-ID-002", lambda t: t.update(id="term.word_1")), ("CNT-JSON-003", lambda t: t.update(note="x"))):
            change(self.glossary()[0])
            self.assertIn(code, self.gloss())

    def test_the_glossary_holds_sixty_to_eighty_five_terms(self):
        for count, codes in ((59, ["CNT-RANGE-001"]), (85, []), (86, ["CNT-RANGE-001"])):
            self.glossary(count)
            self.assertEqual(self.gloss(), codes, count)

    def test_harrows_last_line_covers_every_fate_of_his(self):
        ending = self.change("content/ports.json")["endings"]["deposed_by_vote"]
        line = ending["harrow_line"].pop("flag.harrow_lost")
        self.assertIn("CNT-SYS-001", self.codes())
        ending["harrow_line"]["flag.harrow_lost"] = line
        ending["harrow_line"]["flag.harrow_flew_away"] = {"tr": "Uçtu.", "en": "He flew."}
        self.assertIn("CNT-FLAG-001", self.codes())
        del ending["harrow_line"]["flag.harrow_flew_away"]
        del ending["harrow_line_rule"]
        self.assertIn("CNT-JSON-004", self.codes())


class SystemTextTests(unittest.TestCase):
    """content/system_texts.json: the real file is complete, and every hole in a copy of it is named."""

    @classmethod
    def setUpClass(cls):
        cls.loaded = V.load_all(ROOT, V.Report())
        V.read_only(cls.loaded)

    def setUp(self):
        self.files = dict(self.loaded)
        self.texts = copy.deepcopy(self.loaded[V.SYSTEM_TEXTS])
        self.files[V.SYSTEM_TEXTS] = self.texts

    def report(self):
        report = V.Report()
        V.Validator(self.files, report, pacing=False).system_texts()
        return report

    def change(self, name):
        self.files[name] = copy.deepcopy(self.files[name])
        return self.files[name]

    def assertCode(self, code, level="error"):
        self.assertIn(code, self.report().codes(level))

    def petition(self, name):
        return next(p for p in self.texts["petitions"] if p["grievance"] == "grievance." + name)

    def test_the_real_file_has_no_finding(self):
        self.assertEqual(self.report().sorted(), [])

    def test_the_whole_validator_reads_it(self):
        del self.texts["closed_by_deed"]["crew.cole"]
        self.assertIn("CNT-SYS-001", V.verify_files(self.files, pacing=False).codes("error"))

    def test_a_missing_file_is_reported(self):
        self.assertIn(V.SYSTEM_TEXTS, V.EXPECTED)

    def test_every_grievance_has_a_petition(self):
        self.texts["petitions"].remove(self.petition("empty_stores"))
        self.assertCode("CNT-SYS-001")

    def test_a_new_grievance_or_resolution_needs_text(self):
        definitions = self.change("politics.json")["grievances"]["definitions"]
        definitions[0]["resolutions"].append({"id": "sing_a_song", "kind": "concede", "severity_delta": -1})
        self.assertCode("CNT-SYS-001")
        definitions[0]["resolutions"].pop()
        self.assertEqual(self.report().codes(), [])
        definitions.append(dict(definitions[0], id="grievance.bad_soup"))
        self.assertCode("CNT-SYS-001")

    def test_owner_and_cohort_both_speak(self):
        for who in ("crew.shaw", "cohort.gunners"):
            self.setUp()
            del self.petition("coward_command")["presented"][who]
            self.assertCode("CNT-SYS-001")

    def test_anyone_can_be_let_down(self):
        for who in V.PEOPLE:
            self.setUp()
            del self.petition("broken_promise")["presented"][who]
            self.assertCode("CNT-SYS-001")

    def test_refusal_needs_words(self):
        del self.petition("wasted_lives")["refuse"]["reply"]["crew.baptiste"]
        self.assertCode("CNT-SYS-001")

    def test_unknown_speaker_and_answer(self):
        self.petition("coward_command")["presented"]["crew.harrow"] = {"tr": "Olmaz.", "en": "No."}
        self.assertCode("CNT-SYS-002")
        self.setUp()
        self.petition("coward_command")["answers"][0]["resolution"] = "pay_the_piper"
        self.assertCode("CNT-SYS-002")
        self.assertCode("CNT-SYS-001")

    def test_every_challenger_and_voter_speaks(self):
        for path in (("openings", "crew.rooke"), ("openings", "cohort"), ("after_lost", "crew.shaw"), ("call", "log"),
                     ("results", "held_again"), ("votes", "cohort.artisans")):
            self.setUp()
            del self.texts["challenge"][path[0]][path[1]]
            self.assertCode("CNT-SYS-001")
        self.setUp()
        del self.texts["challenge"]["votes"]["crew.cole"]["against"]
        self.assertCode("CNT-SYS-001")

    def test_every_last_action_has_words(self):
        actions = self.texts["challenge"]["last_actions"]
        self.texts["challenge"]["last_actions"] = [a for a in actions if a["action"] != "open_the_books"]
        self.assertCode("CNT-SYS-001")
        self.setUp()
        record = next(a for a in self.texts["challenge"]["last_actions"] if a["action"] == "stand_on_the_record")
        del record["by_pillar"]["courage"]
        self.assertCode("CNT-SYS-001")

    def test_every_stance_and_rival_is_covered(self):
        self.texts["division"]["reactions"][1]["stances"].remove("waive_all")
        self.assertCode("CNT-SYS-001")
        self.setUp()
        del self.texts["division"]["reactions"][2]["lines"]["cohort.gunners"]
        self.assertCode("CNT-SYS-001")
        self.setUp()
        del self.texts["division"]["reward"]["passed_over"]["crew.rooke"]
        self.assertCode("CNT-SYS-001")
        self.setUp()
        del self.texts["division"]["concealed"]["rooke_silent"]
        self.assertCode("CNT-SYS-001")

    def test_rookes_price_has_two_buttons(self):
        for path in (("pay",), ("refuse", "reply")):
            self.setUp()
            node = self.texts["division"]["concealed_answers"]
            for key in path[:-1]:
                node = node[key]
            del node[path[-1]]
            self.assertTrue({"CNT-SYS-001", "CNT-JSON-004"} & set(self.report().codes("error")), path)

    def test_every_pressure_stage_is_announced(self):
        self.texts["pressure"]["rises"].pop()
        self.assertCode("CNT-SYS-001")
        self.setUp()
        self.texts["pressure"]["falls"].append({"stage": "blockade", "speaker": "crew.cole", "text": {"tr": "Düştü mü?", "en": "Did it fall?"}})
        self.assertCode("CNT-SYS-002")

    def test_the_long_run_and_the_last_promises_have_words(self):
        del self.texts["pressure"]["late_voyage"]
        self.assertCode("CNT-JSON-004")
        self.setUp()
        del self.texts["settlement"]["open_promise"]["pay"]["reply"]
        self.assertCode("CNT-JSON-004")
        self.setUp()
        self.texts["settlement"]["open_promise"]["refuse"]["label"] = {"tr": "{watches} vardiya", "en": "{watches} Watches"}
        self.assertCode("CNT-LOC-003")

    def test_moments_need_their_speakers_and_real_facts(self):
        moments = {m["moment"]: m for m in self.texts["moments"]}
        del moments["promise_kept"]["lines"]["cohort.deckhands"]
        self.assertCode("CNT-SYS-001")
        self.setUp()
        self.texts["moments"][0]["facts"] = ["fact.lost_a_hat"]
        self.assertCode("CNT-REF-001")

    def test_a_hurt_or_dead_person_has_words(self):
        for part, key in (("named_crew", "injured"), ("named_crew", "recovered"), ("named_crew", "dead"), ("combat", "named_risk"), ("combat", "named_risk_again")):
            self.setUp()
            del self.texts[part][key]
            self.assertCode("CNT-SYS-001")
        self.setUp()
        self.texts["combat"]["named_risk"] = {"tr": "Biri vurulacak.", "en": "Somebody will be hit."}      # the forecast must carry its two facts
        self.assertCode("CNT-LOC-003")

    def test_tutorial_follows_the_disclosure_list(self):
        self.change("voyage.json")["first_run"]["disclosure"][4]["opens"].append("the weather glass")
        self.assertCode("CNT-SYS-001")
        self.setUp()
        self.texts["tutorial"][0]["notes"][0]["opens"] = "everything"
        self.assertCode("CNT-SYS-002")

    def test_the_content_note_is_written(self):
        note = self.texts.pop("content_note")
        self.assertCode("CNT-JSON-004")
        self.texts["content_note"] = dict(note, en=note["en"] + " {ship}")
        self.assertCode("CNT-LOC-003")

    def test_both_languages_are_needed(self):
        self.petition("coward_command")["presented"]["crew.shaw"]["tr"] = " "
        self.assertCode("CNT-LOC-001")

    def test_a_line_uses_only_what_its_rule_fills_in(self):
        self.texts["closed_by_deed"]["crew.cole"] = {"tr": "{amount} çivi.", "en": "{amount} nails."}
        self.assertCode("CNT-LOC-003")

    def test_the_same_line_twice_is_an_error(self):
        self.texts["closed_by_deed"]["crew.cole"] = dict(self.texts["closed_by_deed"]["crew.mercer"])
        self.assertCode("CNT-SYS-003")

    def test_long_tutorial_note_is_a_warning(self):
        self.texts["tutorial"][0]["notes"][0]["text"]["en"] = "word " * 21
        self.assertCode("CNT-LOC-005", "warning")

    def test_wrong_types_do_not_crash(self):
        for key in list(self.texts):
            for value in (None, 7, [None], {"a": None}, []):
                self.setUp()
                self.texts[key] = value
                self.report()


class DocumentTests(unittest.TestCase):
    """What stands in a document and in the data at once: names, tables and layers."""

    @classmethod
    def setUpClass(cls):
        cls.files, cls.docs = V.load_all(ROOT, V.Report()), V.load_documents(ROOT)

    def codes(self, files=None, **docs):
        report = V.Report()
        V.check_documents(dict(self.files, **(files or {})), dict(self.docs, **docs), report)
        return report.codes()

    def changed(self, name):
        return {name: copy.deepcopy(self.files[name])}

    def without(self, doc, text, new=""):
        self.assertIn(text, self.docs[doc])
        return {doc: self.docs[doc].replace(text, new)}

    def test_the_documents_agree_with_the_data(self):
        self.assertEqual(self.codes(), [])

    def test_missing_documents_are_not_judged(self):
        report = V.Report()
        V.check_documents(self.files, {}, report)
        self.assertEqual(report.codes(), [])

    def test_every_handler_stands_once_in_the_register(self):
        self.assertIn("CNT-HANDLER-001", self.codes(**self.without("tech", "`chains.run`", "`chains.walk`")))
        self.assertIn("CNT-HANDLER-002", self.codes(**self.without("tech", "`loans.terms`", "`loans.terms`, `chains.run`")))
        self.assertIn("CNT-REF-001", self.codes(**self.without("tech", "| M2-21 | `vote.count`", "| M2-99 | `vote.count`")))

    def test_a_sound_waits_for_a_real_event(self):
        self.assertIn("CNT-REF-001", self.codes(**self.without("art", "| `WatchStarted` |", "| `WatchBegan` |")))

    def test_the_data_names_only_real_commands_and_events(self):
        files = self.changed("run.json")
        files["run.json"]["settlement"]["command"] = "CloseTheBooks"
        self.assertIn("CNT-REF-001", self.codes(files))
        files = self.changed("voyage.json")
        files["voyage.json"]["chains"]["room_rule"] += " MakePromise comes later."
        self.assertIn("CNT-REF-001", self.codes(files))

    def test_nothing_is_sold_after_the_crew_proposal(self):
        self.assertIn("CNT-REF-002", self.codes(**self.without("tech", "- **Liman komutları:** `RepairShip`", "- **Liman komutları:** `SellCargo`, `RepairShip`")))

    def test_every_decision_has_a_screen(self):
        self.assertIn("CNT-REF-001", self.codes(**self.without("art", "| `FinalExitPending` | Kapanış, çıkış adımı |\n")))

    def test_every_key_of_the_story_files_has_a_row(self):
        files = self.changed("content/ports.json")
        files["content/ports.json"]["ports"][0]["smell"] = "tar"
        self.assertIn("CNT-JSON-003", self.codes(files))

    def test_the_scene_layers_are_those_of_the_table(self):
        files = self.changed("voyage.json")
        files["voyage.json"]["event_art"]["scenes"][0]["layers"][1]["x"] += 1
        self.assertIn("CNT-DUP-001", self.codes(files))
        files["voyage.json"]["event_art"]["scenes"][0]["layers"][1]["x"] -= 1
        files["voyage.json"]["event_art"]["scenes"][9]["layers"].pop()
        self.assertIn("CNT-DUP-001", self.codes(files))

    def test_every_picture_of_a_layer_is_on_the_asset_list(self):
        self.assertIn("CNT-REF-001", self.codes(assets=self.docs["assets"].replace("env_open_boat,", "env_dinghy,")))
        self.assertIn("CNT-REF-001", self.codes(assets=self.docs["assets"].replace("empty;rowed*4", "empty;sailed*4")))

    def test_the_package_list_is_a_plan_that_can_be_walked(self):
        def codes(**docs):
            report, docs = V.Report(), dict(self.docs, **docs)
            V.check_packages(docs["packages"], docs["production"], report)
            return report.codes()

        self.assertEqual(codes(), [])
        row = "M1-07,M1,Temel değer tipleri,M1-01,"
        for old, new in ((row, row.replace(",M1-01,", ",M9-99,")), (row, row.replace(",M1-01,", ",M3-28,")), ("; (4) Taşma", "; (9) Taşma")):   # nobody, a circle, a gap
            self.assertEqual(codes(**self.without("packages", old, new)), ["CNT-REF-004"])
        self.assertEqual(codes(**self.without("production", "| M3 | 4 S, 19 M, 5 L |", "| M3 | 4 S, 20 M, 4 L |")), ["CNT-DUP-001"])

    def test_a_reason_has_the_same_words_on_the_button_and_in_the_table(self):
        files = self.changed("run.json")
        files["run.json"]["settlement"]["closed_answers"][0]["reason"]["en"] = "Too late for that."
        self.assertIn("CNT-DUP-001", self.codes(files))
        files = self.changed("voyage.json")
        files["voyage.json"]["route_generation"]["first_voyage_closed"]["reason"]["en"] = "Not on the first voyage."
        self.assertIn("CNT-DUP-001", self.codes(files))

    def test_a_written_posting_stands_on_a_legal_path(self):
        files = self.changed("economy.json")
        del files["economy.json"]["ledger_extension"]["legal_stage_kind_accounts"]["gross_source"]    # found equipment has nowhere to go
        self.assertEqual(self.codes(files), ["CNT-REF-002"])
        files = self.changed("economy.json")
        files["economy.json"]["ledger_extension"]["effect_postings"]["cargo"] = "gross_source x source: external.prize_origin -X, ship.usable_supplies +X"
        self.assertEqual(self.codes(files), ["CNT-REF-002"])


class SchedulerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = V.load_all(ROOT, V.Report())
        cls.voyage, cls.run_data = files["voyage.json"], files["run.json"]

    def scheduler(self, seed=1):
        return V.WatchScheduler(self.voyage, V.Pcg32(seed, "event_selection"))

    def test_pcg32_matches_the_published_vector(self):
        rng = V.Pcg32.__new__(V.Pcg32)
        rng.inc, rng.state = (54 << 1) | 1, 0
        rng.next()
        rng.state = (rng.state + 42) & V.Pcg32.M64
        rng.next()
        self.assertEqual([rng.next() for _ in range(4)], [0xa15c02b7, 0x7b47f409, 0xba1d3330, 0x83d2f293])

    def test_same_seed_same_watches(self):
        def play(seed):
            s, out = self.scheduler(seed), []
            for _ in range(5):
                s.depart(4, True)
                out += [s.choose() for _ in range(4)]
            return out
        self.assertEqual(play(7), play(7))
        self.assertGreater(len({tuple(play(n)) for n in range(20)}), 15)

    def test_pending_politics_comes_first_but_not_three_times(self):
        s = self.scheduler()
        s.depart(5, False)
        out = [s.choose(politics_due=True) for _ in range(3)]
        self.assertEqual(out[:2], [V.CREW_POLITICS] * 2)
        self.assertNotEqual(out[2], V.CREW_POLITICS)

    def test_the_blockade_brings_a_second_contact(self):
        for seed in range(200):
            s = self.scheduler(seed)
            s.depart(3 + seed % 3, 2)
            out = [s.choose() for _ in range(3 + seed % 3)]
            self.assertEqual(out.count(V.CONTACT), 2, out)

    def test_planned_contact_always_arrives_and_only_once(self):
        for seed in range(200):
            s = self.scheduler(seed)
            s.depart(3 + seed % 3, True)
            out = [s.choose() for _ in range(3 + seed % 3)]
            self.assertEqual(out.count(V.CONTACT), 1)

    def test_no_contact_without_a_plan(self):
        for seed in range(100):
            s = self.scheduler(seed)
            s.depart(5, False)
            self.assertNotIn(V.CONTACT, [s.choose() for _ in range(5)])

    def test_filters_hold_in_every_voyage(self):
        stats = V.simulate_pacing(self.voyage, self.run_data, {}, runs=300)
        self.assertEqual((stats["bad_streaks"], stats["thin_voyages"]), (0, 0))
        self.assertEqual(V.pacing_problems(stats, self.voyage), [])

    def test_token_debt_is_paid_back(self):
        s = self.scheduler()
        s.tokens = dict.fromkeys(s.tokens, 0)
        s.debt[V.CREW_POLITICS] = 3
        s.refill()
        self.assertEqual((s.tokens[V.CREW_POLITICS], s.debt[V.CREW_POLITICS]), (1, 0))

    def test_final_voyage_always_ends_with_the_crew(self):
        for watches in (3, 4, 5):
            for hunters in (0, 1, 2):
                slots = V.final_slots(self.voyage, watches, hunters)
                self.assertEqual(slots[0], V.CONTACT)
                self.assertEqual(slots[-1], V.CREW_POLITICS)
                self.assertEqual(len(slots), max(watches, 2 + hunters))


class RunSimulatorRuleTests(unittest.TestCase):
    """The rules of voyage.json and economy.json that tools/foundation/run_sim.py plays, one at a time."""

    @classmethod
    def setUpClass(cls):
        cls.rules = run_sim.Rules()

    def run_of(self, seed=1):
        return run_sim.Run(self.rules, "competent", random.Random(seed))

    def step_3(self, who):
        return next(e for e in self.rules.scenes.values() if e["type"] == "arc" and e["speaker"] == who and e["arc_step"] == 3)

    def test_the_same_run_does_not_depend_on_the_runs_before_it(self):
        def result(rules, seed):
            run = run_sim.Run(rules, "competent", random.Random(seed)).play()
            return run.over, run.voyage, run.share, run.pressure, run.hull
        used = [result(self.rules, seed) for seed in range(60)]
        fresh = run_sim.Rules()
        self.assertEqual(used[40:], [result(fresh, seed) for seed in range(40, 60)])

    def test_step_3_of_a_lead_waits_for_the_clash(self):
        run = self.run_of()
        run.leads, scene = ["crew.mercer", "crew.shaw"], self.step_3("crew.mercer")
        place = "port" if scene["place"] == "port" else "sea"
        self.assertFalse(run.fits(scene, place))
        run.seen["clash"] = 1
        self.assertTrue(run.fits(scene, place))

    def test_an_arc_closed_by_a_clash_stays_closed(self):
        run, scene = self.run_of(), self.step_3("crew.cole")
        self.assertTrue(run.open_arc(scene))
        run.flags["flag.arc_cole_unmended"] = True
        self.assertFalse(run.open_arc(scene))

    def test_a_port_scene_plays_only_in_its_ports(self):
        run, scene = self.run_of(), dict(self.step_3("crew.rooke"), place="port", arc_step=1, ports_any=["port.charles_town"])
        run.harbour = "port.nassau"
        self.assertFalse(run.fits(scene, "port"))
        run.harbour = "port.charles_town"
        self.assertTrue(run.fits(scene, "port"))

    def test_harrow_is_owed_from_his_due_voyage_on(self):
        run = self.run_of()
        run.flags = {"flag.harrow_lost": True}
        run.owe_harrow(4, 4)
        self.assertEqual(run.agenda, [])
        run.owe_harrow(5, 4)
        run.owe_harrow(5, 4)
        self.assertEqual([(a[0], a[1], a[3] - run.watch) for a in run.agenda], [("event", "event.six_receipts", 3)])

    def test_a_named_person_is_hurt_first_and_dies_only_the_second_time(self):
        run, shaw = self.run_of(), "crew.shaw"
        everyone = sum(b for _, b, _ in run.ballots("crew.mercer"))
        run.griev = []
        run.grieve("grievance.coward_command")
        run.struck_down(shaw)
        trust = run.trust[shaw]
        run.nudge(shaw, 2)
        self.assertEqual(run.trust[shaw], trust)
        self.assertEqual(run.griev[0][1], "cohort.gunners")
        self.assertEqual(sum(b for _, b, _ in run.ballots("crew.mercer")), everyone - 2)
        self.assertEqual(run.total_blocks(), self.rules.total_blocks)   # he keeps his share
        self.assertFalse(run.meets([{"state": "alive.crew.shaw", "operator": "equals", "value": True}]))
        for watch in range(self.rules.falls["first_hit"]["off_duty_watches"]):
            run.tick()
            self.assertFalse(run.on_duty(shaw))
        run.tick()
        self.assertTrue(run.on_duty(shaw))
        run.struck_down(shaw)
        self.assertEqual((run.dead, run.total_blocks()), (shaw, self.rules.total_blocks - 2))
        for _ in range(2):
            run.out.clear()
            run.struck_down("crew.cole")
        self.assertEqual(run.dead, shaw)                                # one death in a run

    def test_the_wounded_first_makes_the_worst_wound_lighter(self):
        run = self.run_of()
        run.claims, run.wounded, run.fresh = [], [], []
        run.hurt(14)
        self.assertEqual((sum(c for c, _ in run.claims), len(run.wounded)), (55, 3))  # two treated, one incapacitated, one lost for good
        self.assertEqual(run.lighten(), "permanent_loss")
        self.assertEqual((sum(c for c, _ in run.claims), len(run.wounded)), (40, 4))
        run.out["crew.baptiste"] = 99
        self.assertEqual(run.lighten(), "treatment")                    # without the surgeon only a light case can be helped
        self.assertEqual((sum(c for c, _ in run.claims), len(run.wounded)), (35, 3))

    def test_a_claim_is_due_at_the_next_port_call(self):
        run = self.run_of()
        run.claims, run.wounded, run.fresh = [], [], []
        run.hurt(14)
        self.assertEqual(run.matured(), [])
        run.calls += 1
        self.assertEqual(run.matured(), run.claims)

    def test_a_battle_tests_a_promise_once_and_asks_first_what_breaks_it(self):
        for facts, kept in ((["fact.prize_taken"], True), (["fact.prize_taken", "fact.heavy_casualties"], False), (["fact.surrendered_first"], True)):
            run, answers = self.run_of(), []
            run.promises = [["crew.baptiste", 99, None, "promise.baptiste_hours_warning"]]
            run.answer_promise = lambda promise, result: answers.append(result)
            run.words_tested(facts)
            self.assertEqual(answers, [kept], facts)

    def test_a_second_surrender_forces_the_challenge_that_is_already_running(self):
        run = self.run_of()
        run.watch, run.voyage, run.chal = 12, 3, [13, False]
        run.fact("fact.surrendered_again")
        self.assertEqual(run.chal, [13, True])                          # the same challenge, and the rival no longer stands down
        run.chal = None
        run.fact("fact.surrendered_again")
        self.assertEqual(run.chal, [12 + self.rules.P["challenge"]["warning_watches"], True])

    def test_a_reward_opens_a_grievance_with_the_rival(self):
        run, blocks = self.run_of(), self.rules.total_blocks
        run.griev, run.cash, run.trust = [], 40 * blocks, dict(run.trust, **{"crew.mercer": -5})
        for severity in (1, 2, 3, 3):                                   # the captain keeps rewarding Mercer, and Shaw keeps count
            run.trust["crew.mercer"] = -5
            run.divide(10 * blocks, "reward_one")
            self.assertEqual([(g[0], g[1], g[2]) for g in run.griev], [("grievance.passed_over", "crew.shaw", severity)])

    def test_what_becomes_of_a_prize(self):
        def after(choice):
            run = self.run_of()
            run.pol = dict(run.pol, prize=choice)
            run.lots, run.capacity_used, run.pressure, run.witness, run.pil = [], 0, 5, 0, [0, 0, 0, 0]
            run.take_prize("normal", 500, False)
            return run
        part = 500 * self.rules.E["targets"]["normal"]["vessel_percent"] // 100
        run = after("keep")
        self.assertEqual((sum(x[0] for x in run.lots), run.hands_away(), run.pressure), (500, self.rules.prize["prize_crew_hands"]["normal"], 5))
        run = after("strip")
        self.assertEqual((sum(x[0] for x in run.lots), run.hands_away(), run.pressure, run.witness), (500 - part, 0, 6, 1))
        run = after("scuttle")
        self.assertEqual((sum(x[0] for x in run.lots), run.hands_away(), run.pressure, run.pil[1]), (500 - part, 0, 5, -1))
        run = after("release")
        self.assertEqual((run.lots, run.pressure, run.pil[0]), ([], 4, 1))

    def test_a_ship_nobody_buys_sails_on_with_her_crew(self):
        for port, stays in (("port.tern_inlet", True), ("port.nassau", False)):
            run = self.run_of()
            run.voyage, run.bound_for, run.lots = 1, port, [[80, 10, 0, 6]]
            run.port()
            self.assertEqual(run.hands_away(), 6 if stays else 0, port)

    def test_a_deed_that_needs_another_division_is_too_late_when_the_account_closes(self):
        for closing, grows in ((False, 0), (True, 1)):
            run = self.run_of()
            run.griev, run.closing = [], closing
            run.grieve("grievance.empty_chest")
            grievance = run.griev[0]
            before = grievance[2]
            run.hear(grievance, True)
            self.assertEqual(grievance[2] - before, grows, "closing: %s" % closing)

    def test_deep_debt_is_asked_once_in_a_port_call(self):
        run = self.run_of()
        run.debts, run.powder, run.cash = [[120, 2]], 12, 400
        run.collapses()
        exits = sum(run.rec_uses.values())
        run.debts = [[120, 2]]
        run.collapses()
        self.assertEqual((exits, sum(run.rec_uses.values())), (1, 1))

    def test_debt_stops_at_the_ceiling_and_at_nothing(self):
        run = self.run_of()
        run.debts = [[110, 2]]
        run.apply([{"op": "resource", "target": "company.debt", "delta": 60}])
        self.assertEqual(run.debt(), self.rules.E["loans"]["maximum_total_debt"])
        cash = run.cash
        for _ in range(4):
            run.apply([{"op": "resource", "target": "company.debt", "delta": -40}])
        self.assertEqual((run.debt(), run.cash), (0, cash))


class CommandLineTests(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "verify_foundation.py"), *args], capture_output=True, text=True)

    def test_empty_repository_reports_missing_files_and_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_tool("--root", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("CNT-FILE-001", result.stdout)
            self.assertEqual(self.run_tool("--root", folder, "--strict").returncode, 1)

    def test_broken_and_duplicate_json(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / V.BASE
            base.mkdir(parents=True)
            (base / "economy.json").write_text("{", encoding="utf-8")
            (base / "politics.json").write_text('{"a": 1, "a": 2}', encoding="utf-8")
            result = self.run_tool("--root", folder)
            self.assertEqual(result.returncode, 1)
            self.assertIn("CNT-JSON-001", result.stdout)
            self.assertIn("CNT-JSON-002", result.stdout)

    def test_output_is_stable(self):
        first, second = self.run_tool("--json"), self.run_tool("--json")
        self.assertEqual(first.stdout, second.stdout)
        order = [(d["level"], d["file"]) for d in json.loads(first.stdout)["diagnostics"]]
        self.assertEqual(order, sorted(order, key=lambda x: (V.RANK[x[0]], x[1])))


if __name__ == "__main__":
    unittest.main()
