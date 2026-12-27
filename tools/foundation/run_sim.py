#!/usr/bin/env python3
"""Whole-run balance simulator for The Captain's Share (foundation data).

Plays complete runs, origin to end, with rule-following bots. Every number comes from
prototypes/foundation/{economy,politics,pressure,recovery,run,voyage}.json, content/origin.json
and content/ports.json; this file holds only procedures. Combat is never assumed: every fight is a
measured battle from combat/outcomes.json that began with nearly the same ship, or the engine itself.
After a full battle the captain gives one order (voyage.json aftermath_orders), a heavy loss takes one of the
five named crew off duty (politics.json named_crew_state), and every prize asks what becomes of the ship
(economy.json prize_disposition). Kept prizes sail on with a prize crew until a port buys ships or the captain leaves them behind.
Four runs in a row belong to one profile and remember what it has seen: events, crew scenes, the origin and who led.

  python3 tools/foundation/run_sim.py                      all policies, R1-R9 and the reported R10, 10,000 runs each
  python3 tools/foundation/run_sim.py --runs 2000          quicker look
  python3 tools/foundation/run_sim.py --policy competent   one policy, detailed
  python3 tools/foundation/run_sim.py --combat live        play every battle with combat_sim.py (slow; checks the table)
  python3 tools/foundation/run_sim.py --causes             why the competent captain loses
  python3 tools/foundation/run_sim.py --recovery-proof     exhaustive no-soft-lock check
  python3 tools/foundation/run_sim.py --validate           cross-file checks only
  python3 tools/foundation/run_sim.py --trace 7            one run told line by line
  python3 tools/foundation/run_sim.py --sweep              difficulty and ambition table
  python3 tools/foundation/run_sim.py --decisions          what each habit is worth to a competent player; also the run that is left after voyage 7
  python3 tools/foundation/run_sim.py --first-run          first runs of a new profile: fixed origin, scripted voyage 1, the tutorial ship keeps promise.first_chase
  python3 tools/foundation/run_sim.py --set economy.json:opening.cash=60      try a value without touching the file

Policies, exploit bots, decision variants and every tuning number of the bots are in run.json, simulation.
--sweep first measures battles for levels with another enemy Hull and keeps them in --tables (default: the temp folder).

The bots are not people. A pass shows that the rules hold together and that no single
habit wins too often. It does not show that the game is balanced for players or fun.
Standard library only, Python 3.9.
"""
import argparse, collections, hashlib, json, math, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'prototypes', 'foundation')
PILLARS = ['fairness', 'fortune', 'courage', 'seamanship']
PI = {p: i for i, p in enumerate(PILLARS)}
NAMED = ['crew.mercer', 'crew.shaw', 'crew.baptiste', 'crew.cole', 'crew.rooke']
COHORTS = ['cohort.deckhands', 'cohort.gunners', 'cohort.artisans']
SHIP = {'ship.hull': 'hull', 'ship.rigging': 'rigging', 'ship.crew': 'crew', 'ship.readiness': 'readiness',
        'ship.powder': 'powder', 'ship.provisions': 'provisions'}
TRIAL = 'CAPTAINS_SHARE_TRIAL_VALUES'
ECHOES = {'fact.prize_concealed': 'flag.echo_short_count', 'fact.promise_broken': 'flag.echo_broken_word',
          'fact.wasted_lives': 'flag.echo_spent_lives'}      # content/characters.json harrow.four_deeds: what the game itself writes down
GUARD = 12          # program safety: more recovery steps than this in one port call counts as a lock
EFFECT_OPS = {'resource', 'pillar', 'trust', 'pressure', 'promise', 'resolve_promise', 'grievance',
              'resolve_grievance', 'fact', 'flag', 'schedule', 'card', 'injury', 'cargo'}


def read(*parts):
    """One data file. Trial values from --set travel in an environment variable, so that the workers see them too."""
    with open(os.path.join(DATA, *parts), encoding='utf-8') as fh:
        data = json.load(fh)
    for name, path, value in json.loads(os.environ.get(TRIAL, '[]')):
        if name == parts[-1]:
            at, keys = data, path.split('.')
            for x in keys[:-1]:
                at = at[int(x)] if isinstance(at, list) else at[x]
            at[int(keys[-1]) if isinstance(at, list) else keys[-1]] = value
    return data


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def ceil_div(a, b):
    return -(-a // b)


# ------------------------------------------------------------------- data
class Rules:
    """Loads the five files once and builds fast lookups. Adds no numbers of its own."""

    def __init__(self, difficulty='normal', ambition='ambition.own_door', combat='auto'):
        self.E, self.P, self.C = read('economy.json'), read('politics.json'), read('pressure.json')
        self.R, self.U = read('recovery.json'), read('run.json')
        E, P, C, R, U = self.E, self.P, self.C, self.R, self.U
        self.sim = U['simulation']
        self.tune = self.sim['policy_tuning']
        self.policies = {}
        for name, pol in list(self.sim['policies'].items()) + list(self.sim['exploit_policies'].items()):
            base = dict(self.policies[pol['inherits']]) if 'inherits' in pol else {}
            base.update(pol)
            self.policies[name] = base
        self.max = E['ship_limits']
        self.steps = {int(k): v for k, v in P['trust_from_pillars']['steps_by_absolute_pillar_delta'].items()}
        self.fact_cap = P['trust_from_pillars']['max_change_per_fact']
        self.pillar_bounds = (P['bounds']['pillar']['min'], P['bounds']['pillar']['max'])
        self.trust_bounds = (P['bounds']['trust']['min'], P['bounds']['trust']['max'])
        self.worst = P['grievances']['maximum_severity']
        self.values = {c: [PI[p] for p in P['crew'][c]['values']] for c in NAMED}
        self.leads = {c: P['crew'][c]['leads'] for c in NAMED}
        self.leader = {c: P['cohorts'][c]['leader'] for c in COHORTS}
        self.ballot_values = dict(self.values)
        self.ballot_values.update({c: self.values[self.leader[c]] for c in COHORTS})
        self.blocks = {c: P['crew'][c]['vote_blocks'] for c in NAMED}
        self.blocks.update({c: P['cohorts'][c]['vote_blocks'] for c in COHORTS})
        self.facts = {f['id']: self.compile_fact(f) for f in P['facts']}
        self.gdef = {g['id']: g for g in P['grievances']['definitions']}
        self.th = P['fact_thresholds']
        self.vote = P['vote']
        self.vstep = {int(k): v for k, v in P['vote']['pillar_effect_by_absolute_value'].items()}
        self.g_owner = {int(k): v for k, v in P['vote']['grievance_effect_owner_by_severity'].items()}
        self.g_cohort = {int(k): v for k, v in P['vote']['grievance_effect_led_cohort_by_severity'].items()}
        self.stage_of = []
        for v in range(C['bounds']['max'] + 1):
            self.stage_of.append(next(s for s in C['stages'] if s['from'] <= v <= s['to']))
        self.src = {s['id']: s['delta'] for s in C['sources']}
        self.sink = {s['id']: s for s in C['sinks']}
        self.stance = {s['id']: s for s in E['division_stances']}
        self.total_blocks = sum(c['blocks'] for c in E['share_blocks']['claimants'])
        path = os.path.join(DATA, 'difficulty.json')
        levels = {x['id']: x for x in read('difficulty.json')['levels']} if os.path.exists(path) else {}
        self.kind_margin = levels.get(difficulty, {}).get('undecided_votes') == 'always_captain'
        self.captain_blocks = next(c['blocks'] for c in E['share_blocks']['claimants'] if c['claimant_id'] == 'captain.player')
        self.silence = {int(k): v for k, v in E['concealment']['silence_trust_required'].items()}
        self.comp = E['injury_compensation']['baseline']
        self.sequence = E['injury_compensation']['casualty_sequence']
        self.serious = set(E['injury_compensation']['serious_grades'])
        self.rec = {s['id']: s for s in R['states']}
        self.difficulty, self.ambition_id = difficulty, ambition
        self.diff = U['difficulties'][difficulty]
        self.ambition = next(a for a in U['ambitions'] if a['id'] == ambition)
        self.saves_reserve = any(r['state'] == 'company.reserve' for r in self.ambition['settlement_requires'])
        self.full_threshold = U['victory']['threshold_by_difficulty'][difficulty]
        self.threshold = self.full_threshold * self.ambition['threshold_percent'] // 100
        V = self.V = read('voyage.json')
        sched = V['watch_scheduler']
        self.bag, self.filters = sched['bag'], sched['filter_values']
        self.contact_when_drawn = sched['contact_plan']['contact_percent_when_drawn']
        self.levels = {n: x['levels'] for n, x in V['port']['service_levels'].items() if isinstance(x, dict)}
        self.actions = V['port']['captain_actions']
        self.free_care = next(a for a in V['port']['actions'] if a['id'] == 'port_action.treat_wounded')['free_hands']
        self.commands = {c['id']: c for c in V['captain_commands']['commands']}
        self.leave_effects = next(a for a in V['port']['actions'] if a['id'] == 'port_action.shore_leave')['effects']
        P2 = read('content', 'ports.json')
        self.ports = {x['id']: x['services'] for x in P2['ports']}
        self.crown = set(C['crown_ports'])
        self.hunt_patrol_percent = self.sim['hunt_patrol_test_percent']
        self.exits = {x['key']: x for x in P2['final_exits']}
        self.origin = read('content', 'origin.json')
        self.load_content(V, P2)
        self.combat, self.combat_source = self.load_combat(combat)

    def too_late(self, answer):
        """run.json settlement.closed_answers: petition answers that nothing after the last division can fulfil."""
        return any(answer['id'] in c.get('resolution_ids', ()) or answer['kind'] == c.get('kind') for c in self.U['settlement']['closed_answers'])

    def load_content(self, V, ports):
        """The written events, crew scenes and scheduled contacts. The simulator plays them; it has no stand-in events."""
        self.written, self.scenes, self.meetings, self.chains = {}, {}, {}, {}
        self.word_rules = {r['id']: r for r in V['promise_rules']}
        self.word = next(o for o in self.P['last_actions']['options'] if o['id'] == 'give_your_word')
        for name in self.sim['content_files']:
            part = read('content', name)
            self.written.update((e['id'], e) for e in part.get('events', []))
            self.scenes.update((e['id'], e) for e in part.get('crew_scenes', []))
            self.meetings.update((c['id'], c) for c in part.get('contacts', []))
            self.chains.update((c['id'], c) for c in part.get('chains', []))
            self.word_rules.update((r['id'], r) for r in part.get('promise_rules', []))
        for g in self.P['grievances']['definitions']:          # petitions answered with a promise
            self.word_rules.update((r['promise'], r) for r in g['resolutions'] if r.get('promise'))
        self.draws = [e for e in self.written.values() if e['pool'] in ('standard', 'evergreen', 'chain_opener')]
        self.tier_of = {e['id']: e['tier'] for e in read('combat', 'enemies.json')['enemies']}
        sel = V['event_selector']
        self.quota, self.evergreen, self.odds = sel['family_quota'], sel['evergreen_rule'], sel['percent_multipliers']
        self.weight = sel['weight']['default']
        by_profile = {r['economy_profile']: r for r in ports['regions']}
        self.region = {plan: by_profile[x['economy_profile']] for plan, x in self.U['hunt_plans'].items()}
        self.tag_draw, self.slot2 = V['route_generation']['tag_draw'], V['route_generation']['slots'][1]['draw_percent']
        self.objectives = {o['id']: o for o in V['objectives']['list'] if 'contact_percent' in o and o['id'] in ('lead', 'travel')}
        self.objectives.update(self.U['objectives'])
        self.harrow = sel['harrow_return']['by_flag']
        self.bound_scenes = [e for e in self.scenes.values() if e['type'] == 'arc' and e.get('ports_any')]      # route_generation: a proposal must reach one of these ports while the scene is due
        people = read('content', 'characters.json')['core_crew']
        self.closed_arc = {p['id']: p['arc']['outcomes'][1]['flag'] for p in people}      # a clash that sets this flag ends the arc
        self.speaks_for = read('content', 'system_texts.json')['cohort_petitions']['speaks_for']      # who takes over a grievance
        self.falls = self.P['named_crew_state']
        self.orders = {o['id'][len('aftermath.'):]: o for o in V['aftermath_orders']['orders']}
        self.prize = self.E['prize_disposition']
        self.pages = read('progression.json')['between_runs']['abandoned_run']
        self.prize_options = {o['id']: o for o in self.prize['options']}

    def trust_effect(self, pillars, extra):
        out = {}
        for c in NAMED:
            t = 0
            for p, d in pillars:
                if p in self.values[c]:
                    t += self.steps[min(self.pillar_bounds[1], abs(d))] * (1 if d > 0 else -1)
            t = clamp(t + extra.get(c, 0), -self.fact_cap, self.fact_cap)
            if t:
                out[c] = t
        for c in COHORTS:
            if extra.get(c):
                out[c] = clamp(extra[c], -self.fact_cap, self.fact_cap)
        return list(out.items())

    def compile_fact(self, f):
        pil = [(PI[p], d) for p, d in f['pillars'].items()]
        return {'id': f['id'], 'pillars': pil, 'trust': self.trust_effect(pil, f.get('extra_trust', {})),
                'grievance': f.get('grievance'), 'forces': f.get('forces_challenge', False),
                'benef': f.get('extra_beneficiary_trust', 0)}

    def load_combat(self, mode):
        """Combat is never assumed. Either battles measured by combat_sim.py --export, or the engine itself."""
        T = self.sim['combat_reader']
        tiers = read('voyage.json')['contact_tiers']['combat_tier']
        cond = read('combat', 'conditions.json')
        self.foes_of = {k: v for k, v in tiers.items() if k != 'note'}
        self.chase_value = cond['chase_mode']['prize_value_percent']
        self.runners = collections.defaultdict(list)       # per combat tier: does this ship run from the player?
        for e in read('combat', 'enemies.json')['enemies']:
            self.runners[e['tier']].append(e['chase_plan']['player_role'] == 'pursue')
        self.after = compile_aftermath(cond['aftermath'])
        self.credit = cond['aftermath']['officer_credit']
        self.deck_of = {}
        for name, (lo, hi) in T['deck_stage_by_voyage'].items():
            for v in range(lo, hi + 1):
                self.deck_of[v] = name
        if mode == 'live':
            self.arena = Live(T)
            return T, 'LIVE battles, tools/foundation/combat_sim.py'
        path = os.path.join(DATA, 'combat', 'outcomes.json') if mode == 'auto' else mode
        if not os.path.exists(path):
            raise SystemExit(path + ' is missing. Run: python3 tools/foundation/combat_sim.py --export')
        with open(path, encoding='utf-8') as fh:
            self.arena = Table(json.load(fh), T)
        return T, os.path.relpath(path, ROOT) if path.startswith(ROOT) else path


def hull_table(percent, folder, workers):
    """outcomes.json for ships with another Hull (difficulty.json enemy_hull_percent): the combat tool runs on a scratch copy of its data."""
    source = [os.path.join(DATA, 'combat', x) for x in ('cards.json', 'conditions.json', 'enemies.json')] + [os.path.join(ROOT, 'tools', 'foundation', 'combat_sim.py')]
    mark = hashlib.sha256(b''.join(open(x, 'rb').read() for x in source)).hexdigest()[:10]
    path = os.path.join(folder, 'captains-share-battles-hull%d-%s.json' % (percent, mark))
    if os.path.exists(path):
        return path
    print('measuring battles against ships with %d%% Hull; this takes a few minutes, once' % percent, flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        data, tool = os.path.join(tmp, 'prototypes', 'foundation', 'combat'), os.path.join(tmp, 'tools', 'foundation')
        os.makedirs(data)
        os.makedirs(tool)
        for x in source[:3]:
            shutil.copy(x, data)
        shutil.copy(source[3], tool)
        name = os.path.join(data, 'enemies.json')
        with open(name, encoding='utf-8') as fh:
            ships = json.load(fh)
        for e in ships['enemies']:
            e['stats']['hull'] = ceil_div(e['stats']['hull'] * percent, 100)
        with open(name, 'w', encoding='utf-8') as fh:
            json.dump(ships, fh, ensure_ascii=False)
        subprocess.run([sys.executable, os.path.join(tool, 'combat_sim.py'), '--export', '--games', '320', '--workers', str(workers)], check=True, stdout=subprocess.DEVNULL)
        shutil.move(os.path.join(data, 'outcomes.json'), path)
    return path


def compile_aftermath(section):
    """conditions.json aftermath.rules as (predicate, fact id) pairs. The run never decides by itself what a battle meant."""
    ops = {'equals': lambda a, b: a == b, 'not_equals': lambda a, b: a != b, 'in': lambda a, b: a in b, 'less_than': lambda a, b: a < b,
           'less_than_or_equal': lambda a, b: a <= b, 'greater_than': lambda a, b: a > b, 'greater_than_or_equal': lambda a, b: a >= b}
    out = []
    for r in section['rules']:
        terms = [(t['state'][len('aftermath.'):], ops[t['operator']], t['value']) for t in r['when']]
        out.append((terms, [e['id'] for e in r['effects']]))
    return out


# A combat record: outcome, losses (hull, rigging, crew, readiness, powder; minus = repaired in battle), prize left in percent,
# the enemy's prize weight, flag bits, officer bits, and the record of the same battle had the captain refused to strike.
DARK, HURT, RISK, QUARTER, DRY, BATTLE = 1, 2, 4, 8, 16, 32


class Table:
    """Measured battles. Picks one of the battles that started most like this ship is now, so hull, rigging, crew,
    readiness and powder carry over from fight to fight."""

    def __init__(self, data, reader):
        self.T, self.names, self.weights = reader, data['outcomes'], [e['prize_weight_percent'] for e in data['enemies']]
        self.styles, self.roles = data['styles'], [e['chase_player_role'] for e in data['enemies']]
        self.cells, self.near = {}, {}
        for f in data['fights']:
            self.cells[f['mode'], f['player_role'], f['tier'], f['stakes'], f['deck_stage'], f['policy']] = f['battles']
        self.scale = [reader['distance_per_point'][x] for x in ('hull', 'rigging', 'crew', 'readiness', 'powder')]

    def record(self, r, at):
        more = r[at + 10:at + 19]
        return (self.names[r[at]], r[at + 1], r[at + 2], r[at + 3], r[at + 4], r[at + 5], r[at + 6], self.weights[r[0]], r[at + 7], r[at + 8],
                (self.names[more[0]],) + tuple(more[1:7]) + (self.weights[r[0]], more[7], more[8], None) if more else None)

    def fight(self, ship, mode, role, tier, stakes, stage, policy, style, rng):
        """role: 'pursue' when the enemy is a ship that runs, 'evade' when she hunts, None when either may appear."""
        key = (mode, role, tier, stakes, stage, policy, style) + tuple(ship[:5])      # exact: an entry must not depend on which ship asked first
        got = self.near.get(key)
        if got is None:
            cell = (mode, role if mode == 'chase' else None, tier, stakes, stage, policy)
            rows = self.cells.get(cell)
            if rows is None:
                raise KeyError('outcomes.json has no battles for %s' % (cell,))
            if role is not None and mode == 'battle':
                rows = [r for r in rows if self.roles[r[0]] == role]
            if style is not None and stage != 'start_13':
                rows = [r for r in rows if self.styles[r[1]] == style] or rows
            sc, T = self.scale, self.T
            shy, slack, dry = ship[2] <= T['short_handed_crew'], ship[3] <= T['ragged_readiness'], ship[4] <= T['low_powder']

            def far(r):
                return (sum(abs(r[2 + i] - ship[i]) * sc[i] for i in range(5)) + T['threshold_mismatch'] * (
                    ((r[4] <= T['short_handed_crew']) != shy) + ((r[5] <= T['ragged_readiness']) != slack) + ((r[6] <= T['low_powder']) != dry)))
            most = max(T['neighbours_min'], min(T['neighbours'], len(rows) // T['one_neighbour_per_rows']))
            got = self.near[key] = [self.record(r, 7) for r in sorted(rows, key=far)[:most]]
        return rng.choice(got)


class Live:
    """Plays the real battle with combat_sim.py. About fifty times slower; used to check the table."""

    def __init__(self, reader):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import combat_sim
        self.sim, self.w = combat_sim, combat_sim.world()
        self.decks = {}
        for name, d in read('combat', 'cards.json')['decks'].items():
            if name != 'evasion':
                self.decks.setdefault(d['stage'], []).append(name)

    def fight(self, ship, mode, role, tier, stakes, stage, policy, style, rng):
        decks = [d for d in self.decks[stage] if style is None or stage == 'start_13' or d.startswith(style)]
        foe = rng.choice(self.sim.foes_for(self.w, tier, stakes, role))
        r = self.sim.play(self.w, foe, rng.choice(decks), policy, rng.getrandbits(40), ship, mode == 'chase', weight=self.sim.STAKES[stakes], refuse=True, engaged=mode == 'battle')
        w = self.w.enemies[foe].d['prize_weight_percent']

        def rec(x):
            return x and (x[0],) + x[1:6] + (int(round(100 * x[6])), w, x[12], x[13], rec(x[14]))
        return rec(r)


# ------------------------------------------------------------------- one run
class Run:
    def __init__(self, rules, policy, rng, audit=False, trace=False, memory=None, first_run=False):
        k = self.k = rules
        self.memory, self.first_run = memory or Memory(), first_run
        self.pol, self.rng = k.policies[policy], rng
        self.rand = self.pol['event_mind'] == 'random'
        self.tune = dict(k.tune, **self.pol.get('tune', {}))
        o, d = k.E['opening'], k.diff
        self.hull, self.rigging, self.crew = o['hull'], o['rigging'], o['crew']
        self.readiness, self.powder, self.provisions = o['readiness'], o['powder'], o['provisions']
        self.cash, self.reserve, self.share, self.hoard = o['cash'] + d['opening_cash_delta'], o['reserve'], o['captain_share'], 0
        self.debts = [[o['debt']['amount'], o['debt']['due_port_calls']]]
        self.pil = [k.P['pillars'][p]['start'] for p in PILLARS]
        self.touched = [False] * 4
        self.trust = {c: clamp(k.P['crew'][c]['trust_start'] + d['trust_start_delta'], *k.trust_bounds) for c in NAMED}
        self.trust.update({c: clamp(k.P['cohorts'][c]['trust_start'] + d['trust_start_delta'], *k.trust_bounds) for c in COHORTS})
        self.pressure = clamp(k.C['start'] + d['pressure_start_delta'], 0, k.C['bounds']['max'])
        self.griev, self.promises, self.closing = [], [], False
        self.kept, self.broken = collections.Counter(), collections.Counter()
        self.lots, self.coin, self.capacity_used = [], 0, 0        # [value, tow_fee, units, prize crew]; the prize crew is None for cargo
        self.out, self.dead, self.struck, self.fresh = {}, None, set(), []      # named crew off duty until a Watch; the one who died; who was hit before; wounds of this battle
        self.harbour, self.bound_for, self.style, self.used, self.acts = 'port.nassau', 'port.nassau', None, {}, 0      # port of the present call; deck style; services used in it
        self.claims, self.wounded = [], []                          # [amount, port call at which it is due]; port calls left until each hand is back
        self.evidence, self.sealed, self.hush, self.warn_until, self.warn_call = 0, False, 0, None, 0
        self.challenges, self.last_vote, self.chal, self.term = 0, -99, None, 0
        self.surrenders, self.last_escape, self.dry_voyages, self.recruited = 0, False, 0, False
        self.watch, self.voyage, self.calls, self.rec_uses = 0, 0, 0, collections.Counter()
        self.must_patrol, self.fee_lost, self.last_outcome, self.fought, self.cold = False, False, None, False, 0
        self.flags, self.witness, self.arrested = {}, 0, False
        self.ready_at, self.extra_done, self.starve, self.last_hunger = None, 0, 0, -99
        self.over, self.n, self.minutes = None, collections.Counter(), k.sim['minutes']['origin']
        self.mix, self.objective, self.plan = collections.Counter(), 'hunt', 'balanced'
        self.tokens, self.row = dict(k.bag), []
        self.agenda, self.seen, self.families, self.event_no = [], collections.Counter(), collections.defaultdict(list), 0      # scheduled items; what was shown
        self.heard, self.last_words, self.steps_at, self.leads, self.open_chains = collections.Counter(), {}, {}, [], set()
        self.region, self.tags, self.met, self.pending, self.sail_called, self.lead_tier, self.extra_act = None, set(), False, False, False, None, False
        self.offer = None                                          # the three voyage proposals of the present port call
        self.hunter_due = False
        self.booked, self.proceeds, self.fixed = False, 0, 0      # open account: is a sale or wage booked, and how much; points repaired in this port call
        self.audit, self.log = None, [] if trace else None
        self.w = self.pol.get('weights')
        self.cause, self.blame, self.loss = 'start', collections.Counter(), None      # why trust fell; how the run was lost
        self.style = self.pol.get('deck_style') or self.rng.choice(k.combat['deck_styles'])
        self.prologue()
        self.audit = [] if audit else None
        self.start_accounts = {'company.cash': self.cash, 'company.debt_obligation': -self.debt(), 'captain.personal_share': self.share}

    def prologue(self):
        """content/origin.json: one template by weight, its decisions in order, then the election at Nassau."""
        O = self.k.origin
        T = self.rng.choices(O['templates'], [0 if t['id'] == self.memory.origin else t['weight'] for t in O['templates']])[0]
        if self.first_run:                      # origin.json notes.selection
            T = next(t for t in O['templates'] if t['id'] == 'event.origin_short_count')
        self.origin = T['id']
        self.apply(T['on_start'])
        self.leads = [T['lead']]
        for d in T['decisions'] + [None, O['election']]:
            if d is None:
                self.apply(T['on_complete'])
                continue
            ok = [o for o in d['options'] if self.meets(o['requires'])]
            o = self.rng.choice(ok) if self.rand else max(ok, key=lambda o: self.appeal(o['effects']))
            self.say('%s / %s: %s', T['id'], d['id'], o['id'])
            self.cause = 'origin'
            self.apply(o['effects'])
        self.apply(O['election']['after_effects'])
        self.touched = [False] * 4

    # -- small helpers
    def say(self, msg, *a):
        if self.log is not None:
            self.log.append('V%d W%-2d %s' % (self.voyage, self.watch, msg % a if a else msg))

    def debt(self):
        return sum(x[0] for x in self.debts)

    def stage(self):
        return self.k.stage_of[self.pressure]

    def press(self, d, why=''):
        old = self.pressure
        self.pressure = clamp(old + d, 0, self.k.C['bounds']['max'])
        if self.log is not None and self.pressure != old:
            self.say('pressure %d -> %d (%s)', old, self.pressure, why)

    def j(self, stage, kind, *postings):
        if self.audit is not None:
            self.audit.append((stage, kind, postings))

    def roll(self, pct):
        return self.rng.random() * 100 < pct

    def fortune(self):
        return self.share + self.hoard

    def add(self, attr, d):
        top = self.k.max[attr]
        low = self.k.R['floors']['crew'] if attr == 'crew' else self.k.R['floors']['hull_outside_combat'] if attr == 'hull' else 0
        cur = getattr(self, attr)
        setattr(self, attr, clamp(cur + d, min(low, cur), top))

    # -- the five named crew: politics.json named_crew_state
    def on_duty(self, who):
        return who != self.dead and who not in self.out

    def front(self, officers, out):
        """Who stands where the shot falls. The table keeps neither the order of the signature cards nor the last range:
        with two such cards one is drawn, and the range is read off the outcome."""
        cards = [c for i, c in enumerate(NAMED) if i and officers >> i & 1]      # Mercer is also praised for ordinary cards
        post = self.k.falls['hit']['range_post']['alongside' if out == 'capture' else 'chase' if out in ('player_escape', 'enemy_escape') else 'gun']
        who = self.rng.choice(cards) if len(cards) > 1 else cards[0] if cards else post
        return next((c for c in [who] + self.k.falls['hit']['next_on_duty'] if self.on_duty(c)), None)

    def struck_down(self, who):
        """One of the five is hit: off duty the first time, dead the next, but only one of them ever dies."""
        F = self.k.falls
        self.n['named_hit'] += 1
        dies = who in self.struck and self.dead is None
        self.struck.add(who)
        for g in self.griev:                    # politics.json owner_unavailable: the cohort takes his grievances over
            if g[1] == who:
                g[1] = self.k.speaks_for[who]
        if not dies:
            self.out[who] = self.watch + F['first_hit']['off_duty_watches']
            self.say('%s is badly hurt', who)
            return
        self.dead = who
        self.n['named_dead'] += 1
        self.say('%s DIES', who)
        for p in [p for p in self.promises if p[0] == who]:
            self.promises.remove(p)
            if p[2]:
                p[2][5] = False
        if who in self.leads:
            self.seen['clash'] = self.seen['clash'] or 1
        for cid in [c for c in self.open_chains if who in self.k.chains[c]['key_people']]:
            self.open_chains.discard(cid)
            steps = {x['id'] for x in self.k.chains[cid]['steps']}
            self.agenda = [a for a in self.agenda if a[1] not in steps]
            self.apply(self.k.chains[cid]['if_broken']['effects'])

    def present(self, e):
        """Is everybody on duty without whom this scene or event does not play?"""
        need = [e.get('speaker')] + e.get('others', []) + [p['who'] for p in e.get('participants', []) if p['if_absent'] == 'block']
        return all(self.on_duty(c) for c in need if c in NAMED)

    def total_blocks(self):
        """share_blocks: the dead leave the next account, the hurt stay in it."""
        return self.k.total_blocks - (self.k.blocks[self.dead] if self.dead else 0)

    # -- politics
    def shift(self, pillars, trust):
        lo, hi = self.k.pillar_bounds
        for p, d in pillars:
            self.pil[p] = clamp(self.pil[p] + d, lo, hi)
            self.touched[p] = True
        for c, d in trust:
            self.nudge(c, d)

    def nudge(self, who, d):
        if who in self.k.leads and not self.on_duty(who):      # the trust of a person off duty stands still
            return
        if d < 0:                          # votes this loss puts at risk: a leader pulls the cohort after him
            lead = self.k.leads.get(who)
            self.blame[self.cause] -= d * (self.k.blocks[who] + (self.k.blocks[lead] if lead else 0))
        lo, hi = self.k.trust_bounds
        self.trust[who] = clamp(self.trust[who] + d, lo, hi)

    def fact(self, fid, who=None, alone=True):
        """alone: False for the facts of a battle, whose promises are tested once, after the last of them."""
        f = self.k.facts.get(fid)
        if f is None:                      # a memory of the origin: recorded, moves nothing
            return
        self.cause = fid
        if fid in ECHOES:
            self.flags[ECHOES[fid]] = True
        if fid == self.k.E['concealment']['exposure']['fact']:      # the same whoever writes it: Rooke, the audit, or a crew scene
            self.n['exposed'] += 1
            self.evidence, self.warn_until = 0, None
        self.shift(f['pillars'], f['trust'])
        if who and f['benef']:
            self.nudge(who, f['benef'])
        if self.log is not None:
            self.say('%s', fid)
        if f['grievance']:
            self.grieve(f['grievance'], who)
        if f['forces'] and self.chal:           # challenge.forced_rule: the challenge that is already running becomes the forced one
            self.chal[1] = True
        elif f['forces'] and self.votes_left() > 0:
            self.chal = [self.watch + self.k.P['challenge']['warning_watches'], True]
            self.warned()
        self.n['facts'] += 1
        if alone:
            self.words_tested([fid])

    def words_tested(self, facts):
        """voyage.json promise_rules and promise_resolution: some promises are kept or broken by a fact, and what breaks one is asked first."""
        for p in list(self.promises):
            broken = any(f in self.k.word_rules.get(p[3], {}).get('broken_by_facts', []) for f in facts)
            if p in self.promises and (broken or any(f in self.keepers(p) for f in facts)):
                self.answer_promise(p, not broken)

    def keepers(self, p):
        """The facts that keep this promise. In the tutorial run the soft ship of voyage 1 keeps one more."""
        rule = self.k.word_rules.get(p[3], {})
        return rule.get('kept_by_facts', []) + (rule.get('kept_by_facts_first_run', []) if self.first_run else [])

    def grieve(self, gid, owner=None, severity=None):
        g = self.k.gdef[gid]
        own = g['owner'] if g['owner'].startswith('crew.') else (owner or 'crew.mercer')
        if own in self.k.speaks_for and not self.on_duty(own):
            own = self.k.speaks_for[own]
        for x in self.griev:
            if x[0] == gid and x[1] == own:
                x[2] = min(self.k.worst, max(x[2] + self.k.P['grievances']['repeat']['severity_step'], severity or 0))
                x[4] = self.watch
                return
        # [definition, owner, severity, deadline watch, last cause watch, frozen by a promise, highest severity already heard, severity that falls if the next share is waived]
        self.griev.append([gid, own, severity or g['severity'], self.watch + g['deadline_watches'], self.watch, False, 0, 0])
        self.n['grievances'] += 1

    def ease(self, gid, delta=None):
        for x in list(self.griev):
            if x[0] == gid:
                if delta is None or x[2] + delta <= 0:
                    self.griev.remove(x)
                else:
                    x[2] += delta

    def votes_left(self):
        """Two formal challenges per term of the Articles; a run normally ends inside the first term."""
        ch = self.k.P['challenge']
        term = max(0, self.voyage - 1) // ch['term_voyages']
        if term != self.term:
            self.term, self.challenges = term, 0
        return ch['maximum_per_term'] - self.challenges

    def challenger(self):
        ch = self.k.P['challenge']
        if self.on_duty('crew.shaw') and self.trust['crew.shaw'] < ch['shaw_stands_unless_trust_at_least']:
            return 'crew.shaw'
        order = [c for c in ch['challenger_order'] if self.on_duty(c)]
        if not order:                       # no_named_challenger: one hand of the largest cohort that is against the captain
            low = self.k.vote['definite_challenger_at_most']
            rows = [x for x in self.ballots(None)]
            return max([x for x in rows if x[2] <= low] or [min(rows, key=lambda x: x[2])], key=lambda x: x[1])[0]
        return min(order, key=lambda c: (self.trust[c], order.index(c)))

    def ballots(self, rival):
        k, V = self.k, self.k.vote
        out = []
        hist = k.P['promises']['history_score']
        for v in [c for c in NAMED if self.on_duty(c)] + COHORTS:
            blocks = k.blocks[v]
            cohort = v in k.leader
            if cohort:
                blocks = max(1, ceil_div(blocks * self.crew, k.max['crew']))
            if v == rival:
                out.append([v, blocks, -99])
                continue
            s = self.trust[v]
            for p in k.ballot_values[v]:
                x = self.pil[p]
                s += k.vstep[abs(x)] * (1 if x > 0 else -1)
            if v == 'crew.baptiste' and self.pil[2] >= V['baptiste_high_courage']['at_least']:
                s += V['baptiste_high_courage']['effect']
            g = 0
            lead = k.leader[v] if cohort else v
            for x in self.griev:
                if x[1] == v:
                    g += k.g_owner[x[2]]
                elif x[1] == lead:
                    g += k.g_cohort[x[2]]
            s += max(V['grievance_effect_minimum'], g)
            h = min(hist['kept_max'], hist['kept'] * self.kept[lead]) + max(hist['broken_max'], hist['broken'] * self.broken[lead])
            s += int(h / 2) if cohort else h
            out.append([v, blocks, s])
        return out

    def count(self, ballots):
        V = self.k.vote
        yes = no = mid = 0
        for _, b, s in ballots:
            if s >= V['definite_captain_at_least']:
                yes += b
            elif s <= V['definite_challenger_at_most']:
                no += b
            else:
                mid += b
        return yes, no, mid

    def win_chance(self, ballots):
        """Exact chance that the captain keeps at least half of the blocks."""
        V = self.k.vote
        total = sum(b for _, b, _ in ballots)
        dist = {0: 1.0}
        for _, b, s in ballots:
            if s >= V['definite_captain_at_least']:
                p = 1.0
            elif s <= V['definite_challenger_at_most']:
                p = 0.0
            else:
                p = sum(1 for m in V['margin_values'] if s + m >= V['marginal_captain_final_at_least']) / len(V['margin_values'])
            new = collections.defaultdict(float)
            for have, q in dist.items():
                if p < 1:
                    new[have] += q * (1 - p)
                if p > 0:
                    new[have + b] += q * p
            dist = new
        return sum(q for have, q in dist.items() if (total - have) * 2 <= total)

    def rival_can_count(self):
        ch = self.k.P['challenge']
        yes, no, mid = self.count(self.ballots(self.challenger()))
        total = yes + no + mid
        return (no + mid) * 2 > total and no * 100 >= ch['definite_share_needed_percent'] * total

    def warned(self):
        self.n['warnings'] += 1
        if self.voyage <= self.k.U['acceptance']['R10_by_voyage']:
            self.n['warned_early'] = 1

    def stands_down(self):
        """challenge.stand_down: asked at the end of every Watch, at departure (leave) and once more when the vote is due."""
        if self.chal and not self.chal[1] and not self.rival_can_count():
            self.chal = None
            self.n['stood_down'] += 1
            self.say('the rival stands down')

    def watch_politics(self):
        ch = self.k.P['challenge']
        if self.chal:
            self.stands_down()
            return
        if self.votes_left() <= 0 or self.watch < ch['first_possible_watch']:
            return
        if self.watch - self.last_vote < ch['cooldown_watches']:
            return
        if any(g[2] >= ch['cause_severity_at_least'] for g in self.griev) and self.rival_can_count():
            self.chal = [self.watch + ch['warning_watches'], False]
            self.warned()
            self.say('a rival is counting heads')

    def hold_vote(self):
        """Last actions, then the ballot. Sets self.over when the captain loses."""
        k = self.k
        rival = self.challenger()
        bal = self.ballots(rival)
        if self.log is not None:
            self.say('VOTE against %s: %s grievances %s', rival, [(v.split('.')[1], b, s) for v, b, s in bal], [(g[0][11:], g[2]) for g in self.griev])
        bal = self.do_last_actions(rival, bal)
        V = k.vote
        captain = against = 0
        for v, b, s in bal:
            if s >= V['definite_captain_at_least'] or k.kind_margin and s > V['definite_challenger_at_most']:
                ok = True
            elif s <= V['definite_challenger_at_most']:
                ok = False
            else:
                ok = s + self.rng.choice(V['margin_values']) >= V['marginal_captain_final_at_least']
            captain += b if ok else 0
            against += 0 if ok else b
        self.challenges += 1
        self.last_vote = self.watch
        self.chal = None
        self.n['votes'] += 1
        self.minutes += k.sim['minutes']['vote']
        self.say('vote %d for, %d against', captain, against)
        if against > captain:
            self.over = 'deposed_by_vote'
            top = max(self.griev, key=lambda g: (g[2], g[4]), default=['none'])[0]
            self.loss = ('last count of the final voyage' if self.objective == 'final' else 'forced by a second surrender' if top == 'grievance.unfit_captain' else 'challenge', top)
            return
        self.fact(k.P['challenge']['after_win']['fact'])
        for g in self.griev:
            if g[0] == 'grievance.unfit_captain':
                g[2] = min(g[2], k.P['challenge']['after_win']['unfit_captain_severity'])
        if self.flags.pop('mess_bought', None) and self.trust['crew.rooke'] < 0:
            d = self.last_option('buy_a_mess')['exposed_fairness']
            self.shift([(0, d)], k.trust_effect([(0, d)], {}))

    def last_option(self, oid):
        return next(o for o in self.k.P['last_actions']['options'] if o['id'] == oid)

    def do_last_actions(self, rival, bal):
        k, L = self.k, self.k.P['last_actions']
        mode = self.pol['last_actions']
        if mode is False:
            return bal
        used = set()
        for _ in range(L['allowed']):
            if mode is None and not self.roll(self.tune['random_last_action_percent']):
                break
            options = []
            top = max(range(4), key=lambda i: self.pil[i])
            o = self.last_option('stand_on_the_record')
            if 'record' not in used and self.pil[top] >= o['requires']['any_pillar_at_least']:
                options.append(('record', [[v, b, s + (o['score'] if top in k.ballot_values[v] else 0)] for v, b, s in bal], None))
            o = self.last_option('settle_a_grievance')
            if 'settle' not in used:
                for g in self.griev:
                    if g[0] != 'grievance.unfit_captain' and self.share >= o['share_per_severity'] * g[2]:
                        saved, self.griev = self.griev, [x for x in self.griev if x is not g]
                        fresh = {v: s for v, b, s in self.ballots(rival)}
                        self.griev = saved
                        base = {v: s for v, b, s in self.ballots(rival)}
                        options.append(('settle', [[v, b, s + fresh[v] - base[v]] for v, b, s in bal], g))
            o = self.last_option('give_your_word')
            if 'word' not in used and len(self.promises) < o['requires']['open_promises_below']:
                for c in NAMED:
                    if c != rival and self.on_duty(c) and not any(p[0] == c for p in self.promises):
                        options.append(('word', [[v, b, s + (o['score'] if v == c else 0)] for v, b, s in bal], c))
            o = self.last_option('open_the_books')
            if 'books' not in used and self.evidence == 0 and self.on_duty('crew.rooke'):
                lo, hi = k.vote['definite_challenger_at_most'], k.vote['definite_captain_at_least']
                options.append(('books', [[v, b, s + (o['score'] if lo < s < hi else 0)] for v, b, s in bal], None))
            o = self.last_option('buy_a_mess')
            if 'buy' not in used and self.share >= o['share_cost']:
                for c in COHORTS:
                    options.append(('buy', [[v, b, s + (o['score'] if v == c else 0)] for v, b, s in bal], c))
            if not options:
                break
            if mode is None:
                pick = self.rng.choice(options)
            else:
                now = self.win_chance(bal)
                pick = max(options, key=lambda x: self.win_chance(x[1]))
                if self.win_chance(pick[1]) <= now + 1e-9:
                    break
            kind, bal, arg = pick
            used.add(kind)
            self.n['last_' + kind] += 1
            if kind == 'settle':
                self.spend_share(self.last_option('settle_a_grievance')['share_per_severity'] * arg[2], 'crew.distributed_shares')
                self.griev.remove(arg)
            elif kind == 'word':
                self.promise(arg, k.word['due_watches'], k.word['promise'])
            elif kind == 'buy':
                self.spend_share(self.last_option('buy_a_mess')['share_cost'], 'crew.distributed_shares')
                self.flags['mess_bought'] = True
        return bal

    def promise(self, who, due=None, pid=None):
        p = self.k.P['promises']
        self.promises.append([who, self.watch + (due or p['default_due_watches']), None, pid])
        self.nudge(who, p['trust_on_making'])
        self.n['promises'] += 1

    def answer_promise(self, p, kept):
        self.promises.remove(p)
        if p[3] == 'promise.first_chase':
            self.n['first_word_kept' if kept else 'first_word_broken'] += 1
        if kept:
            self.kept[p[0]] += 1
            self.fact('fact.promise_kept', p[0])
            if p[2] in self.griev:
                self.griev.remove(p[2])
        else:
            self.broken[p[0]] += 1
            self.n['promises_broken'] += 1
            if p[2]:
                p[2][5] = False
            self.fact('fact.promise_broken', p[0])

    def spend_share(self, amount, to):
        """Personal money: the hoard is used first, then the lawful share."""
        a = min(self.hoard, amount)
        b = min(self.share, amount - a)
        self.hoard -= a
        self.share -= b
        if a + b:
            self.j('fees_and_debts', 'personal_spend', ('captain.concealed_hoard', -a), ('captain.personal_share', -b), (to, a + b))
        return a + b

    def may_spend(self, amount):
        """run.json settlement.share_floor: after the audit only what stands above the threshold."""
        return self.share >= amount and (not self.closing or self.fortune() - amount >= self.k.threshold)

    def resolve_grievance(self, g):
        """Best answer to one grievance. Returns True when something was done. A captain who never pays takes only the free ones."""
        d, free = self.k.gdef[g[0]], self.pol['pay_grievances'] is False
        own_money = self.rand or g[2] >= self.tune['own_money_from_severity'] or self.rival_can_count()
        for r in d['resolutions']:
            kind = r['kind']
            if self.closing and self.k.too_late(r):
                continue
            if free and (kind in ('pay_company', 'pay_share', 'restitution') or r.get('share_cost')):
                continue
            if kind == 'pay_company' and self.cash >= r['cash_cost']:
                self.cash -= r['cash_cost']
                self.j('fees_and_debts', 'expense', ('company.cash', -r['cash_cost']), ('external.port_fees', r['cash_cost']))
                self.griev.remove(g)
                return True
            if kind == 'pay_share' and own_money and self.may_spend(r['share_cost']):
                self.spend_share(r['share_cost'], 'crew.distributed_shares')
                self.griev.remove(g)
                return True
            if kind == 'restitution' and self.hoard:
                back = self.hoard
                self.hoard = 0
                self.cash += back
                self.j('fees_and_debts', 'restitution', ('captain.concealed_hoard', -back), ('company.cash', back))
                g[2] += r['severity_delta']
                g[7] = 0 if self.closing else next((x['severity_delta_at_division'] for x in d['resolutions'] if 'severity_delta_at_division' in x), 0)      # he also says that he will waive his next share
                if g[2] <= 0:
                    self.griev.remove(g)
                return True
            if kind == 'concede':
                if r.get('share_cost') and not (own_money and self.may_spend(r['share_cost'])):
                    continue
                if r.get('share_cost'):
                    self.spend_share(r['share_cost'], 'crew.distributed_shares')
                g[2] += r['severity_delta']
                if g[2] <= 0:
                    self.griev.remove(g)
                return True
            if kind == 'promise' and (self.rand or self.flags.get('flag.lead_known') or not self.pol.get('careful_word')) and not g[5] and len(self.promises) < self.k.P['promises']['maximum_open'] and not any(p[0] == g[1] for p in self.promises):
                self.promises.append([g[1], self.watch + r['due_watches'], g, r['promise']])
                g[5] = True
                self.n['promises'] += 1
                return True
        return False

    def crew_scene(self, place='sea'):
        k = self.k
        self.n['crew_scenes'] += 1
        self.minutes += k.sim['minutes']['crew_scene']
        if self.chal and self.watch >= self.chal[0]:
            self.stands_down()
        if self.chal and self.watch >= self.chal[0]:
            self.hold_vote()
            return
        pay = self.pol['pay_grievances']
        if pay is None:
            pay = self.roll(self.tune['random_pay_percent'])
        due = self.petitions()
        if due:
            self.hear(due[0], pay)
            return
        self.play_scene(self.pick_scene(place))

    def hear(self, g, pay):
        """RespondToPetition: an answer, a deed that is owed, or a refusal."""
        k = self.k
        g[6] = g[2]
        if (pay or not self.rand) and self.resolve_grievance(g):
            self.say('petition answered: %s', g[0])
        elif any(r['kind'] == 'act' and not (self.closing and k.too_late(r)) for r in k.gdef[g[0]]['resolutions']) and (not self.rand or self.roll(self.tune['random_pay_percent'])):
            self.say('petition: a deed is owed for %s', g[0])
        else:
            no, self.cause = k.P['grievances']['petition_refused'], 'petition refused: ' + g[0]
            g[2] = min(k.worst, g[2] + no['severity_step'])
            self.nudge(g[1], no['owner_trust'])
            self.say('petition refused: %s now %d', g[0], g[2])

    def fits(self, e, place):
        """May this scene stand here at all? Place, its list of ports, and step 3 of a lead, which waits for the clash."""
        if e['place'] not in ('any', place) or e.get('ports_any') and self.harbour not in e['ports_any'] or not self.present(e):
            return False
        third = e['type'] == 'arc' and e['arc_step'] == 3 and e['speaker'] in self.leads
        return not third or bool(self.seen['clash'])

    def last_arcs(self):
        """characters.json arc_closing: at SettleAccounts the clash is cancelled and a lead whose step 2 is done plays step 3."""
        self.seen['clash'] = self.seen['clash'] or 1
        for who in self.leads:
            for e in self.k.scenes.values():
                if e['type'] == 'arc' and e['speaker'] == who and e['arc_step'] == 3 and not self.seen[e['id']] and self.open_arc(e) and self.meets(e['eligible']):
                    self.n['crew_scenes'] += 1
                    self.minutes += self.k.sim['minutes']['crew_scene']
                    if self.present(e):
                        self.play_scene(e)

    def open_arc(self, e):
        """False when a clash has already given this arc its second outcome."""
        return e['type'] != 'arc' or not self.flags.get(self.k.closed_arc[e['speaker']])

    def pick_scene(self, place, who=None):
        """voyage.json crew_scene_selector: due work, the clash, the arcs of the two leads, first steps of the others, ordinary scenes."""
        k = self.k
        now = lambda e: self.fits(e, place) and self.open_arc(e) and not self.seen[e['id']] and self.meets(e['eligible'])
        self.agenda = [a for a in self.agenda if a[0] != 'crew_scene' or a[3] > self.watch or self.present(k.scenes[a[1]])]      # dropped after its latest Watch
        for a in self.agenda:
            if a[0] == 'crew_scene' and a[2] <= self.watch and who is None and self.fits(k.scenes[a[1]], place):
                self.agenda.remove(a)
                if now(k.scenes[a[1]]):
                    return k.scenes[a[1]]
        free = [e for e in k.scenes.values() if now(e) and who in (None, e['speaker'])]
        if place == 'final':
            free = [e for e in free if e['type'] == 'final']
            return min(free, key=lambda e: (self.trust[e['speaker']], NAMED.index(e['speaker'])), default=None)
        step = lambda e: e['type'] == 'arc' and (place == 'port' or self.watch - self.steps_at.get(e['speaker'], -9) >= 2)
        done = [self.flags.get('flag.arc_%s_2' % c[5:]) for c in self.leads]
        if len(self.leads) == 2 and all(done) and not self.seen['clash']:
            for e in free:
                if e['type'] == 'clash' and {e['speaker']} | set(e['others']) >= set(self.leads):
                    return e
        turn = lambda e: (self.heard[e['speaker']], self.last_words.get(e['speaker'], -9), NAMED.index(e['speaker']))
        for part in ([e for e in free if step(e) and e['speaker'] in self.leads], [e for e in free if step(e) and e['arc_step'] == 1 and e['id'] not in self.memory.last]):
            if part:
                return min(part, key=turn)
        part = [e for e in free if e['type'] == 'ordinary']
        if part:                                # one person by turn; of that person's scenes those this profile never saw come first, then by weight
            who = min(part, key=turn)['speaker']
            part = [e for e in part if e['speaker'] == who]
            part = [e for e in part if e['id'] not in self.memory.ever] or part
            return self.rng.choices(part, [e.get('weight', k.V['crew_scene_selector']['scene_weight_default']) for e in part])[0]
        return None

    def play_scene(self, e):
        if e is None:
            return
        who, self.cause = e['speaker'], e['id']
        self.seen[e['id']] += 1
        self.seen['clash'] += e['type'] == 'clash'
        self.heard[who] += 1
        self.last_words[who] = self.watch
        o = self.choose(e['options'], e)
        self.say('%s: %s', e['id'], o['id'])
        self.effect_of(o, e.get('chain'))
        if e['type'] == 'arc':
            self.flags['flag.arc_%s_%d' % (who[5:], e['arc_step'])] = True
            self.steps_at[who] = self.watch

    def choose(self, options, e):
        """One open option: the bot's liking, or a random one. A risk is weighed at its shown percent."""
        gone = {p['role'] for p in e.get('participants', []) if p['if_absent'] == 'drop' and p['who'] in NAMED and not self.on_duty(p['who'])}
        ok = [o for o in options if self.meets(o['requires']) and o.get('needs_role') not in gone]
        if self.closing:                        # settlement.share_floor; every scene keeps an option without a requirement
            cost = lambda o: -sum(e['delta'] for e in o['effects'] if e['op'] == 'resource' and e['target'] == 'captain.share' and e['delta'] < 0)
            ok = [o for o in ok if not cost(o) or self.may_spend(cost(o))]
        if self.rand:
            return self.rng.choice(ok)
        return max(ok, key=lambda o: self.appeal(o['effects']) + (o['risk']['percent'] * self.appeal(o['risk']['effects']) / 100.0 if 'risk' in o else 0))

    def effect_of(self, o, chain=None):
        self.apply(o['effects'])
        self.n['dead'] += o.get('deaths', 0)
        if 'risk' in o and self.roll(o['risk']['percent']):
            self.apply(o['risk']['effects'])
            self.n['dead'] += o['risk'].get('deaths', 0)
        if chain and o.get('ends_chain'):
            self.open_chains.discard(chain)

    def meet(self):
        """port_action.meet_officer: one more scene, with the person the captain picks."""
        self.n['crew_scenes'] += 1
        self.minutes += self.k.sim['minutes']['crew_scene']
        self.play_scene(self.pick_scene('port', self.confidant()))

    def confidant(self):
        """Whom to spend a private word on."""
        k, tk = self.k, self.tune['talk_choice']
        if self.pol.get('confidant'):
            return self.pol['confidant']
        here = [c for c in NAMED if self.on_duty(c)] or NAMED
        if self.rand:
            return self.rng.choice(here)
        return min(here, key=lambda c: (self.trust[c] - tk['per_block'] * k.blocks[c] - (tk['leader_bonus'] if k.leads[c] else 0) * (self.trust[c] < tk['leader_bonus_below_trust']), NAMED.index(c)))

    def pay_rooke(self):
        """economy.json concealment.warning: a system screen with two buttons. It takes no Watch and no crew scene."""
        h = self.k.E['concealment']['hush_money']
        price = h['price_per_evidence'] * self.evidence
        willing = not self.rand or self.roll(self.tune['random_pay_percent'])
        if willing and self.hush < h['maximum_payments_per_run'] and self.fortune() >= price:
            self.spend_share(price, 'crew.distributed_shares')
            self.nudge('crew.rooke', h['trust_with_rooke'])
            self.hush += 1
            self.sealed, self.warn_until = True, None
            self.say('Rooke takes %d and stays quiet', price)
            return True
        return False

    def audit_need(self):
        """Trust the settlement audit asks of Rooke. The number is on the screen before the account is closed."""
        c = self.k.E['concealment']
        return 99 if self.evidence >= c['evidence_that_always_speaks'] else self.k.silence[self.evidence] + c['settlement_audit_extra_trust']

    def audit_fails(self):
        return bool(self.evidence) and (self.dead == 'crew.rooke' or self.trust['crew.rooke'] < self.audit_need())

    def silence_check(self):
        """Rooke's visible silence rule. A failed check first warns, then exposes. The settlement audit, which exposes at once, is in settle()."""
        k = self.k.E['concealment']
        holder = 'crew.mercer' if self.dead == 'crew.rooke' else 'crew.rooke'      # the books pass to Mercer, who finds everything
        if not self.evidence or self.sealed and holder == 'crew.rooke' or not self.on_duty(holder):
            return
        if holder == 'crew.mercer':
            self.expose()
            return
        need = 99 if self.evidence >= k['evidence_that_always_speaks'] else self.k.silence[self.evidence]
        if self.trust['crew.rooke'] >= need:
            self.warn_until = None
            return
        if self.warn_until is None:
            self.warn_until, self.warn_call = self.watch + k['warning']['grace_watches'], self.calls
            self.say('Rooke names his price')
            self.pay_rooke()
            return
        if not self.rand and self.pay_rooke():      # the button stays open until the grace ends
            return
        if self.watch >= self.warn_until and self.calls > self.warn_call:      # three Watches or the next port arrival, whichever is later
            self.expose()

    def expose(self):
        self.fact(self.k.E['concealment']['exposure']['fact'])

    # -- time
    def tick(self):
        """Steps 1-4 of the Watch order: time, stores, conditions."""
        k = self.k
        self.watch += 1
        self.n['watches'] += 1
        if self.warn_until is not None and not self.on_duty('crew.rooke'):
            self.warn_until += 1                # the grace stands still while the holder of the books is off duty
        for who in [c for c, last in self.out.items() if self.watch > last]:
            del self.out[who]
            self.say('%s is back on duty', who)
        use = ceil_div(self.crew, k.E['consumption']['crew_per_provision'])
        self.provisions = max(0, self.provisions - use)
        if self.provisions == 0:
            self.starve += 1
            for x in k.rec['recovery.starving']['while_open']:
                if self.starve % x['every_watches'] == 0 or (x['op'] == 'fact' and self.watch - self.last_hunger >= x['every_watches']):
                    if x['op'] == 'fact':
                        self.last_hunger = self.watch
                        self.fact(x['id'])
                    elif x['op'] == 'resource':
                        self.add(SHIP[x['target']], x['delta'])
        else:
            self.starve = 0
            if self.provisions < use and not self.flags.get('short_' + str(self.voyage)):
                self.flags['short_' + str(self.voyage)] = True
                self.fact('fact.short_rations')
        G = k.P['grievances']
        for g in list(self.griev):
            if g[5]:
                continue
            if g[2] <= G['decay']['max_severity'] and self.watch - g[4] >= G['decay']['every_watches']:
                g[2] -= G['decay']['step']
                g[4] = self.watch
                if g[2] <= 0:
                    self.griev.remove(g)
                    continue
            if self.watch >= g[3]:
                self.cause = 'late answer: ' + g[0]
                g[2] = min(k.worst, g[2] + G['escalation']['severity_step'])
                g[3] = self.watch + G['escalation']['next_deadline_watches']
                self.nudge(g[1], G['escalation']['owner_trust'])
        self.check_acts()
        for p in list(self.promises):
            if self.watch >= p[1] and p in self.promises:
                self.answer_promise(p, False)
        if self.watch % k.P['cohort_drift']['every_watches'] == 0:
            self.drift()

    def close_promises(self):
        """run.json settlement.promise_rule: at SettleAccounts every open promise is paid from the captain's share, or refused."""
        price = self.k.U['settlement']['promise_price']
        for p in list(self.promises):
            if self.may_spend(price) and (self.roll(self.tune['random_pay_percent']) if self.rand else self.pol.get('keeps_word')):
                self.spend_share(price, 'crew.distributed_shares')
                self.n['words_bought'] += 1
                self.answer_promise(p, True)
            else:
                self.answer_promise(p, False)

    def promises_by_state(self):
        """kept_when of a promise rule, tested at the end of every Watch and port call."""
        for p in list(self.promises):
            rule = self.k.word_rules.get(p[3])
            if rule and rule.get('kept_when') and self.meets(rule['kept_when']):
                self.answer_promise(p, True)

    def drift(self):
        t, step = self.trust, self.k.P['cohort_drift']['step']
        for c in COHORTS:
            goal = t[self.k.leader[c]]
            if c == 'cohort.deckhands' and (self.wounded or self.recruited) and self.dead not in ('crew.mercer', 'crew.baptiste'):
                goal = (t['crew.mercer'] + t['crew.baptiste']) // 2
            elif c == 'cohort.deckhands' and (self.wounded or self.recruited) and self.dead == 'crew.mercer':
                goal = t['crew.baptiste']
            elif self.k.leader[c] == self.dead:
                goal = 0
            t[c] += clamp(goal - t[c], -step, step)

    def check_acts(self):
        if self.griev:
            lim = self.k.max
            if self.provisions >= self.k.gdef['grievance.empty_stores']['resolved_by']['provisions_at_least']:
                self.ease('grievance.empty_stores')
            part = self.k.gdef['grievance.neglected_ship']['resolved_by']['hull_and_rigging_percent_at_least']
            if self.hull * 100 >= part * lim['hull'] and self.rigging * 100 >= part * lim['rigging']:
                self.ease('grievance.neglected_ship')
            if not self.matured():
                self.ease('grievance.unpaid_wounds')

    # -- effects and events
    def apply(self, effects):
        pil, extra = [], {}
        for e in effects:
            op = e['op']
            if op == 'resource':
                t, d = e['target'], e['delta']
                if t in SHIP:
                    self.add(SHIP[t], d)
                elif t == 'company.cash':
                    if d < 0:
                        d = -min(self.cash, -d)
                        self.j('fees_and_debts', 'expense', ('company.cash', d), ('external.port_fees', -d))
                    else:
                        self.j('gross_source', 'source', ('company.cash', d), ('external.prize_origin', -d))
                    self.cash += d
                elif t == 'company.debt':
                    if d > 0:
                        d = min(d, max(0, self.k.E['loans']['maximum_total_debt'] - self.debt()))
                        self.debts.append([d, self.k.E['loans']['due_port_calls']])
                        self.j('fees_and_debts', 'debt_create', ('company.debt_obligation', -d), ('external.creditor', d))
                    else:
                        self.forgive(-d)
                elif t == 'captain.share':
                    if d < 0:
                        self.spend_share(-d, 'external.creditor')
                    else:
                        self.share += d
                        self.j('fees_and_debts', 'personal_gain', ('captain.personal_share', d), ('external.creditor', -d))
                elif t == 'company.reserve':
                    d = max(d, -self.reserve)
                    self.reserve += d
                    if d < 0:
                        self.j('close_settlement', 'transfer', ('company.common_reserve', d), ('company.cash', -d))
                        self.j('fees_and_debts', 'expense', ('company.cash', d), ('external.port_fees', -d))
                    else:
                        self.j('gross_source', 'source', ('company.cash', d), ('external.prize_origin', -d))
                        self.j('mandatory_reserve', 'reserve', ('company.cash', -d), ('company.common_reserve', d))
                else:
                    raise ValueError(t)
            elif op == 'pillar':
                pil.append((PI[e['pillar']], e['delta']))
            elif op == 'trust':
                extra[e['who']] = extra.get(e['who'], 0) + e['delta']
            elif op == 'pressure':
                self.press(e['delta'], 'event')
            elif op == 'fact':
                self.fact(e['id'])
            elif op == 'cargo':
                self.stow(e['units'], e['value'], 0)
            elif op == 'injury':
                self.hurt(e['count'], e['grade'])
            elif op == 'flag':
                self.flags[e['id']] = e['value']
            elif op == 'grievance':
                self.grieve(e['definition'], e['owner'], e['severity'])
            elif op == 'promise':
                if len(self.promises) < self.k.P['promises']['maximum_open'] and not any(p[0] == e['to'] for p in self.promises):
                    self.promise(e['to'], e['due_watches'], e['id'])
            elif op == 'resolve_promise':
                for p in [p for p in self.promises if p[3] == e['id']]:
                    self.answer_promise(p, e['result'] == 'kept')
            elif op == 'resolve_grievance':
                self.ease(e['definition'])
            elif op == 'schedule':
                due = self.watch + e['after_watches']
                self.agenda.append((e['kind'], e['id'], due, due + self.k.V['watch_scheduler']['schedule_window_watches']))
            elif op != 'card':             # single cards are not modelled: outcomes.json knows deck stages only
                raise ValueError('no rule for effect ' + op)
        if pil or extra:
            self.shift(pil, self.k.trust_effect(pil, extra))

    def forgive(self, amount):
        paid = 0
        for d in self.debts:
            x = min(d[0], amount - paid)
            d[0] -= x
            paid += x
        self.debts = [d for d in self.debts if d[0]]
        if paid:
            self.j('fees_and_debts', 'debt_repay', ('company.debt_obligation', paid), ('external.creditor', -paid))

    def appeal(self, effects):
        """How much this bot likes a list of effects."""
        w, tot = self.w, 0.0
        urgent = self.tune['urgent_need_multiplier']
        for e in effects:
            op = e['op']
            if op == 'resource':
                t, d = e['target'], e['delta']
                if t in SHIP:
                    a = SHIP[t]
                    tot += w[a] * d * (1 + urgent * (getattr(self, a) * 2 < self.k.max[a]))
                elif t == 'company.debt':
                    tot -= w['money'] * d
                else:
                    tot += w['money'] * d
            elif op == 'pillar':
                x = self.pil[PI[e['pillar']]]
                tot += w[e['pillar']] * e['delta'] * (1 + urgent * (x < 0))
            elif op == 'trust':
                tot += w['trust'] * e['delta'] * (1 + urgent * (self.trust[e['who']] < 0))
            elif op == 'pressure':
                tot += w['pressure'] * e['delta'] * (self.tune['pressure_dread_base'] + self.pressure / self.k.C['bounds']['max'])
            elif op == 'cargo':
                tot += w['money'] * e['value']
            elif op == 'injury':
                tot += w['injury'] * e['count']
            elif op == 'promise':
                tot += w['trust'] * self.tune['promise_appeal']
            elif op == 'grievance':
                tot -= w['trust'] * e['severity']
            elif op == 'fact' and e['id'] in self.k.facts:
                f = self.k.facts[e['id']]
                tot += sum(w[PILLARS[p]] * d for p, d in f['pillars']) + sum(w['trust'] * d for _, d in f['trust']) * self.tune['fact_trust_weight']
        return tot

    def pick_event(self):
        """voyage.json event_selector, steps 1-8: due items first, then a weighted draw, then the fallbacks."""
        k, Q = self.k, self.k.quota
        for a in sorted((a for a in self.agenda if a[0] == 'event' and a[2] <= self.watch), key=lambda a: a[3]):
            self.agenda.remove(a)
            if self.meets(k.written[a[1]]['eligible']) and self.present(k.written[a[1]]):
                return k.written[a[1]]

        def ready(e):
            v, ever = e.get('voyages'), e['pool'] == 'evergreen'
            if self.seen[e['id']] >= (k.evergreen['run_cap'] if ever else 1) or v and not v['min'] <= self.voyage <= v['max']:
                return False
            if ever and self.seen[e['id']] and self.watch - self.last_words[e['id']] < k.evergreen['cooldown_watches']:
                return False
            if e['pool'] == 'chain_opener' and (len(self.open_chains) >= k.V['chains']['active_at_once_max'] or self.voyage > k.chains[e['chain']]['last_opening_voyage']):
                return False
            if e.get('ports_any') and self.bound_for not in e['ports_any'] or not self.present(e):
                return False
            return (not e.get('region_any') or self.region in e['region_any']) and (not e.get('tags_any') or self.tags & set(e['tags_any'])) and self.meets(e['eligible'])

        def fresh(e):
            past = self.families[e['family']]
            return len(past) < Q['max_per_run'] and (not past or self.event_no - past[-1] > Q['min_events_between_same_family'])
        pool = [e for e in k.draws if ready(e)]
        if self.objective == 'salvage' and not self.flags.get(('dug', self.voyage)):
            self.flags['dug', self.voyage] = True
            pool = [e for e in pool if e['family'] == 'coast_wreck'] or pool
        pool = [e for e in pool if fresh(e)] or [e for e in pool if e['pool'] == 'evergreen'] or pool
        if not pool:
            return None
        M, odds = self.memory, k.odds

        def known(e):                           # how long ago this profile saw it
            return odds['never_seen_by_this_profile'] if e['id'] not in M.ever else odds['seen_in_previous_run'] if e['id'] in M.last else odds['seen_two_or_three_runs_ago'] if e['id'] in M.older else 100
        w = [max(1, e.get('weight', k.weight) * known(e) * (odds['relevance_holds'] if e.get('relevance') and self.meets(e['relevance']) else 100)
                 * (odds['chain_opener_when_no_chain_is_active'] if e['pool'] == 'chain_opener' and not self.open_chains else 100) // 1000000) for e in pool]
        return self.rng.choices(pool, w)[0]

    def event(self, e=None):
        e = e or self.pick_event()
        if e is None:
            self.minutes += self.k.sim['minutes']['observation']
            self.n['empty_events'] += 1
            return
        self.event_no += 1
        self.seen[e['id']] += 1
        self.last_words[e['id']] = self.watch
        self.families[e['family']].append(self.event_no)
        if e['pool'] == 'chain_opener':
            self.open_chains.add(e['chain'])
        o = self.choose(e['options'], e)
        self.say('%s: %s', e['id'], o['id'])
        self.cause = e['id']
        self.effect_of(o, e['chain'])
        self.minutes += self.k.sim['minutes']['event']

    def meeting(self, c):
        """A scheduled contact with a named enemy: contacts_first.json and chains_first.json."""
        k, foe = self.k, self.k.tier_of[c['enemy']]
        hunter = c['stance'] == 'hunter'
        self.n['contacts'] += 1
        self.met = True
        go = self.roll(self.tune['random_engage_percent']) if self.rand else self.would_fight(foe, self.condition()) and not (hunter and self.pol['evade_patrol'] not in ('never', 'when_weak'))
        prof = k.E['regions']['profiles'][k.U['hunt_plans'][self.plan]['economy_profile']]
        if hunter or go:
            self.battle(c['tier'], foe, 'battle' if go else 'evade', prof['prize_value_percent'], c['stance'])
            word = {'capture': 'taken', 'enemy_surrender': 'taken', 'enemy_sunk': 'sunk', 'enemy_escape': 'enemy_escaped', 'player_escape': 'player_escaped', 'player_surrender': 'player_surrendered'}.get(self.last_outcome)
        else:
            self.fact('fact.prey_let_go')
            word = 'declined'
        if not self.over and word in c['outcomes']:
            self.cause = c['id']
            self.apply(c['outcomes'][word]['effects'])

    def stow(self, units, value, tow):
        cap = self.k.max['cargo_capacity_units']
        room = cap - self.capacity_used
        if units > room:
            value = value * max(0, room) // units
            units = max(0, room)
        self.capacity_used += units
        self.lots.append([value, tow, units, None])
        self.j('gross_source', 'source', ('ship.carried_cargo', value), ('external.prize_origin', -value))

    def hurt(self, count, grade=None):
        """Sorts crew losses by the fixed casualty sequence. Returns the number of serious ones."""
        k, seq = self.k, self.k.sequence
        serious = gone = 0
        for i in range(count):
            g = grade or seq[i % len(seq)]
            if g not in k.serious:
                continue
            serious += 1
            self.fresh.append(g)
            self.claims.append([k.comp[g], self.calls + 1])
            back = k.E['injury_compensation']['return_to_duty_port_calls'][g]
            if back:
                self.wounded.append(back)
            else:
                gone += 1
        self.crew = max(1, self.crew - serious)
        self.n['casualties'] += serious
        self.n['dead'] += 0 if grade else gone      # economy.json dead_rule: a permanent loss written by content is a maimed hand who lives
        return serious

    def lighten(self):
        """aftermath.tend_wounded: the worst wound of this battle becomes one grade lighter. Returns the grade it had."""
        k, ladder = self.k, ['permanent_loss', 'incapacitation', 'treatment', 'light']
        back = k.E['injury_compensation']['return_to_duty_port_calls']
        able = [g for g in ladder[:3] if g in self.fresh and (g == 'treatment' or self.on_duty('crew.baptiste'))]
        if not able:
            return None
        was, now = able[0], ladder[ladder.index(able[0]) + 1]
        self.fresh.remove(was)
        self.claims.remove([k.comp[was], self.calls + 1])
        if back[was]:
            self.wounded.remove(back[was])
        else:
            self.n['dead'] -= 1
        if now == 'light':
            self.crew = min(k.max['crew'], self.crew + 1)
        else:
            self.fresh.append(now)
            self.claims.append([k.comp[now], self.calls + 1])
            self.wounded.append(back[now])
        return was

    def aftermath_order(self, fallen):
        """voyage.json aftermath_orders: one of three orders after a full combat, no Watch, no money."""
        k, m, r = self.k, self.k.max, self.k.E['sea_repair']
        full = self.hull >= m['hull'] and self.rigging >= m['rigging']
        if full and not self.fresh:
            return
        surgeon, wright = self.on_duty('crew.baptiste'), self.on_duty('crew.cole')
        leaks = {e['target'][5:]: e['delta'] for e in k.orders['stop_leaks']['effects']}
        roof = m['hull'] * r['hull_ceiling_percent'] // 100
        gain = {'hull': max(0, min(leaks['hull'], roof - self.hull)) if wright else 0, 'rigging': min(leaks['rigging'], m['rigging'] - self.rigging)}
        ready = min(k.orders['clear_and_reload']['effects'][0]['delta'], m['readiness'] - self.readiness)
        worst = next((g for g in ('permanent_loss', 'incapacitation', 'treatment') if g in self.fresh and (surgeon or g == 'treatment')), None)
        sooner = fallen and surgeon and fallen != self.dead
        open_now = [x for x, ok in (('tend_wounded', worst or sooner), ('stop_leaks', any(gain.values())), ('clear_and_reload', ready > 0)) if ok]
        if not open_now:
            return
        if self.rand:
            pick = self.rng.choice(open_now)
        else:
            w = self.w
            ladder = ['permanent_loss', 'incapacitation', 'treatment', 'light']
            price = dict(k.comp, light=0)
            eased = price[worst] - price[ladder[ladder.index(worst) + 1]] if worst else 0
            like = {'tend_wounded': w['money'] * eased - w['injury'] * (0.5 if worst else 0) + (w['trust'] if sooner else 0),
                    'stop_leaks': self.appeal([{'op': 'resource', 'target': 'ship.' + a, 'delta': d} for a, d in gain.items() if d]),
                    'clear_and_reload': self.appeal([{'op': 'resource', 'target': 'ship.readiness', 'delta': ready}])}
            pick = max(open_now, key=lambda x: like[x])
        self.n['order_' + pick] += 1
        self.say('aftermath order: %s', pick)
        if pick == 'tend_wounded':
            self.lighten()
            if sooner:
                F = k.falls['first_hit']
                self.out[fallen] += F['off_duty_watches_when_tended'] - F['off_duty_watches']
        elif pick == 'stop_leaks':
            self.hull += gain['hull']
            self.rigging += gain['rigging']
        else:
            self.readiness += ready

    def hands_away(self):
        return sum(x[3] or 0 for x in self.lots)

    def take_prize(self, tier, value, final):
        """economy.json prize_disposition: what becomes of the ship. The bots weigh money against the next fight, Pressure and the crew."""
        k, t = self.k, self.k.E['targets'][tier]
        vessel = value * t['vessel_percent'] // 100
        room = max(0, k.max['cargo_capacity_units'] - self.capacity_used)
        fits = min(room, t['cargo_capacity_units'])
        cargo = (value - vessel) * fits // t['cargo_capacity_units']
        hands, fee = k.prize['prize_crew_hands'][tier], k.E['fees']['prize_crew_and_tow'][tier]
        talks = tier in k.prize_options['strip']['pressure']['tiers']
        open_now = ['release'] + (['strip', 'scuttle'] if fits else []) + (['keep'] if self.crew - self.hands_away() - hands >= k.R['departure_contract']['crew_at_least'] else [])
        habit = self.pol.get('prize')
        if self.rand and not habit:
            odds = self.tune['random_prize_percent']
            open_now.sort()
            pick = self.rng.choices(open_now, [odds[x] for x in open_now])[0]
        elif habit in open_now:
            pick = habit
        else:
            w, T = self.w or self.k.policies['competent']['weights'], self.tune['prize_choice']
            coin = 0 if final else w['money']
            fight = T['fight_final'] if final else T['fight_known'] if self.hunter_due or any(a[0] == 'contact' for a in self.agenda) else T['fight_unknown']
            buyer = 100 if self.level('sell_vessel', self.bound_for) else T['no_ship_buyer_percent']
            like = {'keep': coin * (cargo + vessel * buyer // 100 - fee) - w['crew'] * hands * fight / 100.0,
                    'strip': coin * cargo + (self.appeal([{'op': 'pressure', 'delta': k.src['loose_witness']}]) if talks and not final else 0),
                    'scuttle': coin * cargo + self.appeal(k.prize_options['scuttle']['effects']),
                    'release': self.appeal(k.prize_options['release']['effects']) + (0 if final else self.appeal([{'op': 'pressure', 'delta': k.sink['prize_released']['delta']}]))}
            pick = max(open_now, key=lambda x: (like[x], x == 'keep'))
        self.n['prize_' + pick] += 1
        self.say('prize worth %d (vessel %d): %s', value, vessel, pick)
        if pick != 'release' and cargo:
            self.capacity_used += fits
            self.lots.append([cargo, 0, fits, None])
            self.j('gross_source', 'source', ('ship.carried_cargo', cargo), ('external.prize_origin', -cargo))
        if pick == 'keep':
            self.lots.append([vessel, fee, 0, hands])
            self.j('gross_source', 'source', ('ship.carried_prize', vessel), ('external.prize_origin', -vessel))
        elif pick == 'strip' and talks:
            self.witness += 1
            self.press(k.src['loose_witness'], 'witness')
        elif pick == 'release':
            self.press(k.sink['prize_released']['delta'], 'prize released')
        self.apply(k.prize_options[pick]['effects'])

    # -- contacts
    def condition(self):
        """How the captain sees his ship when he decides whether to fight. Battles use the exact numbers instead."""
        c, m = self.k.combat['decision_condition'], self.k.max
        h = min(self.hull * 100.0 / m['hull'], self.rigging * 100.0 / m['rigging'] + c['rigging_allowance_percent'])
        i = 0 if h >= c['healthy_from_percent'] else 1 if h >= c['worn_from_percent'] else 2
        if self.readiness <= c['readiness_at_or_below'] or self.crew - self.hands_away() <= c['crew_at_or_below'] or self.powder <= c['powder_at_or_below']:
            i = min(2, i + 1)
        return ['healthy', 'worn', 'broken'][i]

    def contact(self, given=None):
        """The planned contact of an ordinary voyage. given: the tutorial ship, whose tier and enemy are written."""
        k, t = self.k, self.tune
        self.n['contacts'] += 1
        prof = k.E['regions']['profiles'][k.U['hunt_plans'][self.plan]['economy_profile']]
        learn = k.U['learning_voyage']
        first = self.voyage == learn['voyage']
        chance = self.stage()['patrol_percent_of_contacts'] + prof['patrol_percent_add']
        if self.objective == 'hunt':
            chance = chance * k.hunt_patrol_percent / 100.0
        elif self.objective == 'lead':
            chance = 0
        if not given and (self.must_patrol or not first and self.roll(chance)):
            self.patrol(False)
            return
        tiers = k.U['hunt_plans'][self.plan]['tier_percent']
        tier = self.rng.choices(list(tiers), list(tiers.values()))[0]
        if self.objective == 'lead':
            tier = self.lead_tier
        if first and tier in learn['forbidden_tiers']:
            tier = learn['replacement']
        foe = self.rng.choice(k.foes_of[tier])
        if given:
            tier, foe = given['tier'], k.tier_of[given['enemy']]
        if first and foe == 'hard' or self.objective == 'escort' and foe == 'easy':      # no easy ship hunts: contact_tiers.hunter_combat_tier
            foe = 'normal'
        runs = self.objective != 'escort' and self.rng.choice(k.runners[foe])            # a quarry runs, a wary ship or a hunter does not
        if given:
            runs = given['stance'] == 'quarry'
        cond = self.condition()
        go = self.roll(t['random_engage_percent']) if self.rand else self.would_fight(foe, cond)
        if self.objective == 'escort':
            # the contact is a hunter that wants the client: fight for the fee or lose it
            self.battle(tier, foe, 'battle' if go else 'evade', prof['prize_value_percent'], 'hunter')
            if not self.over and self.last_outcome in ('player_escape', 'player_surrender'):
                self.fee_lost = True
                self.fact('fact.poor_seamanship')
            return
        if not go:
            self.fact('fact.great_prey_declined' if tier == 'hard' else 'fact.prey_let_go')
            return
        mode = 'battle'
        if runs and (self.roll(t['random_pursue_percent']) if self.rand else foe != 'easy' or cond in t['adaptive_pursues_easy_when']):
            mode = 'pursue'
        self.battle(tier, foe, mode, prof['prize_value_percent'], 'quarry' if runs else 'wary')

    def would_fight(self, foe, cond):
        """Does this captain attack a ship of this combat tier with his ship as she is?"""
        return cond in self.tune[self.pol.get('fights', 'adaptive_fights')][foe]

    def patrol(self, final):
        k, pc = self.k, self.k.C['patrol_choice']
        mode = self.pol['evade_patrol']
        cond = self.condition()
        if final and not k.U['final_voyage']['short_chase_allowed']:
            self.battle('patrol', 'hard', 'battle', 100, 'hunter', True)
            return
        if mode == 'random':
            choice = self.rng.choice(['fight', 'evade', 'buy'])
        elif mode == 'never' or mode == 'when_weak' and self.would_fight('hard', cond):
            choice = 'fight'
        else:
            choice = 'evade'
        cost = self.stage()['bribe_cost'] * pc['buy_off']['cost_multiplier_of_bribe']
        may_buy = not final and self.stage()['id'] in pc['buy_off']['allowed_stages'] and self.fortune() >= cost + 5
        if choice == 'evade' and may_buy and cond != 'healthy':
            choice = 'buy'
        if choice == 'buy' and may_buy:
            self.spend_share(cost, 'external.port_fees')
            self.say('patrol bought off for %d', cost)
            self.n['bought_off'] += 1
            return
        self.battle('patrol', 'hard', 'battle' if choice == 'fight' else 'evade', 100, 'hunter', final)

    def lose(self, r):
        """Copies a combat record back into the ship. Minus losses are repairs made during the battle."""
        m = self.k.max
        self.hull = clamp(self.hull - r[1], 1, m['hull'])
        self.rigging = clamp(self.rigging - r[2], 0, m['rigging'])
        self.readiness = clamp(self.readiness - r[4], 0, m['readiness'])
        lost = clamp(r[3], 0, self.crew - self.hands_away() - 1)
        self.fresh = []
        serious = self.hurt(lost)
        burnt = min(self.powder, max(0, r[5]))
        ran_dry = self.powder > 0 and (burnt == self.powder or bool(r[8] & DRY and self.powder - burnt <= 1))
        self.powder -= burnt
        return lost, serious, burnt, ran_dry

    def battle(self, tier, foe, mode, value_percent, stance='quarry', final=False):
        """One contact with the combat deck. Combat says what happened; conditions.json aftermath names the facts."""
        k, pol = self.k, self.pol
        mind = pol['combat']
        if pol.get('combat_mix_percent'):
            mind = self.rng.choices(list(pol['combat_mix_percent']), list(pol['combat_mix_percent'].values()))[0]
        stakes = 'patrol' if tier == 'patrol' else 'prize'
        if mode != 'battle':
            stakes, mind = 'prize', 'random' if mind == 'random' else 'competent'
        elif final and tier == 'patrol' and mind == 'competent':
            stakes, mind = 'landfall', pol.get('landfall_combat', 'competent')
        role = {'pursue': 'pursue', 'evade': 'evade'}.get(mode) or {'quarry': 'pursue', 'wary': 'evade', 'hunter': 'evade', 'either': None}[stance]
        aboard = self.crew - self.hands_away()                  # the prize crew is not in this fight
        ship = (self.hull, self.rigging, aboard, self.readiness, self.powder)
        r = k.arena.fight(ship, 'battle' if mode == 'battle' else 'chase', role, foe, stakes, k.deck_of.get(self.voyage, 'late_21'), mind, self.style, self.rng)
        started, full = mode, mode == 'battle' or bool(r[8] & BATTLE)       # a caught ship that does not submit fights on
        if full:
            self.n['full_combats'] += 1
        self.minutes += (k.sim['minutes']['full_combat'] if full else 0) + (k.sim['minutes']['chase'] if mode != 'battle' else 0)
        where = 'final hunter' if final and tier == 'patrol' else 'final temptation' if final else 'patrol' if tier == 'patrol' else 'hunter of an escorted client' if stance == 'hunter' else tier + ' target attacked'
        self.n[mode + '_' + foe] += 1
        out, refused = r[0], False
        struck = False
        if out in ('player_surrender', 'sunk_in_combat'):
            self.n['crisis'] += 1
            struck = self.gives_up(final)
            if not struck:
                r = r[10] or r
                out, refused = r[0], True
                self.n['refused'] += 1
                if out == 'sunk_in_combat':
                    self.over = out
                    self.loss = (where, 'Hull %s at the start' % ('26-30' if ship[0] >= 26 else '16-25' if ship[0] >= 16 else '1-15'))
                    self.say('%s against %s/%s: refused to strike and SANK', mode, tier, foe)
                    return
                self.n['refused_and_lived'] += 1
            else:
                out = 'player_surrender'
        lost, serious, burnt, dry = self.lose(r)
        left, weight, flags, officers = r[6], r[7], r[8], r[9]
        full = started == 'battle' or bool(flags & BATTLE)
        ran = self.last_escape
        if full:
            self.last_escape = out == 'player_escape'
        self.last_outcome = out
        self.say('%s against %s/%s: %s, hull %d rig %d crew %d ready %d powder %d, serious %d', mode, tier, foe, out, self.hull, self.rigging, self.crew, self.readiness, self.powder, serious)
        C = k.credit
        for i, who in enumerate(NAMED):
            if officers >> i & 1 and self.credit_counts(who, out, 'battle' if full else 'chase'):
                self.nudge(who, C['trust_delta'])
                self.n['credit'] += 1
        if struck:
            self.surrenders += 1
        th = k.th
        state = {'outcome': out, 'mode': 'battle' if full else 'chase', 'contact_tier': tier, 'contact_stance': stance, 'prize_percent': left,
                 'parted_at_nightfall': bool(flags & DARK), 'enemy_was_hurt': bool(flags & HURT),
                 'ship_was_in_danger': self.hull * 100 <= th['retreat_saved_ship_hull_percent'] * k.max['hull'] or aboard - lost <= th['ship_in_danger_crew'],
                 'quarter_was_promised': bool(flags & QUARTER), 'surrender_count': self.surrenders, 'previous_battle_escaped': ran, 'crew_lost': lost,
                 'powder_spent': burnt, 'powder_reached_zero': dry, 'refused_to_strike_at_sink_risk': bool(flags & RISK) and out != 'player_surrender'}
        if struck:
            self.surrender(final)
        won = out in ('capture', 'enemy_surrender')
        if won:
            self.n['prizes'] += 1
            self.n['prize_' + tier] += 1
            t = k.E['targets'][tier]
            v = self.appraise(t['appraised_value'], weight) * value_percent // 100
            if not full:
                v = v * k.chase_value // 100
            band = next(b for b in k.E['prize_condition_bands'] if left >= b['integrity_percent_at_least'])
            worth = v * band['value_percent'] // 100
        elif out == 'enemy_sunk':
            wreck = self.appraise(k.E['targets'][tier]['appraised_value'], weight) * value_percent // 100
            self.stow(k.E['cargo_defaults']['sunk_enemy']['units'], wreck * k.E['sunk_enemy_salvage_percent'] // 100, 0)
        elif out == 'enemy_escape' and tier != 'soft':
            self.witness += 1
            self.press(k.src['loose_witness'], 'witness')
        self.fought, written = self.fought or full or won, []
        for terms, facts in k.after:
            if all(f(state[p], x) for p, f, x in terms):
                for fid in facts:
                    self.n[fid] += 1
                    self.fact(fid, alone=False)
                    written.append(fid)
        self.words_tested(written)
        if won or out == 'enemy_sunk':
            self.press(k.src[{'soft': 'soft_prize', 'normal': 'normal_prize', 'hard': 'hard_prize', 'patrol': 'patrol_beaten'}[tier]], tier + ' taken')
            if 'protected' in self.tags:
                self.press(k.src['protected_target'], 'protected flag')
            if self.flags.pop('flag.pardon_held', None):
                self.press(k.src['pardon_broken'], 'pardon broken')
            if tier != 'soft':
                self.ease('grievance.coward_command')
                self.ease('grievance.struck_colours', k.gdef['grievance.struck_colours']['prize_severity_delta'])
        fallen = self.front(officers, out) if full and lost >= k.falls['hit']['crew_lost_at_least'] else None
        if fallen:
            self.struck_down(fallen)
        if full:
            self.aftermath_order(fallen)
        if won:
            self.take_prize(tier, worth, final)

    def credit_counts(self, who, out, mode):
        """conditions.json aftermath.officer_credit: when praise in battle becomes trust."""
        C = self.k.credit
        return (out in C.get('only_when_outcome', [out]) and mode in C.get('only_in_modes', [mode])
                and self.trust[who] < C.get('trust_ceiling', self.k.trust_bounds[1]))

    def appraise(self, span, weight):
        """economy.targets: the heavier the enemy, the higher in the range; the captain's name scales the whole."""
        rule = self.k.E['appraisal']
        lo, hi = rule['weight_at_bottom'], rule['weight_at_top']
        place = clamp((weight - lo) * 100 // (hi - lo), 0, 100) + self.rng.randint(-rule['roll_percent_of_range'], rule['roll_percent_of_range'])
        fame = self.k.E['captain_name_value_percent']['by_voyage']
        return (span['min'] + (span['max'] - span['min']) * clamp(place, 0, 100) // 100) * fame[min(self.voyage, len(fame)) - 1] // 100

    def gives_up(self, final):
        mode = self.pol['crisis']
        if mode == 'random':
            return self.roll(self.tune['random_concede_percent'])
        if mode == 'always':
            return True
        if mode == 'concede':
            return self.surrenders == 0 or not final
        if mode == 'gamble' or self.surrenders or final:
            return False
        if sum(x[0] for x in self.lots) > self.tune['smart_concede_max_cargo_value']:
            return False
        yes, no, mid = self.count(self.ballots(self.challenger()))
        return yes * 100 >= self.tune['smart_concede_min_captain_blocks_percent'] * (yes + no + mid)

    def surrender(self, final):
        k, S = self.k, self.k.E['surrender_terms']
        self.n['surrenders'] += 1
        cargo, ships = (sum(x[0] for x in self.lots if (x[3] is None) == kind) for kind in (True, False))
        self.j('carry_cargo', 'loss', ('ship.carried_cargo', -cargo), ('ship.carried_prize', -ships), ('external.enemy_concession', cargo + ships))
        self.lots, self.capacity_used = [], 0
        owed = min(S['company_debt_added'], max(0, self.k.E['loans']['maximum_total_debt'] - self.debt()))
        self.j('fees_and_debts', 'debt_create', ('company.debt_obligation', -owed), ('external.creditor', owed))
        self.debts.append([owed, S['debt_due_port_calls']])
        self.powder -= self.powder * S['powder_lost_percent'] // 100
        if final:
            f = k.U['final_voyage']['surrender']
            a, b = self.share * f['share_lost_percent'] // 100, self.hoard * f['share_lost_percent'] // 100
            self.share -= a
            self.hoard -= b
            self.j('carry_cargo', 'personal_loss', ('captain.personal_share', -a), ('captain.concealed_hoard', -b), ('external.enemy_concession', a + b))
            self.press(f['pressure_delta'], 'struck on the final voyage')
            self.flags['final_failed'] = True

    # -- recovery
    def meets(self, reqs):
        for r in reqs:
            s = r['state']
            v = {'company.cash': self.cash, 'company.debt': self.debt(), 'ship.cargo': self.capacity_used, 'company.reserve': self.reserve, 'captain.share': self.fortune(),
                 'pressure.value': self.pressure, 'pressure.stage': self.stage()['index'], 'run.voyage': self.voyage}.get(s)
            if v is None:
                if s in SHIP:
                    v = getattr(self, SHIP[s])
                elif s.startswith('pillar.'):
                    v = self.pil[PI[s[7:]]]
                elif s.startswith('trust.'):
                    v = self.trust[s[6:]]
                elif s.startswith('alive.'):
                    v = self.on_duty(s[6:])
                elif s == 'flag.purse_hidden':      # written by the core, never by content: true exactly while there is a hidden purse
                    v = self.hoard > 0
                elif s.startswith('flag.'):
                    v = self.flags.get(s, False)
                elif s == 'run.watch':
                    v = self.watch
                elif s == 'route.region':
                    v = self.region
                elif s == 'route.tag':
                    v = r['value'] if r['value'] in self.tags else None
            o, b = r['operator'], r['value']
            ok = {'equals': v == b, 'not_equals': v != b}.get(o)
            if ok is None:
                ok = {'less_than': v < b, 'less_than_or_equal': v <= b, 'greater_than': v > b, 'greater_than_or_equal': v >= b}[o]
            if not ok:
                return False
        return True

    def recover(self, sid, place):
        """One recovery decision. Returns the exit used."""
        st = self.k.rec[sid]
        exits = [x for x in st['exits'] if x['place'] in (place, 'any') and self.meets(x['requires'])]
        if not exits:
            self.n['lock'] += 1
            self.over = 'LOCK ' + sid
            return None
        x = self.rng.choice(exits) if self.rand else max(exits, key=lambda x: self.appeal(x['effects']) - self.tune['repeat_exit_dislike'] * self.rec_uses[x['id']])
        rep = self.k.R['repeat_cost']['fortune_by_previous_uses']
        cost = rep[min(self.rec_uses[x['id']], len(rep) - 1)]
        self.rec_uses[x['id']] += 1
        self.n['recovery'] += 1
        self.n[sid] += 1
        self.say('%s: %s', sid, x['id'])
        self.cause = sid
        self.apply(x['effects'])
        if cost:
            self.shift([(1, cost)], self.k.trust_effect([(1, cost)], {}))
        if sid == 'recovery.arrested':
            self.arrested = False
        if x.get('next_objective'):
            self.flags['next_objective'] = x['next_objective']
        return x

    def crippled(self):
        d = self.k.R['departure_contract']
        return self.hull < d['hull_at_least'] or self.rigging < d['rigging_at_least']

    # -- port
    def price(self, base, prof):
        pct = self.stage()['supply_price_percent'] * prof['supply_percent']
        return ceil_div(base * pct, 10000)

    def level(self, service, port=None):
        """Service level of a port under the present pressure stage: pressure.json service_level_shift and refuge_rule."""
        port = port or self.harbour
        lv, st = self.k.ports[port][service], self.stage()
        if port in self.k.crown:
            return 0 if service in st['closed_services'] else max(0, lv + st['service_level_shift']['crown_ports'])
        return max(1, lv + st['service_level_shift']['free_ports']) if lv else 0

    def allowed(self, service):
        """Units this port still serves in this call; True or False for services that are only open or closed."""
        x = self.k.levels[service][self.level(service)]
        if x is None:
            return 999
        if isinstance(x, str):
            return x != 'closed'
        return max(0, x - self.used.get(service, 0))

    def shopping(self, repair_percent, watches):
        """The outfitting bill as a list of (attribute, units, unit price), inside what this port can serve."""
        k, p = self.k, self.k.E['port_prices']
        if self.pol.get('spends_nothing'):
            return []
        m = k.max
        crew_goal = self.pol.get('crew_goal') or k.E['opening']['crew']
        eat = ceil_div(max(self.crew, crew_goal), k.E['consumption']['crew_per_provision'])
        want = min(m['provisions'], eat * (watches + k.E['outfitting_hold']['provision_margin_watches']))
        out = [('provisions', min(self.allowed('provisions'), max(0, want - self.provisions)), p['provision_unit'])]
        hull, rig = max(0, m['hull'] * repair_percent // 100 - self.hull), max(0, m['rigging'] * repair_percent // 100 - self.rigging)
        yard = self.allowed('repair')
        short = hull + rig - yard
        saves = (hull + rig) * p['hull_point'] - p['careen_and_refit']
        if self.pol['careen'] and not self.closing and self.allowed('careen') and not self.used.get('careen') and self.acts > 0 and (short > self.tune['careen_when_points_missing_above'] or saves >= self.tune['careen_when_it_saves']):
            out.append(('careen', 1, p['careen_and_refit']))
        else:
            hull = min(hull, yard)
            out += [('hull', hull, p['hull_point']), ('rigging', min(rig, yard - hull), p['rigging_point'])]
        free = k.free_care if self.on_duty('crew.baptiste') and not self.used.get('table') else 0      # Baptiste's hands come first and cost nothing
        out += [('treat', min(self.allowed('surgeon'), max(0, len(self.wounded) - free)), p['treat_wounded_hand']),
                ('crew', min(self.allowed('recruit'), max(0, crew_goal - self.crew - len(self.wounded))), p['ordinary_hand']),
                ('powder', min(self.allowed('powder'), max(0, m['powder'] - self.powder)), p['powder_unit'])]
        return out

    def pay_company(self, amount, account='external.port_fees'):
        """Cash first, then common reserve. Returns what was really paid."""
        need = amount - self.cash
        if need > 0 and self.reserve:
            x = min(need, self.reserve)
            self.reserve -= x
            self.cash += x
            self.j('close_settlement', 'transfer', ('company.common_reserve', -x), ('company.cash', x))
        paid = min(self.cash, amount)
        self.cash -= paid
        self.j('fees_and_debts', 'expense', ('company.cash', -paid), (account, paid))
        return paid

    def buy(self, items, prof):
        """Buys in the given order until the money ends. Returns the repaired points."""
        bought = 0
        service = {'hull': 'repair', 'rigging': 'repair', 'crew': 'recruit', 'treat': 'surgeon', 'provisions': 'provisions', 'powder': 'powder'}
        for attr, units, price in items:
            unit = self.price(price * 100, prof) / 100.0
            n = min(units, int((self.cash + self.reserve) / unit))
            if n <= 0:
                continue
            cost = int(math.ceil(n * unit))
            self.pay_company(cost if cost <= self.cash + self.reserve else int(n * unit))
            if attr == 'careen':
                m = self.k.max
                bought += m['hull'] - self.hull + m['rigging'] - self.rigging
                self.hull, self.rigging = m['hull'], m['rigging']
                self.used['careen'] = 1
                self.acts -= 1
                self.press(self.k.src['long_refit'], 'careened')
                self.n['careens'] += 1
                continue
            if attr == 'treat':
                self.treat(n)
            else:
                self.add(attr, n)
            self.used[service[attr]] = self.used.get(service[attr], 0) + n
            if attr in ('hull', 'rigging'):
                bought += n
            if attr == 'crew':
                self.recruited = True
        return bought

    def uneasy(self):
        """Would a careful captain spend something on the crew now?"""
        mode = self.pol['court']
        if mode == 'random':
            return self.roll(self.tune['random_court_percent'])
        if mode != 'needed':
            return mode == 'always'
        yes, no, mid = self.count(self.ballots(self.challenger()))
        return yes * 100 < self.tune['court_below_captain_percent'] * (yes + no + mid) or any(g[2] >= 3 for g in self.griev)

    def word_needs(self, fid):
        """Is there an open promise that this fact would keep?"""
        return not self.rand and self.pol.get('keeps_word') and any(fid in self.keepers(p) for p in self.promises)

    def pick_stance(self, gross, shareable):
        t = self.tune
        mode = self.pol['stance']
        can_hide = shareable and gross >= self.k.stance['conceal']['requires'][0]['gross_proceeds_at_least'] and self.on_duty('crew.rooke') and not self.flags.get('flag.mercer_counts_alone')
        if not self.rand and self.pol.get('keeps_word') and any('fact.waived_half_share' in self.keepers(p) and 'fact.shore_leave' not in self.keepers(p) for p in self.promises):
            return 'waive_half'                # a promise that only a waived share keeps; the word before a vote has cheaper ways
        if mode == 'random':
            crisis = self.chal or any(g[2] >= self.k.stance['waive_all']['requires'][0]['grievance_severity_at_least_or_challenge_pending'] for g in self.griev)
            o = ['by_the_book', 'waive_half', 'reward_one'] + (['waive_all'] if crisis else []) + (['conceal'] if can_hide else [])
            return self.rng.choice(o)
        if mode == 'conceal':
            return 'conceal' if can_hide else 'by_the_book'
        if mode == 'vote_day':             # gives everything away only while a vote threatens, hides money otherwise
            if self.chal or self.watch >= self.k.P['challenge']['first_possible_watch'] and self.rival_can_count():
                return 'waive_all' if self.chal or any(g[2] >= self.k.stance['waive_all']['requires'][0]['grievance_severity_at_least_or_challenge_pending'] for g in self.griev) else 'waive_half'
            return 'conceal' if can_hide else 'by_the_book'
        if mode == 'greedy':               # hides a purse as long as Rooke can still be kept quiet
            safe = self.evidence < t['greedy_evidence_at_most'] and self.hush < self.k.E['concealment']['hush_money']['maximum_payments_per_run']
            return 'conceal' if can_hide and safe else 'by_the_book'
        if mode == 'generous':             # gives half away whenever anybody aboard is not content
            nearly = self.fortune() + max(0, gross + self.cash - t['generous_bill_guess']) * self.k.captain_blocks // self.k.total_blocks
            if self.voyage >= self.k.U['structure']['settlement_opens_after_voyages'] and nearly >= self.k.threshold:
                return 'by_the_book'       # this share brings him home; he does not give that one away
            sour = any(g[2] > 0 for g in self.griev) or min(self.trust.values()) < t['generous_until_trust']
            return 'waive_half' if sour else 'by_the_book'
        if mode == 'adaptive':
            if self.pil[0] <= t['adaptive_waive_half_when_fairness_at_most'] or self.watch >= self.k.P['challenge']['first_possible_watch'] and self.rival_can_count():
                return 'waive_half'
            if min([self.trust[c] for c in ('crew.mercer', 'crew.shaw') if self.on_duty(c)] or [0]) <= t['adaptive_reward_when_named_trust_at_most'] and self.pil[0] >= 1:
                return 'reward_one'
            if can_hide and self.trust['crew.rooke'] >= t['adaptive_conceal_min_rooke_trust'] and self.evidence == 0:
                return 'conceal'
            return 'by_the_book'
        return mode

    def port(self):
        """One port call up to the moment the captain may leave: voyage.json port.order, all but the voyage choice and the departure."""
        self.arrive()
        self.table()
        if self.voyage == 2 and len(self.leads) == 1:       # characters.json lead_rule: the second leading arc
            self.second_lead()
        self.crew_scene('port')
        if self.over:
            return
        self.silence_check()
        self.offer = self.proposals()           # route_generation.when: before the captain actions
        self.captain_actions()

    def arrive(self):
        """Step 1: rest, returning wounded, fading pillars, Rooke's check, arrest."""
        k, E = self.k, self.k.E
        self.calls += 1
        self.harbour, self.used, self.acts, self.extra_act = self.bound_for, {}, k.actions + self.extra_act, False
        self.minutes += k.sim['minutes']['port_call']
        self.press(k.src['calendar'], 'calendar')
        self.readiness = min(k.max['readiness'], self.readiness + E['port_rest_readiness'])
        back = [w - 1 for w in self.wounded]
        self.crew = min(k.max['crew'], self.crew + sum(1 for w in back if w <= 0))
        self.wounded = [w for w in back if w > 0]
        self.recruited, self.fixed = False, 0
        for i in range(4):
            if not self.touched[i] and self.pil[i]:
                self.pil[i] -= k.P['pillar_decay']['step'] if self.pil[i] > 0 else -k.P['pillar_decay']['step']
        self.touched = [False] * 4
        self.cold = 0 if self.fought else self.cold + 1
        if self.cold >= k.th['cold_guns_voyages_in_a_row']:
            self.fact('fact.guns_stayed_cold')
        self.drift()
        self.silence_check()
        if self.roll(self.stage()['arrest_risk_percent']):
            self.arrested = True
            self.recover('recovery.arrested', 'port')

    def sell(self):
        """Step 2. Vessels first: fair demand, few buyers. Returns what this call brought in and the fees of the vessels sold."""
        k, prof, stage = self.k, self.waters(), self.stage()
        gross = tow = 0
        room, left = self.allowed('sell_cargo'), []
        for v, fee, _, hands in sorted((x for x in self.lots if x[3] is not None), key=lambda x: -x[0]):
            if self.allowed('sell_vessel') <= 0:
                left.append([v, fee, 0, hands])
                self.n['vessel_unsold'] += 1
                continue
            self.used['sell_vessel'] = self.used.get('sell_vessel', 0) + 1
            got = v * stage['sale_price_percent'] * prof['sale_percent'] // 10000
            self.j('liquidate', 'transfer', ('ship.carried_prize', -v), ('company.cash', got), ('external.market_variance', v - got))
            gross += got
            tow += fee
        for v, fee, units, _ in sorted((x for x in self.lots if x[3] is None), key=lambda x: -x[0] / max(1, x[2])):
            n = min(units, room)
            if units and not n:
                left.append([v, fee, units, None])
                continue
            part = v * n // units if units else v
            room -= n
            pct = self.rng.choice(k.sim['ports']['sale_demand_percent_choices'])
            got = part * pct * stage['sale_price_percent'] * prof['sale_percent'] // 1000000
            self.j('liquidate', 'transfer', ('ship.carried_cargo', -part), ('company.cash', got), ('external.market_variance', part - got))
            gross += got
            tow += fee
            if units > n:
                left.append([v - part, 0, units - n, None])
        self.lots, self.capacity_used = left, sum(x[2] for x in left)
        if self.coin:                           # the wage of hired work
            self.j('gross_source', 'source', ('company.cash', self.coin), ('external.prize_origin', -self.coin))
        gross += self.coin
        self.coin = 0
        self.cash += gross
        if not gross and self.voyage <= 5:
            self.n['empty_early'] += 1
        return gross, tow

    def waters(self):
        return self.k.E['regions']['profiles'][self.k.U['hunt_plans'][self.plan]['economy_profile']]

    def table(self):
        """Steps 2-4, one screen: sale, fees, matured debts, injury claims, reserve, outfitting hold, division (economy.json account_rule, divisible_rule, payment_order)."""
        k, E, prof = self.k, self.k.E, self.waters()
        port_prices, H = E['port_prices'], E['outfitting_hold']
        bribe, bribe_cost, witnesses = self.allowed('bribe') and self.wants_bribe(), self.stage()['bribe_cost'], self.witness
        leave = self.word_needs('fact.shore_leave') or self.uneasy() or self.readiness < self.tune['shore_leave_when_readiness_below'] and self.pol['court'] == 'needed'
        self.witness = 0
        gross, tow = self.sell()
        self.booked, self.proceeds = self.booked or gross > 0, self.proceeds + gross
        # the bill of the next voyage, with the marked captain actions
        items = self.shopping(self.pol['repair_target_percent'], H['planned_watches'])
        news = self.level('intelligence') >= k.sim['lead_from_intelligence_level'] and not self.flags.get('flag.lead_known') and (
            self.roll(self.tune['random_court_percent']) if self.rand else bool(self.pol.get('scouts')))
        bill = sum(self.price(u * p, prof) for _, u, p in items) + (bribe_cost if bribe else 0) + (port_prices['shore_leave'] if leave else 0) + (port_prices['intelligence'] if news else 0)
        self.n['bill'] += bill
        self.plans = (bribe, bribe_cost, witnesses, leave, news, items)
        spends = self.roll(self.tune['random_court_percent']) if self.rand else self.pol.get('draws_reserve') and not k.saves_reserve
        thin_too, blocks = self.shares_thin(), self.total_blocks()
        fee = gross * E['fees']['port_fee_percent_of_proceeds'] // 100 + (E['fees']['anchorage'] if gross else 0) + tow

        def shares(cash):
            """The outfitting percent this captain divides at with this much money after debts and claims; None when he may not or will not."""
            res = cash * E['reserve']['baseline_basis_points'] // 10000
            most = cash - res - blocks              # divisible_rule: the most that may be kept back
            if not self.booked or most < 0:
                return None
            draw = (self.reserve + res) * E['reserve']['voluntary_draw_percent_max'] // 100 if spends else 0
            hold = lambda pct: max(0, bill * pct // 100 - draw)
            if hold(H['default_percent']) > most and not thin_too:
                return None
            pct = next(p for p in range(self.pol['hold_percent'], -1, -1) if hold(p) <= most)
            return pct, hold(pct), res, hold(H['default_percent']) > most

        # what is left after everything that comes before the reserve; below 0 nothing can be shared
        free = self.cash - fee - sum(d[0] for d in self.debts if d[1] <= 1) - sum(c for c, _ in self.matured())
        purse = min(self.proceeds * k.stance['conceal']['concealed_percent_of_gross_proceeds'] // 100, k.stance['conceal']['purse_holds_at_most'])
        stance = self.pick_stance(self.proceeds, shares(free - purse) is not None)
        if stance == 'conceal':
            self.cash -= purse
            self.hoard += purse
            self.j('liquidate', 'conceal', ('company.cash', -purse), ('captain.concealed_hoard', purse))
            self.evidence += k.stance['conceal']['evidence_added']
            self.sealed = False
            self.fact('fact.prize_concealed')
            self.n['concealed'] += 1
        self.pay_company(fee)
        blocked = self.pay_debts()
        blocked = self.pay_claims() or blocked
        plan = None if blocked else shares(self.cash)
        if plan:
            pct, hold, res, thin = plan
            self.n['thin'] += thin
            self.cash -= res
            self.reserve += res
            self.j('mandatory_reserve', 'reserve', ('company.cash', -res), ('company.common_reserve', res))
            self.divide(self.cash - hold, stance)
            if pct > H['withheld_accounts_above_percent'] and hold > bill:
                self.fact('fact.accounts_withheld')
            self.booked, self.proceeds = False, 0       # what is still aboard opens the next account
            self.dry_voyages = 0
            self.ease('grievance.empty_chest')
        elif self.voyage:                       # FinishPortSales: no reserve is set aside, the account stays open
            self.dry_voyages += 1
            self.fact('fact.no_division')
            if self.dry_voyages >= k.P['grievances']['empty_chest_after_voyages_without_division']:
                self.grieve('grievance.empty_chest')
        self.gross = gross

    def shares_thin(self):
        """The account can be shared only when less than the whole bill is kept back. Both are legal; does this captain share?"""
        if self.rand:
            return self.roll(self.tune['random_thin_percent'])
        mode = self.pol.get('thin', 'needed')
        return mode == 'always' or mode == 'needed' and (any(g[0] == 'grievance.empty_chest' for g in self.griev)
                                                         or self.dry_voyages + 1 >= self.k.P['grievances']['empty_chest_after_voyages_without_division'])

    def matured(self):
        """economy.json injury_compensation.due_rule: a claim that opens in port waits for the next port call."""
        return [c for c in self.claims if c[1] <= self.calls]

    def pay_claims(self, everything=False):
        """Every matured injury claim at once, reserve after cash. Returns True when one is left and blocks the division. Settlement pays the others too."""
        now = list(self.claims) if everything else self.matured()
        if not now:
            return False
        due, left, fresh = sum(c for c, _ in now), [], [c for c in self.claims if c not in now]
        self.j('injury_compensation', 'debt_create', ('crew.injury_compensation', -due), ('crew.distributed_shares', due))
        for c, call in now:
            if self.cash + self.reserve >= c:
                if self.cash < c:
                    x = c - self.cash
                    self.reserve -= x
                    self.cash += x
                    self.j('close_settlement', 'transfer', ('company.common_reserve', -x), ('company.cash', x))
                self.cash -= c
                self.j('injury_compensation', 'debt_repay', ('company.cash', -c), ('crew.injury_compensation', c))
            else:
                left.append([c, call])
        self.claims = left + fresh
        if left:
            lost = sum(c for c, _ in left)
            self.j('injury_compensation', 'debt_repay', ('crew.injury_compensation', lost), ('crew.distributed_shares', -lost))
        if not everything:
            self.fact('fact.wounded_unpaid' if left else 'fact.wounded_paid')
        return bool(left)

    def second_lead(self):
        """characters.json lead_rule: whose trust has moved furthest. Who led the last run waits unless nobody else has moved."""
        k = self.k
        far = lambda c: abs(self.trust[c] - k.P['crew'][c]['trust_start'])
        others = [c for c in NAMED if c not in self.leads and c != self.dead]
        fresh = [c for c in others if c not in self.memory.leads and far(c) >= 1]
        others = fresh or others
        self.leads.append(max(others, key=lambda c: (far(c), -others.index(c))))

    def captain_actions(self):
        """Step 7: trade, treatment and up to three captain actions, in the order this captain prefers."""
        k, E = self.k, self.k.E
        bribe, bribe_cost, witnesses, leave, news, items = self.plans
        self.bribes(bribe, bribe_cost, witnesses)
        self.treat(k.free_care if self.on_duty('crew.baptiste') else 0)
        self.used['table'] = 1
        self.outfit(items)
        if news and self.acts > 0 and self.cash >= E['port_prices']['intelligence']:
            self.acts -= 1
            self.spend(E['port_prices']['intelligence'])
            self.flags['flag.lead_known'] = True
            self.n['leads'] += 1
        leave = leave or self.word_needs('fact.shore_leave')
        if leave and self.acts > 0 and self.cash >= E['port_prices']['shore_leave']:
            self.acts -= 1
            self.spend(E['port_prices']['shore_leave'])
            self.apply(k.leave_effects)
            self.n['shore_leaves'] += 1
        if self.acts > 0 and self.uneasy():
            self.acts -= 1
            self.meet()
            self.silence_check()
        self.promises_by_state()
        if self.log is not None:
            y = self.count(self.ballots(self.challenger()))
            self.say('PORT ' + self.harbour[5:] + ' gross %d cash %d reserve %d share %d hoard %d debt %d | hull %d rig %d crew %d | pillars %s trust %s | count %s | griev %s | pressure %d', self.gross, self.cash, self.reserve, self.share, self.hoard, self.debt(), self.hull, self.rigging, self.crew, self.pil, list(self.trust.values()), y, [(g[0][11:], g[2]) for g in self.griev], self.pressure)

    def spend(self, amount):
        self.cash -= amount
        self.j('fees_and_debts', 'expense', ('company.cash', -amount), ('external.port_fees', amount))

    def treat(self, hands):
        """port_action.treat_wounded: a hand who could not work is back now instead of at the second port call."""
        hands = min(hands, len(self.wounded))
        self.wounded = sorted(self.wounded)[hands:]
        self.crew = min(self.k.max['crew'], self.crew + hands)
        self.n['treated'] += hands
        return hands

    def wants_bribe(self):
        want = self.pol['bribe_from_stage']
        return self.roll(self.tune['random_bribe_percent']) if want is None else self.stage()['index'] >= want

    def pays_witnesses(self):
        want = self.pol['bribe_from_stage']
        return self.roll(self.tune['random_bribe_percent']) if want is None else self.stage()['index'] >= want

    def bribes(self, willing, cost, witnesses):
        """Captain actions after the division: bribe an official, buy witnesses' silence."""
        k = self.k
        if willing and self.acts > 0 and self.cash >= cost:
            self.acts -= 1
            self.cash -= cost
            self.j('fees_and_debts', 'expense', ('company.cash', -cost), ('external.port_fees', cost))
            self.fact('fact.bribe_from_chest')
            self.press(k.sink['bribe_official']['delta'], 'bribe')
            self.n['bribes'] += 1
        for _ in range(witnesses if self.pays_witnesses() else 0):
            c = k.sink['silence_witness']['cost']['captain_share_or_cash']
            if self.acts > 0 and self.cash >= c:
                self.acts -= 1
                self.cash -= c
                self.j('fees_and_debts', 'expense', ('company.cash', -c), ('external.port_fees', c))
                self.press(k.sink['silence_witness']['delta'], 'witness silenced')

    def pay_debts(self):
        """Returns True when a matured debt is left and blocks the division."""
        L = self.k.E['loans']
        blocked = False
        for d in self.debts:
            d[1] -= 1
        for d in sorted(self.debts, key=lambda d: d[1]):
            if d[1] <= 0:
                y = min(self.reserve, max(0, d[0] - self.cash))
                if y:
                    self.reserve -= y
                    self.cash += y
                    self.j('close_settlement', 'transfer', ('company.common_reserve', -y), ('company.cash', y))
                x = min(d[0], self.cash)
                if x:
                    self.cash -= x
                    d[0] -= x
                    self.j('fees_and_debts', 'debt_repay', ('company.cash', -x), ('company.debt_obligation', x))
                if d[0]:
                    blocked = True
                    grow = min(ceil_div(d[0] * L['late_growth_percent'], 100), max(0, L['maximum_total_debt'] - self.debt()))
                    d[0] += grow
                    self.j('fees_and_debts', 'debt_create', ('company.debt_obligation', -grow), ('external.creditor', grow))
        self.debts = [d for d in self.debts if d[0]]
        return blocked

    def divide(self, pool, stance):
        k = self.k
        blocks = self.total_blocks()
        unit = pool // blocks
        cap = unit * k.captain_blocks
        rest = pool - unit * blocks
        crew = unit * (blocks - k.captain_blocks)
        self.cash -= pool
        self.share += cap
        self.reserve += rest
        self.j('fund_distributable', 'transfer', ('company.cash', -pool), ('company.distributable_pool', pool))
        self.j('divide_shares', 'division', ('company.distributable_pool', -pool), ('crew.distributed_shares', crew), ('captain.personal_share', cap),
               ('company.rounding_remainder', rest), ('company.rounding_remainder', -rest), ('company.common_reserve', rest))
        self.n['divisions'] += 1
        self.n['pool'] += pool
        self.n['stance_' + stance] += 1
        if stance == 'reward_one' and cap < k.stance['reward_one']['requires'][0]['captain_allocation_at_least']:
            stance = 'by_the_book'
        if stance in ('waive_half', 'waive_all'):
            x = cap - cap * k.stance[stance]['captain_share_kept_percent'] // 100
            self.share -= x
            self.j('divide_shares', 'captain_grant', ('captain.personal_share', -x), ('crew.distributed_shares', x))
            d = k.stance[stance]['open_grievance_severity_delta']
            for g in list(self.griev):
                if g[0] != 'grievance.unfit_captain':
                    g[2] += d + g[7]
                    if g[2] <= 0:
                        self.griev.remove(g)
        for g in self.griev:
            g[7] = 0                            # concealed_prize restore_and_waive: this was the division he spoke of
        self.fact(k.stance[stance]['fact'])
        if stance == 'reward_one':
            s = k.stance['reward_one']
            x = cap * s['gift_percent_of_captain_allocation'] // 100
            self.share -= x
            self.j('divide_shares', 'captain_grant', ('captain.personal_share', -x), ('crew.distributed_shares', x))
            self.cause = 'reward_one rival'
            here = [c for c in NAMED if self.on_duty(c)]
            who = self.rng.choice(here) if self.rand else min([c for c in ('crew.mercer', 'crew.shaw', 'crew.cole') if c in here] or here, key=lambda c: self.trust[c])
            self.nudge(who, s['beneficiary_trust'])
            if k.leads[who]:
                self.nudge(k.leads[who], s['beneficiary_cohort_trust'])
            riv = s['rivals'][who]
            self.nudge(riv, s['rival_trust'])
            gid, most = s['rival_grievance'], s['rival_grievance_severity_max']
            self.griev = [g for g in self.griev if g[:2] != [gid, who]]      # passed_over reward_them_too
            old = next((g for g in self.griev if g[:2] == [gid, riv]), None)
            if self.on_duty(riv) and (old is None or old[2] < most):
                self.grieve(gid, riv, s['rival_grievance_severity'])
                self.n['passed_over'] += 1
        if unit >= k.th['fat_division_unit_value']:
            self.fact('fact.fat_division')
        elif unit <= k.th['thin_division_unit_value']:
            self.fact('fact.thin_division')
        self.say('division: pool %d, captain %d, stance %s', pool, cap, stance)

    def outfit(self, items):
        """Buys the bill of this call, borrows when it falls short, and buys the rest."""
        k, prof, L = self.k, self.waters(), self.k.E['loans']
        watches = k.E['outfitting_hold']['planned_watches']
        self.fixed += self.buy(items, prof)
        more = self.shopping(self.pol['repair_target_percent'], watches)
        short = sum(self.price(u * p, prof) for _, u, p in more)
        if short > self.tune['borrow_when_short_above'] and self.debt() == 0 and (not self.rand or self.roll(self.tune['random_borrow_percent'])):
            amount = max([a for a in L['amounts'] if a <= short] or [L['amounts'][0]])
            owed = amount * (100 + L['interest_percent']) // 100
            self.debts.append([owed, L['due_port_calls']])
            self.cash += amount
            self.j('fees_and_debts', 'debt_create', ('company.cash', amount), ('company.debt_obligation', -owed), ('external.creditor', owed - amount))
            self.n['loans'] += 1
            self.fixed += self.buy(more, prof)

    def may_sail(self):
        """recovery.json departure_contract."""
        D = self.k.R['departure_contract']
        eat = ceil_div(self.crew, self.k.E['consumption']['crew_per_provision'])
        return not self.crippled() and self.provisions >= max(1, eat * D['provision_watches_at_least']) and self.crew >= D['crew_at_least'] and not self.arrested

    def collapses(self):
        """recovery.json port_moment: asked when the captain wants to depart, one state at a time."""
        k, D, prof = self.k, self.k.R['departure_contract'], self.waters()
        repair, watches = self.pol['repair_target_percent'], k.E['outfitting_hold']['planned_watches']
        for _ in range(GUARD):
            eat = ceil_div(self.crew, k.E['consumption']['crew_per_provision'])
            sid = None
            if self.crippled():
                sid = 'recovery.crippled'
            elif self.provisions < eat * D['provision_watches_at_least'] or self.provisions == 0:
                sid = 'recovery.starving'
            elif self.crew < D['crew_at_least']:
                sid = 'recovery.short_handed'
            elif self.powder < k.rec['recovery.no_powder']['trigger']['value'] and self.objective != 'errand' and not self.flags.get('dry_' + str(self.voyage)):
                self.flags['dry_' + str(self.voyage)] = True
                sid = 'recovery.no_powder'
            elif self.debt() >= k.rec['recovery.in_debt']['trigger']['value'] and not self.flags.get('owing_' + str(self.voyage)):
                self.flags['owing_' + str(self.voyage)] = True
                sid = 'recovery.in_debt'
            elif self.cash < k.rec['recovery.penniless']['trigger']['value'] and self.reserve < k.rec['recovery.penniless']['trigger']['value'] and not self.flags.get('poor_' + str(self.voyage)) and (self.pol.get('spends_nothing') or any(u for what, u, _ in self.shopping(self.tune['bare_repair_percent'], 1) if what not in ('powder', 'treat'))):
                self.flags['poor_' + str(self.voyage)] = True
                sid = 'recovery.penniless'
            if sid is None:
                return
            if self.recover(sid, 'port') is None:
                return
            self.fixed += self.buy(self.shopping(repair, watches), prof)
        self.n['lock'] += 1
        self.over = 'LOCK port'

    def leave(self):
        """DepartPort: collapses first, then what the crew see as the ship goes out, then the question of a challenge."""
        self.collapses()
        if self.over:
            return
        m, th = self.k.max, self.k.th
        low = min(self.hull * 100 // m['hull'], self.rigging * 100 // m['rigging'])
        if self.fixed >= th['ship_made_whole_points'] and low >= th['ship_made_whole_percent']:
            self.fact('fact.ship_made_whole')
        if low < th['sailed_broken_percent']:
            self.fact('fact.sailed_broken')
        self.check_acts()
        self.watch_politics()

    # -- voyages
    def proposals(self):
        """voyage.json route_generation: a hunt (or a lead), one earning choice, and a hunt in another region. Each names region and port."""
        k, plans = self.k, list(self.k.U['hunt_plans'])
        one, two = self.rng.sample(plans, 2)
        out = [('hunt', one), (self.rng.choices(list(k.slot2), list(k.slot2.values()))[0], self.rng.choice(plans)), ('hunt', two)]
        out = [(o, plan, self.rng.choice(k.region[plan]['ports'])) for o, plan in out]
        self.patrolled = [self.roll(min(90, 2 * self.stage()['patrol_percent_of_contacts'])) for _ in out]      # tag_rules: navy_patrol stands on the card
        for e in k.bound_scenes:                # guarantees: one card reaches the port that the due step of a leading arc waits for
            if e['speaker'] in self.leads and not self.seen[e['id']] and self.open_arc(e) and self.meets(e['eligible']) and not any(p in e['ports_any'] for _, _, p in out):
                i, port = next((i, p) for i, (_, plan, _) in enumerate(out) for p in k.region[plan]['ports'] if p in e['ports_any'])
                out[i] = out[i][:2] + (port,)
        return out

    def rewritten(self, offer):
        """Slot 1 becomes a lead as soon as flag.lead_known is true, slot 2 the creditor's errand after work_it_off. Region and port stay."""
        out, self.lead_tier = list(offer), None
        if self.flags.get('flag.lead_known'):
            tiers = self.k.U['hunt_plans'][out[0][1]]['tier_percent']
            self.lead_tier = self.rng.choices(list(tiers), list(tiers.values()))[0]
            out[0] = ('lead',) + out[0][1:]
        if self.flags.pop('next_objective', None):
            out[1] = ('errand',) + out[1][1:]
        return out

    def leave_prizes(self, everything=False):
        """AbandonPrize: the vessel is given up, her hands come back at once."""
        for x in [x for x in self.lots if x[3] is not None]:
            if everything or self.gives_her_up(x):
                self.lots.remove(x)
                self.j('liquidate', 'loss', ('ship.carried_prize', -x[0]), ('external.sea_loss', x[0]))
                self.n['abandoned_prizes'] += 1
                self.say('a prize worth %d is left behind, %d hands return', x[0], x[3])

    def gives_her_up(self, x):
        T = self.tune['prize_choice']
        if self.rand:
            return self.roll(self.tune['random_abandon_percent'])
        fight = T['fight_known'] if self.hunter_due or any(a[0] == 'contact' for a in self.agenda) else T['fight_unknown']
        w = self.w or self.k.policies['competent']['weights']
        buyer = 100 if self.level('sell_vessel', self.bound_for) else T['no_ship_buyer_percent']
        return w['money'] * (x[0] * buyer // 100 - x[1]) < w['crew'] * x[3] * fight / 100.0

    def choose_course(self):
        """Which of the three proposals this captain takes."""
        k, t, pol = self.k, self.tune, self.pol
        P = self.rewritten(self.offer or self.proposals())
        if self.first_run and self.voyage == 1:
            P = P[:1]                           # first_run.disclosure, founding port: one proposed voyage, a hunt
        if self.rand:
            mine = self.rng.choice(P)
        else:
            gap = k.threshold - self.fortune()
            want, plan, pct = pol['objective'], pol['plan'], self.hull * 100 // k.max['hull']
            if want == 'adaptive':
                poor = self.cash + self.reserve < t['adaptive_earn_when_money_below'] or self.voyage <= t['adaptive_earn_until_voyage']
                want = 'earn' if gap <= t['adaptive_escort_when_gap_at_most'] or pct < t['adaptive_escort_below_hull_percent'] or poor else 'hunt'
            if plan == 'adaptive':
                behind = self.voyage >= t['adaptive_bold_from_voyage'] and gap > t['adaptive_bold_when_gap_above']
                plan = 'cautious' if pct < t['adaptive_cautious_when_hull_percent'] or self.voyage == 1 else 'bold' if behind and pct >= t['adaptive_bold_when_hull_percent'] else 'balanced'
            if want == 'avoid' and k.E['captain_name_value_percent']['by_voyage'][min(self.voyage, 6) - 1] >= t['avoid_hunts_from_name_percent']:
                want = 'easy_prey'
            taste, waters, cond = t['objective_taste'][want], t['plan_taste'][plan], self.condition()

            def merit(q):
                o, waters_of, port = q
                x = taste.get(o, taste.get('other', 0)) - waters.index(waters_of) * t['waters_step'] + self.port_merit(port)
                if o == 'lead' and not all(self.would_fight(f, cond) for f in k.foes_of[self.lead_tier]):
                    x -= taste.get('lead', 0)                          # her tier is known, and she is too strong for the ship as she is
                return x
            mine = max(P, key=merit)
        (self.objective, self.plan, self.bound_for), self.offer = mine, None
        if self.objective == 'lead':
            self.flags['flag.lead_known'] = False
        # route tags: voyage.json route_generation.tag_draw and tag_rules
        T, tags = k.tag_draw, {'objective_' + self.objective}
        if self.objective in ('hunt', 'lead'):
            tags.add('merchant_lane')
        if self.objective == 'salvage':
            tags.add('wreck_ground')
        for _ in range(self.rng.randint(T['count']['min'], T['count']['max'])):
            tag = self.rng.choices(list(T['weights_percent']), list(T['weights_percent'].values()))[0]
            if not (tag == 'calm' and 'storm' in tags or tag == 'storm' and 'calm' in tags):
                tags.add(tag)
        if self.patrolled[P.index(mine)]:
            tags.add('navy_patrol')
        if self.objective == 'hunt' and self.roll(self.k.sim['protected_flag_percent']):
            tags.add('protected')
        self.tags, self.region = tags, k.region[self.plan]['id']

    def take_token(self, kind):
        """A forced outcome takes its token; a missing one becomes a debt for the next refill."""
        self.tokens[kind] -= 1
        self.mix[kind] += 1
        self.row.append(kind)

    def scheduler(self):
        """The token bag of voyage.json: draw without replacement, with rhythm filters."""
        light, f, row = ('quiet_command', 'systemic_observation'), self.k.filters, self.row

        def allowed(kind):
            same = f['same_type_in_a_row_max']
            if len(row) >= same and all(x == kind for x in row[-same:]):
                return False
            m = f['light_in_a_row_max']
            if kind in light and len(row) >= m and all(x in light for x in row[-m:]):
                return False
            m = f['major_in_a_row_max']
            return kind in light or len(row) < m or any(x in light for x in row[-m:])
        ids = [i for i in self.k.bag if allowed(i)]
        if not any(self.tokens[i] > 0 for i in ids):
            for i in self.tokens:
                self.tokens[i] += self.k.bag[i]
        w = [max(0, self.tokens[i]) for i in ids]
        return self.rng.choices(ids, w)[0] if sum(w) else ids[0]

    def petitions(self):
        """politics.json petition_rule: heard once at each severity, so an answered one returns only when it grows."""
        low = self.k.P['grievances']['petition_at_severity']
        return sorted((g for g in self.griev if g[2] >= low and g[2] > g[6] and not g[5] and g[0] != 'grievance.unfit_captain'), key=lambda g: -g[2])

    def ordinary_watch(self, last=False, left=9):
        """One Watch outcome. Pending politics goes first, then overdue scheduled items, then the token bag."""
        m = self.k.sim['minutes']
        many = self.k.filters.get('politics_in_a_row_max', 2)
        tired = len(self.row) >= many and all(x == 'crew_politics' for x in self.row[-many:])
        if self.chal and self.watch >= self.chal[0] or not tired and self.petitions():
            self.take_token('crew_politics')
            self.crew_scene()
            return
        late = next((a for a in self.agenda if a[3] <= self.watch and (a[0] != 'crew_scene' or self.fits(self.k.scenes[a[1]], 'sea'))), None)
        booked = next((a for a in self.agenda if a[0] == 'contact' and a[2] <= self.watch), None)
        if late:
            kind = 'crew_politics' if late[0] == 'crew_scene' else 'event_or_contact'
        elif self.pending and (last or self.sail_called) or self.hunter_due and left <= 1:
            kind = 'event_or_contact'
        else:
            kind = self.scheduler()
        self.take_token(kind)
        if kind == 'event_or_contact' and self.hunter_due and not late:
            self.hunter_due = False
            self.n['contacts'] += 1
            self.patrol(False)
        elif kind == 'event_or_contact':
            if booked and (late is None or late is booked):
                self.agenda.remove(booked)
                self.meeting(self.k.meetings[booked[1]])
            elif self.pending and not (late and late[0] == 'event') and (last or self.sail_called or self.roll(self.k.contact_when_drawn)):
                self.pending, self.met = False, True
                self.contact()
            else:
                self.event()
        elif kind == 'crew_politics':
            self.crew_scene()
        elif kind == 'quiet_command':
            self.minutes += m['quiet']
            self.quiet(last)
        else:
            self.minutes += m['observation']

    def quiet(self, last=False):
        """One captain command. Prices and effects: voyage.json captain_commands."""
        r, lim, k = self.k.E['sea_repair'], self.k.max, self.k
        cmd = k.commands
        fresh = lambda name: not self.flags.get((name, self.voyage)) and self.meets(cmd['command.' + name]['requires'])
        broken = self.hull * 100 < r['hull_ceiling_percent'] * lim['hull'] or self.rigging * 100 < r['hull_ceiling_percent'] * lim['rigging']
        sore = [g for g in self.griev if g[0] != 'grievance.unfit_captain' and not g[5] and g[2] >= self.tune['answer_from_severity']]
        hunting = self.objective in ('hunt', 'lead') and not self.met and not last
        open_now = [x for x, ok in (('search_for_sail', fresh('search_for_sail') and hunting), ('extra_ration', fresh('extra_ration')), ('answer_grievance', fresh('answer_grievance') and sore),
                                    ('repair_at_sea', broken), ('rest_hands', fresh('rest_hands')), ('end_watch', True)) if ok]
        if self.rand:
            pick = self.rng.choice(open_now)
        else:
            spare = self.provisions - ceil_div(self.crew, k.E['consumption']['crew_per_provision']) * 2
            wanted = {'extra_ration': (self.uneasy() or self.word_needs('fact.extra_ration')) and spare >= 5, 'search_for_sail': self.pol['objective'] != 'avoid' and self.condition() != 'broken' and spare >= 2,
                      'answer_grievance': True, 'repair_at_sea': True, 'rest_hands': self.readiness <= lim['readiness'] - 3, 'end_watch': True}
            pick = next(x for x in open_now if wanted[x])
        self.flags[pick, self.voyage] = True
        self.n['command_' + pick] += 1
        self.cause = 'command.' + pick
        if pick == 'search_for_sail':
            self.apply(cmd['command.search_for_sail']['effects'])
            if not self.pending and self.roll(self.k.sim['search_adds_contact_percent']):
                self.pending = True
            self.sail_called = self.pending
        elif pick == 'extra_ration':
            self.apply(cmd['command.extra_ration']['effects'])
            self.ease('grievance.empty_stores')
        elif pick == 'answer_grievance':
            self.resolve_grievance(max(sore, key=lambda g: g[2]))
        elif pick == 'repair_at_sea':
            if self.on_duty('crew.cole'):
                self.hull = max(self.hull, min(self.hull + r['hull_per_quiet_watch'], lim['hull'] * r['hull_ceiling_percent'] // 100))
            self.add('rigging', r['rigging_per_quiet_watch'])
            self.ease('grievance.neglected_ship', k.gdef['grievance.neglected_ship']['sea_repair_severity_delta'])
        elif pick == 'rest_hands':
            self.apply(cmd['command.rest_hands']['effects'])
        else:
            self.add('readiness', r['end_watch_readiness'])

    def port_merit(self, p):
        """What a careful captain sees in the services of an arrival port."""
        W = self.tune['port_choice']
        x = sum(W[s] * self.level(s, p) for s in ('repair', 'careen', 'sell_cargo', 'powder'))
        return x + (W['bribe'] if self.level('bribe', p) and self.stage()['index'] >= (self.pol['bribe_from_stage'] or 9) else 0) - (W['no_buyer'] if not self.level('sell_cargo', p) else 0)

    def sail(self):
        k = self.k
        self.voyage += 1
        brake = k.C['farming_brake']
        if self.ready_at is not None and self.ready_at < self.voyage and self.fortune() >= k.threshold:
            lst = brake['extra_voyage_delta']
            self.press(lst[self.extra_done] if self.extra_done < len(lst) else brake['beyond_list'], 'extra voyage')
            self.extra_done += 1
            self.fact('fact.overlong_cruise')
        elif self.voyage >= brake['late_voyage_from']:
            self.press(brake['late_voyage_delta'], 'late voyage')
            if self.voyage >= (brake['late_voyage_fact_from'] or 99):
                self.fact('fact.overlong_cruise')
        self.choose_course()
        w = k.U['structure']['watches_per_voyage_weights']
        watches = k.U['learning_voyage']['watches'] if self.voyage == 1 else int(self.rng.choices(list(w), list(w.values()))[0])
        ob = k.objectives[self.objective]
        hunted = self.stage()['index'] >= brake['unavoidable_hunter_from_stage']
        low = (self.voyage > 1 and not hunted and self.objective not in ('hunt', 'lead') and self.level('lie_low') > 0 and self.pressure >= self.tune['lie_low_from_pressure']
               and (not self.rand or self.roll(self.tune['random_lie_low_percent'])))
        if low:
            self.press(k.sink['lie_low']['delta'], 'lay low')
            watches = min(k.V['run_shape']['watches_per_voyage']['max'], watches + k.sink['lie_low']['cost']['watches'])
        planned = not low and self.roll(ob['contact_percent'])
        self.hunter_due = hunted and brake['unavoidable_hunter_is_extra']          # the blockade's patrol comes on top of the voyage's own contact
        self.pending, self.met, self.sail_called = planned or hunted and not self.hunter_due, False, False
        self.must_patrol, self.fee_lost, self.fought = hunted and not self.hunter_due, False, False
        self.leave_prizes()
        self.say('sails: %s/%s, %d watches, hull %d, stores %d, bound for %s', self.objective, self.plan, watches, self.hull, self.provisions, self.bound_for[5:])
        self.row = []
        self.owe_harrow(self.voyage, watches)
        script = k.V['first_run']['voyage_1']['outcomes'] if self.first_run and self.voyage == 1 else None
        if script:                              # the tutorial: a hunt whose four outcomes are fixed
            self.objective, watches = k.V['first_run']['voyage_1']['objective'], len(script)
        for i in range(1, watches + 1):
            self.tick()
            if script:
                self.lesson(script[i - 1])
            else:
                self.ordinary_watch(i == watches, watches - i)
            if self.over:
                return
            self.promises_by_state()
            self.silence_check()
            self.watch_politics()
            if self.crippled():
                x = self.recover('recovery.crippled', 'sea')
                if x and x.get('ends_voyage'):
                    break
            if self.provisions == 0:
                x = self.recover('recovery.starving', 'sea')
                if x and x.get('ends_voyage'):
                    break
        if ob['income'] and not self.fee_lost:
            fame = k.E['captain_name_value_percent']
            pay = min(fame['hired_work_at_most'], fame['by_voyage'][min(self.voyage, len(fame['by_voyage'])) - 1])
            self.coin += self.rng.randint(ob['income']['min'], ob['income']['max']) * pay // 100
        self.extra_act = self.objective == 'travel'

    def lesson(self, kind):
        """voyage.json first_run.voyage_1: one written event and one soft ship of the pool first_run, a quiet Watch, an observation."""
        k = self.k
        self.take_token('event_or_contact' if kind in ('authored_event', 'naval_contact') else kind)
        if kind == 'authored_event':
            self.event(next(e for e in k.written.values() if e['pool'] == k.V['first_run']['voyage_1']['event_pool']))
        elif kind == 'naval_contact':
            c = next(c for c in k.meetings.values() if c['pool'] == k.V['first_run']['voyage_1']['contact_pool'])
            self.met, self.pending = True, False
            self.contact(c)
        elif kind == 'quiet_command':
            self.minutes += k.sim['minutes']['quiet']
            self.quiet(True)
        else:
            self.minutes += k.sim['minutes']['observation']

    def owe_harrow(self, voyage, watches):
        """voyage.json event_selector.harrow_return: from its due voyage on the event is a scheduled one."""
        for r in self.k.harrow:
            if self.flags.get(r['flag']) and voyage >= r['due_voyage'] and not self.seen[r['event']] and not any(a[1] == r['event'] for a in self.agenda):
                self.agenda.append(('event', r['event'], self.watch + 1, self.watch + max(1, watches - 1)))

    def can_settle(self):
        k = self.k
        return (self.fortune() >= k.threshold and self.voyage >= k.U['structure']['settlement_opens_after_voyages'] and self.chal is None
                and not self.matured() and self.debt() + sum(c for c, _ in self.claims) <= self.cash + self.reserve
                and (self.meets(k.ambition['settlement_requires']) or self.fortune() >= k.full_threshold))

    def seek_pardon(self):
        """port_action.seek_pardon, only for policies that use it: just before the account is closed."""
        P, cost = self.k.sink['seek_pardon'], self.k.sink['seek_pardon']['cost']['captain_share']
        lim = P['conditions']
        want = self.pol.get('seeks_pardon')
        if not want or want == 'random' and not self.roll(self.tune['random_court_percent']) or self.flags.get('pardon_used') or self.acts <= 0 or self.share < cost or self.fortune() - cost < self.k.threshold:
            return
        if self.voyage >= lim['voyage_at_least'] and self.stage()['index'] <= lim['stage_at_most']:
            self.flags['pardon_used'] = self.flags['flag.pardon_held'] = True
            self.acts -= 1
            self.spend_share(cost, 'external.port_fees')
            self.press(P['delta'], 'pardon')
            self.fact('fact.pardon_talks')
            self.n['pardons'] += 1

    def ready_to_close(self):
        """The settle screen shows the trust the audit asks for. A thinking captain pays Rooke once more when that is enough, and waits when a failed
        audit would cost him the threshold."""
        C = self.k.E['concealment']
        if self.rand or not self.audit_fails():
            return True
        h = C['hush_money']
        price = h['price_per_evidence'] * self.evidence
        if self.dead != 'crew.rooke' and self.trust['crew.rooke'] + h['trust_with_rooke'] >= self.audit_need() and self.fortune() - price >= self.k.threshold and self.pay_rooke():
            return True
        return self.share >= self.k.threshold

    def settle(self):
        """SettleAccounts, run.json settlement.steps 1-7. Returns False when the audit stops it."""
        k = self.k
        self.minutes += k.sim['minutes']['settlement']
        self.leave_prizes(everything=True)      # step 1: what this port does not buy stays here
        owed = self.debt()
        if owed:
            x = min(self.cash, owed)
            y = owed - x
            self.cash -= x
            self.reserve -= y
            if y:
                self.j('close_settlement', 'transfer', ('company.common_reserve', -y), ('company.cash', y))
            self.j('fees_and_debts', 'debt_repay', ('company.cash', -owed), ('company.debt_obligation', owed))
            self.debts = []
        self.pay_claims(everything=True)
        if self.audit_fails():
            self.expose()
            back = self.hoard
            self.hoard = 0
            self.cash += back
            self.j('fees_and_debts', 'restitution', ('captain.concealed_hoard', -back), ('company.cash', back))
            self.ease('grievance.concealed_prize', k.E['concealment']['exposure']['restitution_severity_delta'])
            self.say('settlement audit failed')
            if self.share < k.threshold:        # stop_rule
                self.n['audit_broke_settlement'] += 1
                return False
        if self.hoard:                          # step 5; step 4 needs an account that can be divided, and table() has divided every one
            self.j('close_settlement', 'personal_spend', ('captain.concealed_hoard', -self.hoard), ('captain.personal_share', self.hoard))
            self.share += self.hoard
            self.hoard = 0
        self.ease('grievance.overlong_cruise')
        pay = self.roll(self.tune['random_pay_percent']) if self.rand else self.pol['pay_grievances']
        self.closing = True
        self.last_arcs()                        # step 6: the waiting third step of a lead, every open grievance once, then every open promise once
        for g in list(self.griev):
            if g in self.griev and g[0] != 'grievance.unfit_captain' and not g[5]:
                self.hear(g, pay)
        self.close_promises()
        self.buy(self.shopping(100, k.U['final_voyage']['watches']), self.waters())      # step 7: no careening, no captain action
        self.closing = False
        return True

    def pick_exit(self):
        k, X = self.k, self.k.U['final_voyage']['exits']
        ok = [key for key in X if self.meets(k.exits[key]['requires']) and self.share >= X[key]['share_cost']]
        if not ok:                              # voyage.json final_voyage.exit_offer_rule
            spare = k.V['final_voyage']['exit_fallback']
            self.press(spare['pressure_delta'], 'no exit open')
            return spare['exit']
        if self.rand:
            return self.rng.choice(ok)

        ec = self.tune['exit_choice']

        def merit(key):
            x, stage = X[key], self.stage()
            p = clamp(self.pressure + x['pressure_delta'], 0, k.C['bounds']['max'])
            fv = k.stage_of[p]['final_voyage']
            fights = max(k.U['final_voyage']['hunters_minimum'], fv['hunters'] + x['hunters_delta'])
            return -fights * ec['hunter'] - fv['opening_fire']['hull'] * ec['hull_point'] - x['share_cost'] * ec['share_point'] + x['objector_trust'] - x.get('hull_wear', 0) * ec['hull_point']
        return max(ok, key=merit)

    def final(self):
        k, F = self.k, self.k.U['final_voyage']
        self.voyage += 1
        self.flags.pop('final_failed', None)
        key = self.pick_exit()
        x, content = F['exits'][key], k.exits[key]
        if x['share_cost']:
            self.spend_share(x['share_cost'], 'external.port_fees')
        self.press(x['pressure_delta'], key)
        self.cause = 'final exit'
        for who, d in ((content.get('objector'), x['objector_trust']), (content.get('champion'), x['champion_trust'])):
            if who:
                self.nudge(who, d)
        self.hull = max(1, self.hull - x.get('hull_wear', 0))
        fv = self.stage()['final_voyage']
        hunters = max(F['hunters_minimum'], fv['hunters'] + x['hunters_delta'])
        self.say('FINAL VOYAGE by %s, hunters %d, share %d', key, hunters, self.share)
        yes, no, mid = self.count(self.ballots(self.challenger()))
        self.n['closing_warning'] = int((no + mid) * 2 > yes + no + mid)      # confidence_test.closing_warning: the confirmation says that a rival could win today
        self.objective, self.n['final_tries'] = 'final', self.n['final_tries'] + 1
        fire = {x: v * k.diff['opening_fire_percent'] // 100 for x, v in fv['opening_fire'].items()}
        watches = F['watches'] + x['watches_delta']
        script = ['temptation'] + [None] * max(0, watches - 2 - hunters) + ['hunter'] * hunters + ['confidence']
        self.owe_harrow(99, 2)                   # the event is due in every voyage that comes after its own
        if None not in script and any(self.flags.get(r['flag']) and not self.seen[r['event']] for r in k.harrow):
            script.insert(1, None)                # the return needs one authored_event slot
        self.row = []
        for step in script:
            self.tick()
            if step == 'temptation':
                mode = self.pol['temptation']
                take = mode == 'accept' or mode == 'random' and self.roll(self.tune['random_temptation_percent'])
                self.mix['event_or_contact'] += 1
                if take:
                    self.n['contacts'] += 1
                    if F['temptation']['taking_her_spoils_the_ambush']:
                        fire = {'hull': 0, 'rigging': 0}
                    self.battle(F['temptation']['tier'], self.rng.choice(k.foes_of[F['temptation']['tier']]), 'battle', 100, 'either', True)
                else:
                    self.fact(F['temptation']['refused'])
            elif step == 'hunter':
                self.mix['event_or_contact'] += 1
                self.n['contacts'] += 1
                self.hull, self.rigging = max(1, self.hull - fire['hull']), max(0, self.rigging - fire['rigging'])
                fire = {'hull': 0, 'rigging': 0}
                self.patrol(True)
            elif step == 'confidence':
                self.confidence_test()
            else:
                self.pending = False
                if any(a[1] == r['event'] for a in self.agenda for r in k.harrow):      # owed: it takes the slot before anything else
                    self.take_token('event_or_contact')
                    self.event()
                else:
                    self.ordinary_watch()
            if self.over or self.flags.get('final_failed'):
                return
            if self.crippled():
                self.recover('recovery.crippled', 'sea')
            if self.provisions == 0:
                self.recover('recovery.starving', 'sea')
        self.over = 'victory'
        self.say('LANDFALL. Victory with share %d', self.share)

    def confidence_test(self):
        k, F = self.k, self.k.U['final_voyage']
        self.mix['crew_politics'] += 1
        self.n['crew_scenes'] += 1
        self.minutes += k.sim['minutes']['crew_scene']
        yes, no, mid = self.count(self.ballots(self.challenger()))
        if (no + mid) * 2 > yes + no + mid:
            if self.votes_left() > 0:
                self.n['final_votes'] += 1
                self.hold_vote()
            else:
                c = F['confidence_test']['no_vote_left_cost_share_percent']
                self.spend_share(self.share * c // 100, 'crew.distributed_shares')
        else:
            self.play_scene(self.pick_scene('final'))

    def play(self):
        k = self.k
        prof = k.E['regions']['profiles']['home_waters']
        self.buy(self.shopping(self.pol['repair_target_percent'], k.E['outfitting_hold']['planned_watches']), prof)
        dog = k.U['acceptance']['watchdog_voyages']
        quits = k.pages['pays_from_voyages_completed']
        while not self.over:
            if self.voyage >= dog:
                self.over = 'WATCHDOG'
                break
            self.sail()
            if self.over:
                break
            self.port()
            while not self.over:
                if not self.may_sail():         # he asks to depart, answers the collapse, and the port call goes on
                    self.collapses()
                if self.over or not self.closes() or not self.settle():
                    break
                self.final()
                if self.over or not self.flags.get('final_failed'):
                    break
                self.port()
            if self.over:
                break
            if self.voyage == quits and self.fortune() < k.threshold:
                self.n['late_poor'] = 1
            if self.voyage >= quits and self.fortune() < k.threshold and self.pol.get('abandons_late'):
                self.over = 'abandoned'         # progression.json between_runs.abandoned_run: his pages count, and it is no loss
                break
            self.leave()
        return self

    def closes(self):
        """Does the captain send SettleAccounts in this port call?"""
        if not self.can_settle():
            return False
        if self.ready_at is None:
            self.ready_at = self.voyage
            self.n['reached'] = 1
        extra = self.pol['extra_voyages']
        if not (self.roll(self.tune['random_settle_percent']) if extra is None else self.extra_done >= extra):
            return False
        if not self.ready_to_close():
            return False
        if self.rand or not self.audit_fails():      # with a failed audit ahead the share alone must reach the threshold
            self.seek_pardon()
        return True


class Memory:
    """What one profile remembers between its runs: voyage.json event_selector and crew_scene_selector, characters.json lead_rule, origin.json notes.selection."""

    def __init__(self):
        self.past, self.ever, self.last, self.older, self.origin, self.leads = [], set(), set(), set(), None, []

    def add(self, run):
        self.past.append({x for x, n in run.seen.items() if n and '.' in x})
        self.ever |= self.past[-1]
        self.last = self.past[-1]
        self.older = set().union(*self.past[-3:-1])
        self.origin, self.leads = run.origin, list(run.leads)


def ledger_check(run, legal, accounts_rules):
    """Replays the journal of an audited run. Raises on any broken rule."""
    bal = collections.Counter(run.start_accounts)
    for stage, kind, posts in run.audit:
        if sum(d for _, d in posts) != 0:
            raise AssertionError('unbalanced %s %s %s' % (stage, kind, posts))
        ok = legal.get(stage, {}).get(kind)
        if ok is None or any(a not in ok for a, d in posts if d):
            raise AssertionError('illegal path %s x %s: %s' % (stage, kind, posts))
        if kind in ('division', 'settlement') and any(a == 'captain.personal_share' and d < 0 for a, d in posts):
            raise AssertionError('division took back personal share')
        for a, d in posts:
            bal[a] += d
        for a, d in posts:
            r = accounts_rules[a]
            if r['normal_balance'] == 'debit' and bal[a] < 0:
                raise AssertionError('negative %s after %s %s' % (a, stage, kind))
            if r['normal_balance'] == 'credit' and bal[a] > 0:
                raise AssertionError('wrong side %s' % a)
    want = {'company.cash': run.cash, 'company.common_reserve': run.reserve, 'captain.personal_share': run.share,
            'captain.concealed_hoard': run.hoard, 'company.debt_obligation': -run.debt(), 'company.distributable_pool': 0,
            'company.rounding_remainder': 0, 'crew.injury_compensation': 0, 'ship.carried_cargo': sum(x[0] for x in run.lots if x[3] is None),
            'ship.carried_prize': sum(x[0] for x in run.lots if x[3] is not None)}
    for a, v in want.items():
        if bal[a] != v:
            raise AssertionError('%s closes at %s, state says %s' % (a, bal[a], v))


def ledger_rules(k):
    base = json.load(open(os.path.join(ROOT, k.E['ledger_extension']['extends']), encoding='utf-8'))
    acc = dict(base['accounts'])
    acc.update(k.E['ledger_extension']['accounts'])
    legal = {s: {kk: set(a) for kk, a in v.items()} for s, v in base['legal_stage_kind_accounts'].items()}
    for s, v in k.E['ledger_extension']['legal_stage_kind_accounts'].items():
        for kk, a in v.items():
            legal[s][kk] = legal[s].get(kk, set()) | set(a)
    return legal, acc


# ------------------------------------------------------------------- batches
CHOICES = ['prize_keep', 'prize_strip', 'prize_scuttle', 'prize_release', 'order_tend_wounded', 'order_stop_leaks', 'order_clear_and_reload', 'vessel_unsold', 'abandoned_prizes',
           'treated', 'thin', 'last_word', 'words_bought', 'promises', 'promises_broken']      # how often per run
PROFILE = 4         # so many runs in a row belong to one profile and remember each other; batches never cut a profile
_RULES = {}


def played(k, policy, i, seed, memory, first_run=False, **more):
    """Run number i of a seed, with what its profile remembers. The memory goes on to the next run."""
    r = Run(k, policy, random.Random(seed * 1000003 + i), memory=memory, first_run=first_run, **more).play()
    r.reread = sum(1 for x in r.seen if x in memory.last and r.seen[x] and x.startswith('scene.')), sum(1 for x in r.seen if r.seen[x] and x.startswith('scene.'))
    memory.add(r)
    return r


def batch(job):
    policy, start, count, seed, difficulty, ambition, combat, audit, override, causes, first_run = job
    key = (difficulty, ambition, combat, json.dumps(override, sort_keys=True))
    if key not in _RULES:
        _RULES[key] = Rules(difficulty, ambition, combat)
        for p, change in (override or {}).items():
            base = dict(_RULES[key].policies[change.get('inherits', p)])
            base.update(change)
            _RULES[key].policies[p] = base
    k = _RULES[key]
    legal, acc = ledger_rules(k)
    rows = []
    for i in range(start, start + count):
        if i % PROFILE == 0 or first_run:
            memory = Memory()
        r = played(k, policy, i, seed, memory, first_run, audit=i < audit)
        if r.audit is not None:
            ledger_check(r, legal, acc)
        n = r.n
        rows.append((r.over, r.voyage, r.watch, n['contacts'], n['full_combats'], n['votes'], n['surrenders'], n['crew_scenes'],
                     r.ready_at or 0, r.pressure, r.share, r.minutes, n['recovery'], n['prizes'], n['exposed'], n['crisis'],
                     n['final_tries'], n['warnings'], n['divisions'], n['pool'], n['final_votes'], n['concealed'], n['audit_broke_settlement'], n['lock'],
                     r.mix['event_or_contact'], r.mix['quiet_command'], r.mix['systemic_observation'], r.mix['crew_politics'],
                     1 if n['reached'] else 0, n['empty_early'], n['named_hit'], n['named_dead'], n['warned_early'], n['closing_warning'], n['late_poor'], r.reread if i % PROFILE else (0, 0),
                     (n['first_word_kept'], n['first_word_broken']), [n[x] for x in CHOICES], r.loss, dict(r.blame) if causes and r.over == 'deposed_by_vote' else None))
    return rows


FIELDS = ['over', 'voyages', 'watches', 'contacts', 'combats', 'votes', 'surrenders', 'scenes', 'ready_at', 'pressure', 'share', 'minutes',
          'recovery', 'prizes', 'exposed', 'crisis', 'final_tries', 'warnings', 'divisions', 'pool', 'final_votes', 'concealed', 'audit_broke', 'lock',
          'm_event', 'm_quiet', 'm_obs', 'm_crew', 'reached', 'empty_early', 'named_hit', 'named_dead', 'warned_early', 'closing', 'late_poor', 'reread', 'first_word', 'choices', 'loss', 'blame']
FX = {f: i for i, f in enumerate(FIELDS)}


def many(pool, policy, runs, a, override=None, difficulty=None, ambition=None, causes=False, combat=None, first_run=False):
    step = max(1, runs // (a.workers * 4 * PROFILE)) * PROFILE
    jobs = [(policy, s, min(step, runs - s), a.seed, difficulty or a.difficulty, ambition or a.ambition, combat or a.combat, a.audit, override, causes, first_run) for s in range(0, runs, step)]
    rows = []
    for part in (pool.imap(batch, jobs) if pool else map(batch, jobs)):
        rows.extend(part)
    return rows


def pct(x, n):
    return 100.0 * x / n if n else 0.0


def summary(rows):
    n = len(rows)
    c = collections.Counter(r[0] for r in rows)
    win = [r for r in rows if r[0] == 'victory']
    lose = n - len(win)
    s = {'runs': n, 'win': pct(len(win), n), 'sunk': pct(c['sunk_in_combat'], n), 'deposed': pct(c['deposed_by_vote'], n),
         'abandoned': pct(c['abandoned'], n), 'other': n - len(win) - c['sunk_in_combat'] - c['deposed_by_vote'] - c['abandoned'],
         'sunk_of_losses': pct(c['sunk_in_combat'], lose), 'deposed_of_losses': pct(c['deposed_by_vote'], lose), 'locks': sum(r[FX['lock']] for r in rows)}
    if win:
        v = sorted(r[1] for r in win)
        s['median_voyages'] = statistics.median(v)
        s['inside_5_7'] = pct(sum(1 for x in v if 5 <= x <= 7), len(v))
        s['win_voyages'] = dict(sorted(collections.Counter(v).items()))
        for f in ('watches', 'contacts', 'combats', 'scenes', 'minutes', 'pressure', 'share'):
            s['win_' + f] = statistics.mean(r[FX[f]] for r in win)
        s['win_minutes_median'] = statistics.median(r[FX['minutes']] for r in win)
    for f in ('votes', 'surrenders', 'recovery', 'prizes', 'exposed', 'crisis', 'warnings', 'reached', 'contacts', 'combats', 'concealed', 'audit_broke', 'final_votes'):
        s['mean_' + f] = statistics.mean(r[FX[f]] for r in rows)
    s['any_vote'] = pct(sum(1 for r in rows if r[FX['votes']]), n)
    s['warned_early'] = pct(sum(1 for r in rows if r[FX['warned_early']]), n)          # R10: a challenge warning by voyage 6
    s['any_warning'] = pct(sum(1 for r in rows if r[FX['warnings']]), n)
    s['closing_warning'] = pct(sum(1 for r in rows if r[FX['closing']]), max(1, sum(1 for r in rows if r[FX['final_tries']])))      # of the runs that closed the account
    late = [r for r in rows if r[FX['late_poor']]]                                     # below the threshold after voyage 7, and how many of those still won
    s['late_poor'], s['late_poor_win'] = pct(len(late), n), pct(sum(1 for r in late if r[0] == 'victory'), len(late))
    s['reread'] = pct(sum(r[FX['reread']][0] for r in rows), max(1, sum(r[FX['reread']][1] for r in rows)))      # crew scenes already read in the run before
    kept, broken = (sum(r[FX['first_word']][i] for r in rows) for i in (0, 1))
    s['first_word_given'], s['first_word_broken'] = pct(kept + broken, n), pct(broken, kept + broken)
    s['two_votes'] = pct(sum(1 for r in rows if r[FX['votes']] > 1), n)
    s['named_hurt_runs'] = pct(sum(1 for r in rows if r[FX['named_hit']]), n)          # runs in which one of the five was hit, and in which one died
    s['named_dead_runs'] = pct(sum(1 for r in rows if r[FX['named_dead']]), n)
    for i, x in enumerate(CHOICES):
        s['mean_' + x] = statistics.mean(r[FX['choices']][i] for r in rows)
    s['max_votes'] = max(r[FX['votes']] for r in rows)
    s['max_voyages'] = max(r[1] for r in rows)
    s['long'] = pct(sum(1 for r in rows if r[1] >= 9), n)          # runs of nine voyages or more
    m = [sum(r[FX[f]] for r in rows) for f in ('m_event', 'm_quiet', 'm_obs', 'm_crew')]
    s['mix'] = [round(100.0 * x / max(1, sum(m)), 1) for x in m]
    return s


def show(name, s):
    print('%-17s win %5.1f  sunk %5.1f  deposed %5.1f  other %d | losses sunk/deposed %2.0f/%2.0f | win voyages %s in5-7 %5.1f%% | votes any %4.1f two %4.1f | surr %.2f crisis %.2f contacts %.1f combats %.1f | reach %4.1f%% | warned by 6 %4.1f%% | max voyages %d' % (
        name, s['win'], s['sunk'], s['deposed'], s['other'], s['sunk_of_losses'], s['deposed_of_losses'], s.get('median_voyages', '-'), s.get('inside_5_7', 0),
        s['any_vote'], s['two_votes'], s['mean_surrenders'], s['mean_crisis'], s['mean_contacts'], s['mean_combats'], 100 * s['mean_reached'], s['warned_early'], s['max_voyages']))


def causes(name, rows, k):
    """How a policy loses: the scene of each loss, and which deeds had cost the most votes before a deposition."""
    n = len(rows)
    print('\n%s: %d runs, %.1f%% won' % (name, n, pct(sum(r[0] == 'victory' for r in rows), n)))
    for over in ('sunk_in_combat', 'deposed_by_vote'):
        L = [r for r in rows if r[0] == over]
        print('%s: %d (%.1f%% of runs), voyage %s, threshold reached before in %.0f%%' % (
            over, len(L), pct(len(L), n), dict(sorted(collections.Counter(r[1] for r in L).items())), pct(sum(r[FX['reached']] for r in L), len(L))))
        for part in (0, 1):
            for what, c in collections.Counter(r[FX['loss']][part] for r in L).most_common(8):
                print('  %5.1f%%  %s' % (pct(c, len(L)), what))
            print('  --')
    for what, L in (('won', [r for r in rows if r[0] == 'victory']), ('lost after reaching the threshold', [r for r in rows if r[0] != 'victory' and r[FX['reached']]]),
                    ('lost before reaching it', [r for r in rows if r[0] != 'victory' and not r[FX['reached']]])):
        if L:
            print('%-34s %5.1f%% of runs | of the first five voyages %.2f brought nothing | %.1f prizes, %.1f full battles' % (
                what, pct(len(L), n), statistics.mean(r[FX['empty_early']] for r in L), statistics.mean(r[FX['prizes']] for r in L), statistics.mean(r[FX['combats']] for r in L)))
    L = [r for r in rows if r[0] == 'deposed_by_vote']
    tot = collections.Counter()
    for r in L:
        tot.update(r[FX['blame']])
    whole = sum(tot.values())
    print('votes put at risk before a deposition, average %.0f per run; top causes:' % (whole / max(1, len(L))))
    for what, c in tot.most_common(16):
        print('  %5.1f%%  %-34s in %4.1f%% of depositions' % (pct(c, whole), what, pct(sum(what in r[FX['blame']] for r in L), len(L))))


def validate(k):
    """Cross-file checks. Returns a list of problems."""
    bad = []
    facts = set(k.facts)
    gs = set(k.gdef)
    for f in k.P['facts']:
        for lang in ('tr', 'en'):
            if not f['name'].get(lang):
                bad.append('fact without %s name: %s' % (lang, f['id']))
        if f.get('grievance') and f['grievance'] not in gs:
            bad.append('unknown grievance in ' + f['id'])
    if len(facts) < 30:
        bad.append('fewer than 30 facts')
    for g in k.P['grievances']['definitions']:
        if len(g['resolutions']) < (1 if g['id'] == 'grievance.unfit_captain' else 2):
            bad.append('grievance with too few exits: ' + g['id'])
    top = k.C['bounds']['max']
    last = -1
    for s in k.C['stages']:
        if s['from'] != last + 1:
            bad.append('pressure stages do not join at ' + s['id'])
        last = s['to']
    if last != top or len(k.C['stages']) != 5:
        bad.append('pressure stages do not cover 0-%d in five steps' % top)

    def effects(e, where):
        if e['op'] not in EFFECT_OPS:
            bad.append('unknown op %s in %s' % (e['op'], where))
        if e['op'] == 'fact' and e['id'] not in facts:
            bad.append('unknown fact %s in %s' % (e['id'], where))
    if k.word['promise'] not in k.word_rules:
        bad.append('no rule keeps the promise of give_your_word')
    for st in k.R['states']:
        for place in st['places']:
            here = [x for x in st['exits'] if x['place'] in (place, 'any')]
            if len(here) < 2:
                bad.append('%s has fewer than two exits at %s' % (st['id'], place))
            if not any(not x['requires'] for x in here):
                bad.append('%s has no unconditional exit at %s' % (st['id'], place))
        for x in st['exits']:
            for e in x['effects']:
                effects(e, st['id'])
            costly = any(e.get('delta', 0) < 0 or (e.get('target') == 'company.debt' and e['delta'] > 0) or (e['op'] == 'pressure' and e['delta'] > 0) or e['op'] == 'fact' for e in x['effects'])
            if not costly:
                bad.append('free exit %s/%s' % (st['id'], x['id']))
    for e in list(k.written.values()) + list(k.scenes.values()):
        for o in e['options']:
            for x in o['effects'] + o.get('risk', {}).get('effects', []):
                if x['op'] not in EFFECT_OPS:
                    bad.append('unknown op %s in %s' % (x['op'], e['id']))
                if x['op'] == 'promise' and x['id'] not in k.word_rules and not any(y['op'] == 'resolve_promise' and y['id'] == x['id'] for f in list(k.written.values()) for q in f['options'] for y in q['effects']) \
                        and not any(y['op'] == 'resolve_promise' and y['id'] == x['id'] for c in k.meetings.values() for z in c['outcomes'].values() for y in z['effects']):
                    bad.append('no rule keeps %s (%s)' % (x['id'], e['id']))
    if sum(k.U['watch_mix_percent'].values()) != 100:
        bad.append('watch mix is not 100')
    vb = {c['claimant_id']: c['blocks'] for c in k.E['share_blocks']['claimants']}
    if any(vb[c] != k.blocks[c] for c in NAMED + COHORTS):
        bad.append('vote blocks and share blocks differ')
    for a in ('conceal', 'waive_half', 'waive_all', 'by_the_book', 'reward_one'):
        if a not in k.stance:
            bad.append('missing stance ' + a)
    return bad


def recovery_proof(k):
    """Every combination of the seven states, worst values, only unconditional exits."""
    R = k.R
    worst, fine = R['proof']['worst_values'], R['proof']['healthy_values']
    drops = {'recovery.starving': ['ship.provisions', 'ship.readiness'], 'recovery.short_handed': ['ship.crew'], 'recovery.penniless': ['company.cash', 'company.reserve'],
             'recovery.in_debt': ['company.debt'], 'recovery.no_powder': ['ship.powder'], 'recovery.arrested': [], 'recovery.crippled': ['ship.hull', 'ship.rigging']}
    ids = R['resolution_order']
    D = R['departure_contract']
    cases = longest = 0
    for mask in range(1, 2 ** len(ids)):
        active = [s for i, s in enumerate(ids) if mask >> i & 1]
        for place in ('port', 'sea'):
            if place == 'sea' and not any('sea' in k.rec[s]['places'] for s in active):
                continue
            for pick in range(3):
                run = Run(k, 'competent', random.Random(mask * 10 + pick))
                vals = dict(fine)
                for s in active:
                    for p in drops[s]:
                        vals[p] = worst[p]
                for p, a in SHIP.items():
                    setattr(run, a, vals[p])
                run.cash, run.reserve, run.share, run.pressure = vals['company.cash'], vals['company.reserve'], vals['captain.share'], vals['pressure.value']
                run.debts = [[vals['company.debt'], 1]] if vals['company.debt'] else []
                run.arrested = 'recovery.arrested' in active
                steps, used, where = 0, collections.Counter(), place
                while True:
                    eat = ceil_div(run.crew, k.E['consumption']['crew_per_provision'])
                    state = None
                    if run.arrested and where == 'port':
                        state = 'recovery.arrested'
                    elif run.crippled():
                        state = 'recovery.crippled'
                    elif run.provisions < eat:
                        state = 'recovery.starving'
                    elif where == 'sea':
                        where = 'port'
                        continue
                    elif run.crew < D['crew_at_least']:
                        state = 'recovery.short_handed'
                    elif run.powder < k.rec['recovery.no_powder']['trigger']['value'] and not used['powder']:
                        state = 'recovery.no_powder'
                        used['powder'] += 1
                    elif run.debt() >= k.rec['recovery.in_debt']['trigger']['value']:
                        state = 'recovery.in_debt'
                    elif run.cash < k.rec['recovery.penniless']['trigger']['value'] and run.reserve < k.rec['recovery.penniless']['trigger']['value']:
                        state = 'recovery.penniless'
                    if state is None:
                        break
                    free = [x for x in k.rec[state]['exits'] if x['place'] in (where, 'any') and not x['requires']]
                    if not free:
                        return False, 'no free exit for %s at %s' % (state, where), cases, longest
                    x = free[(pick + used[state]) % len(free)]
                    used[state] += 1
                    run.apply(x['effects'])
                    if state == 'recovery.arrested':
                        run.arrested = False
                    if x.get('ends_voyage'):
                        where = 'port'
                    steps += 1
                    if steps > 40:
                        return False, 'does not end: %s' % active, cases, longest
                ok = run.crew >= D['crew_at_least'] and run.hull >= D['hull_at_least'] and run.rigging >= D['rigging_at_least'] and not run.arrested
                if not ok:
                    return False, 'departure contract missed: %s' % active, cases, longest
                cases += 1
                longest = max(longest, steps)
    return True, 'all combinations reach the departure contract', cases, longest


def save(a, k, out, checks):
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as fh:
            json.dump({'combat': k.combat_source, 'runs': a.runs, 'seed': a.seed, 'policies': out, 'checks': [[i, m, bool(g), t] for i, m, g, t in checks]}, fh, indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--runs', type=int, default=10000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--policy')
    ap.add_argument('--difficulty', default='normal')
    ap.add_argument('--ambition', default='ambition.own_door')
    ap.add_argument('--combat', default='auto', help='auto, live, or a path to another outcomes file')
    ap.add_argument('--audit', type=int, default=300, help='first N runs of each batch set replay their ledger')
    ap.add_argument('--trace', type=int)
    ap.add_argument('--sweep', action='store_true')
    ap.add_argument('--tables', default=tempfile.gettempdir(), help='folder that keeps the measured battles of levels with another enemy Hull')
    ap.add_argument('--decisions', action='store_true')
    ap.add_argument('--causes', action='store_true')
    ap.add_argument('--first-run', action='store_true', help='only first runs of a new profile: fixed origin, scripted voyage 1, the tutorial ship keeps promise.first_chase')
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--recovery-proof', action='store_true')
    ap.add_argument('--json', help='also write the summary to this path')
    ap.add_argument('--set', action='append', default=[], metavar='FILE:PATH=VALUE', help='try another value without touching the file, e.g. pressure.json:farming_brake.late_voyage_delta=4')
    a = ap.parse_args()
    if a.set:
        cut = [re.match(r'([^:]+):([^=]+)=(.*)$', x).groups() for x in a.set]
        os.environ[TRIAL] = json.dumps([[f, p, json.loads(v)] for f, p, v in cut])
        print('TRIAL VALUES: ' + '; '.join(a.set))
    k = Rules(a.difficulty, a.ambition, a.combat)
    bad = validate(k)
    if bad:
        print('\n'.join('INVALID ' + b for b in bad))
        return 1
    print('data valid: %d facts, %d grievances, %d recovery exits | threshold %d | combat: %s' % (
        len(k.facts), len(k.gdef), sum(len(s['exits']) for s in k.R['states']), k.threshold, k.combat_source))
    if a.validate:
        return 0
    if a.trace is not None:
        memory = Memory()
        for i in range(a.trace - a.trace % PROFILE, a.trace):
            played(k, a.policy or 'competent', i, a.seed, memory)
        r = played(k, a.policy or 'competent', a.trace, a.seed, Memory() if a.first_run else memory, a.first_run, audit=True, trace=True)
        ledger_check(r, *ledger_rules(k))
        print('\n'.join(r.log))
        print('RESULT', r.over, 'voyages', r.voyage)
        return 0
    ok, msg, cases, longest = recovery_proof(k)
    print('recovery proof: %s (%s; %d cases, longest chain %d exits)' % ('PASS' if ok else 'FAIL', msg, cases, longest))
    if a.recovery_proof:
        return 0 if ok else 1
    t0 = time.time()
    pool = Pool(a.workers) if a.workers > 1 else None
    out = {}
    if a.sweep:
        checks = []
        for level in read('difficulty.json')['levels']:
            d, hull = level['id'], level['enemy_hull_percent']
            table = hull_table(hull, a.tables, a.workers) if hull != 100 else None
            for amb in k.U['ambitions']:
                s = out[d + '/' + amb['id']] = summary(many(pool, a.policy or 'competent', a.runs, a, difficulty=d, ambition=amb['id'], combat=table))
                band = level['planned_win_percent']
                checks.append((d + '/' + amb['id'], '%.1f%%' % s['win'], band['min'] <= s['win'] <= band['max'], '%d-%d%%' % (band['min'], band['max'])))
                show(d[:6] + '/' + amb['id'][9:15], s)
        for i, m, good, target in checks:
            print('%s %-28s %s  (band: %s)' % ('PASS' if good else 'FAIL', i, m, target))
        print('%d runs each, seed %d, %.0f s' % (a.runs, a.seed, time.time() - t0))
        save(a, k, out, checks)
        return 0 if all(x[2] for x in checks) else 1
    if a.decisions:
        base = None
        for v in k.sim['decision_variants']:
            name = 'variant_' + v['id']
            s = out[v['id']] = summary(many(pool, name, a.runs, a, override={name: dict(v['change'], inherits='competent')}))
            base = s['win'] if base is None else base
            print('%-16s win %5.1f (%+5.1f)  sunk %4.1f  deposed %4.1f  left %4.1f  | %s' % (v['id'], s['win'], s['win'] - base, s['sunk'], s['deposed'], s['abandoned'], v['name']['en']))
        print('%d runs each, seed %d, %.0f s' % (a.runs, a.seed, time.time() - t0))
        save(a, k, out, [])
        return 0
    if a.causes:
        for p in [a.policy] if a.policy else ['competent']:
            causes(p, many(pool, p, a.runs, a, causes=True), k)
        return 0
    if a.first_run:
        for p in [a.policy] if a.policy else ['competent', 'random'] + k.U['acceptance']['R8_policies']:
            s = out[p] = summary(many(pool, p, a.runs, a, first_run=True))
            show(p, s)
            print('  promise.first_chase given in %.0f%% of runs, broken in %.0f%% of those' % (s['first_word_given'], s['first_word_broken']))
        save(a, k, out, [])
        return 0
    names = [a.policy] if a.policy else list(k.policies)
    for p in names:
        rows = many(pool, p, a.runs, a)
        if p == 'competent':
            settled_at_once = rows
        out[p] = summary(rows)
        show(p, out[p])
    A = k.U['acceptance']
    if a.policy:
        for key, v in sorted(out[a.policy].items()):
            print('  %-22s %s' % (key, v if not isinstance(v, float) else round(v, 2)))
        save(a, k, out, [])
        return 0
    # R5: the same runs, forced to sail on after the threshold
    after = []
    for e in A['R5_extra_voyages']:
        rows = settled_at_once if e == 0 else many(pool, 'extra_%d' % e, a.runs, a, override={'extra_%d' % e: {'inherits': 'competent', 'extra_voyages': e}})
        got = [r for r in rows if r[FX['reached']]]
        after.append(pct(sum(1 for r in got if r[0] == 'victory'), len(got)))
    c, rnd = out['competent'], out['random']
    lo, hi = A['R7_range']['min'], A['R7_range']['max']
    checks = [
        ('R1', 'competent wins %.1f%%' % c['win'], A['R1_competent_win_percent']['min'] <= c['win'] <= A['R1_competent_win_percent']['max'], '45-55%'),
        ('R2', 'random run decisions, competent battles: wins %.1f%%' % rnd['win'], A['R2_random_win_percent']['min'] <= rnd['win'] <= A['R2_random_win_percent']['max'], '5-25%'),
        ('R3', ', '.join('%s %.1f%%' % (p, out[p]['win']) for p in A['R3_policies']), all(out[p]['win'] <= A['R3_single_style_win_percent_max'] for p in A['R3_policies']), 'each at most 60%'),
        ('R4', 'competent losses: sunk %.0f%%, deposed %.0f%%' % (c['sunk_of_losses'], c['deposed_of_losses']), min(c['sunk_of_losses'], c['deposed_of_losses']) >= A['R4_minimum_share_of_each_loss_percent'], 'each at least 25%'),
        ('R5', 'win chance after reaching the threshold, 0/1/2 extra voyages: ' + ' / '.join('%.1f%%' % x for x in after), all(x > y for x, y in zip(after, after[1:])), 'falls every time'),
        ('R6', 'locks %d, third endings %d, recovery proof %s' % (sum(s['locks'] for s in out.values()), sum(s['other'] for s in out.values()), 'pass' if ok else 'fail'), ok and all(s['locks'] == 0 and s['other'] == 0 for s in out.values()), 'zero'),
        ('R7', 'median %s voyages, %.1f%% of wins inside %d-%d' % (c['median_voyages'], c['inside_5_7'], lo, hi), c['median_voyages'] == A['R7_median_voyages'] and c['inside_5_7'] >= A['R7_range']['minimum_percent_inside'], 'median 6, %d%% inside 5-7' % A['R7_range']['minimum_percent_inside']),
        ('R8', ', '.join('%s %.1f%%' % (p, out[p]['win']) for p in A['R8_policies']), all(out[p]['win'] >= A['R8_single_style_win_percent_min'] for p in A['R8_policies']), 'each at least %d%%' % A['R8_single_style_win_percent_min']),
        ('R9', ', '.join('%s %.1f%%' % (p, out[p]['win']) for p in k.sim['exploit_policies']), all(out[p]['win'] <= A['R9_exploit_win_percent_max'] for p in k.sim['exploit_policies']), 'each at most %d%%' % A['R9_exploit_win_percent_max'])]
    print()
    for i, m, good, target in checks:
        print('%s %s  %s  (target: %s)' % (i, 'PASS' if good else 'FAIL', m, target))
    band = A['R10_challenge_warning_by_voyage_6_percent']
    print('R10 %s  competent runs with a challenge warning by voyage %d: %.1f%%  (reported, aim: %d-%d%%) | %s' % (
        'inside' if band['min'] <= c['warned_early'] <= band['max'] else 'OUTSIDE', A['R10_by_voyage'], c['warned_early'], band['min'], band['max'],
        ', '.join('%s %.1f%%' % (p, out[p]['warned_early']) for p in ['random'] + A['R8_policies'])))
    print('late and poor after voyage 7: competent %.1f%% of runs, of which %.1f%% still won; coward %.1f%%, %.1f%% | crew scenes already read in the run before: %.0f%% | closing count lost today: %.1f%% of accounts closed' % (
        c['late_poor'], c['late_poor_win'], out['coward']['late_poor'], out['coward']['late_poor_win'], c['reread'], c['closing_warning']))
    print('winning competent run: %.1f watches, %.1f contacts, %.1f full combats, %.1f crew scenes, %.0f modelled minutes, mix event/quiet/observation/crew %s' % (
        c['win_watches'], c['win_contacts'], c['win_combats'], c['win_scenes'], c['win_minutes_median'], c['mix']))
    print('named crew, competent: hit in %.1f%% of runs, one dies in %.1f%% | per run: %s' % (c['named_hurt_runs'], c['named_dead_runs'], ', '.join('%s %.2f' % (x, c['mean_' + x]) for x in CHOICES)))
    print('%d runs per policy, seed %d, %.0f s' % (a.runs, a.seed, time.time() - t0))
    save(a, k, out, checks)
    return 0 if all(x[2] for x in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
