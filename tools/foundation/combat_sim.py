#!/usr/bin/env python3
"""Combat balance simulator for The Captain's Share (foundation data).

Reads prototypes/foundation/combat/{cards,enemies,conditions}.json, compiles the
closed effect/requirement vocabulary into plain Python functions, and plays the
13-step turn of docs/design/combat-rulebook.md with several bots.

  python3 tools/foundation/combat_sim.py --legacy-check   golden fixtures of prototypes/combat
  python3 tools/foundation/combat_sim.py --lint           vocabulary, text and C6 checks
  python3 tools/foundation/combat_sim.py --measure        C1-C6 table (about one minute)
  python3 tools/foundation/combat_sim.py --measure --opening contact      same, but battles open as contacts do
  python3 tools/foundation/combat_sim.py --export --games 320             writes outcomes.json (a few minutes)
  python3 tools/foundation/combat_sim.py --trace enemy.hired_sloop --deck boarding --seed 3

The bots are not people. The numbers show that the rules do not break and that
no strategy is trivially best; they do not show that the game is fun.
Standard library only, Python 3.9.
"""
import argparse, collections, glob, itertools, json, os, random, re, sys, time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'prototypes', 'foundation', 'combat')
OLD = os.path.join(ROOT, 'prototypes', 'combat')
RANGES = ['chase', 'gun', 'alongside']
PHASE = {'movement': 0, 'fire_command': 1, 'boarding_damage_control': 2}

# ---------------------------------------------------------------- state layout
STATS = ['player.hull', 'player.rigging', 'player.crew', 'player.readiness', 'player.powder',
         'player.escape_progress', 'enemy.hull', 'enemy.rigging', 'enemy.crew', 'enemy.resolve',
         'enemy.escape_progress', 'combat.position', 'combat.prize_integrity', 'combat.range']
X = {n: i for i, n in enumerate(STATS)}
_names = ['captured', 'offer', 'offer_exp', 'intent', 'cursor', 'turn', 'pool', 'guard', 'psunk', 'esunk',
          'gain_p', 'gain_e', 'command', 'hand', 'board_ok', 'night', 'mode', 'esc_need', 'dark_p', 'weight', 'missed',
          'c0', 'c1', 'c2', 'c3', 'b0', 'b1', 'b2', 'b3']
S = {n: len(STATS) + i for i, n in enumerate(_names)}
MX = len(STATS) + len(_names)              # setup-captured maxima follow, same order as STATS
SIZE = MX + len(STATS)
X['combat.turn'] = S['turn']
for n in STATS[:13]:
    X[n + '_max'] = MX + X[n]
HULL, RIG, CREW, READY, POWDER, ESC, EHULL, ERIG, ECREW, RESOLVE, EESC, POS, PRIZE, RANGE = range(14)
CAP, OFFER, INTENT, TURN, POOL, GUARD, PSUNK, ESUNK = (S[k] for k in
    ('captured', 'offer', 'intent', 'turn', 'pool', 'guard', 'psunk', 'esunk'))
GP, GE, CMD, HAND, BOK, NIGHT, MODE, NEED, WEIGHT = (S[k] for k in
    ('gain_p', 'gain_e', 'command', 'hand', 'board_ok', 'night', 'mode', 'esc_need', 'weight'))
OUT = ['continue', 'sunk_in_combat', 'enemy_sunk', 'player_surrender', 'enemy_surrender', 'capture',
       'player_escape', 'enemy_escape']
OPS = {'equals': '==', 'not_equals': '!=', 'less_than': '<', 'less_than_or_equal': '<=',
       'greater_than': '>', 'greater_than_or_equal': '>='}


class ContentError(Exception):
    pass


# ---------------------------------------------------------------- compiler
class Compiler:
    """Turns typed JSON effects into Python source. Unknown vocabulary raises ContentError."""

    def __init__(self, rules, conditions):
        self.r = rules
        self.cond = {c['id']: i for i, c in enumerate(conditions)}
        self.cdef = conditions
        if len(conditions) > 4:
            raise ContentError('at most 4 authored conditions fit the state layout')
        self.offers = []

    def term(self, r):
        st, op = r['state'], r['operator']
        if op == 'scaled_less_than_or_equal_state':
            return 'v[%d]*%d<=v[%d]*%d' % (X[st], r['state_multiplier'], X[r['value_state']], r['value_state_multiplier'])
        if st == 'combat.pending_surrender_offer':
            return ('v[%d]==0' if op == 'equals' else 'v[%d]!=0') % OFFER
        if st == 'enemy.sunk':
            return 'v[%d]==%d' % (ESUNK, int(r['value']))
        if st == 'enemy.control.controller':
            return 'v[%d]==%d' % (CAP, int(r['value'] == 'player'))
        if st == 'enemy.control.status':
            return 'v[%d]==%d' % (CAP, int(r['value'] == 'captured'))
        if st.startswith('condition.'):
            return ('v[%d]>0' if bool(r['value']) == (op == 'equals') else 'v[%d]==0') % (S['c0'] + self.cond[st])
        if st not in X or op not in OPS:
            raise ContentError('unknown requirement %s %s' % (st, op))
        val = RANGES.index(r['value']) if st == 'combat.range' else int(r['value'])
        ref = 'r0' if r.get('read_at') == 'source_start' and st == 'combat.range' else (
              'p0' if r.get('read_at') == 'source_start' and st == 'combat.position' else 'v[%d]' % X[st])
        return '%s%s%d' % (ref, OPS[op], val)

    def test(self, reqs):
        return ' and '.join(self.term(r) for r in reqs) or 'True'

    def add(self, t, d):
        if isinstance(d, int) and d == 0:
            return []
        i = X[t]
        if i in (ESC, EESC):
            g = GP if i == ESC else GE
            if d > 0:
                return ['d=%d' % d, 'if v[%d]<d: d=v[%d]' % (g, g), 'v[%d]-=d' % g,
                        'v[%d]=min(v[%d],v[%d]+d)' % (i, NEED, i)]
            return ['if not v[%d]: v[%d]=max(0,v[%d]-%d)' % (NIGHT, i, i, -d)]
        lo = -3 if i == POS else 0
        if d > 0:
            return ['v[%d]=min(v[%d],v[%d]+%d)' % (i, MX + i, i, d)]
        return ['v[%d]=max(%d,v[%d]-%d)' % (i, lo, i, -d)]

    def damage(self, t, n, side):
        i = X[t]
        L = ['d=%d' % n]
        if side == 'enemy' and i in (HULL, CREW) and self.r.get('unmanned'):
            L += ['if v[%d]*2<=v[%d]: d=max(0,d-%d)' % (ECREW, MX + ECREW, self.r['unmanned'])]
        if i in (HULL, CREW):
            L += ['if v[%d]:' % POOL, ' u=min(v[%d],d); v[%d]-=u; d-=u' % (POOL, POOL)]
        if i == EHULL and side == 'player':
            for c, k in self.cond.items():
                b = self.cdef[k].get('modifies', {}).get('next_player_hull_damage')
                if b:
                    s = S['c0'] + k
                    L += ['if v[%d]: d+=%d; v[%d]=0' % (s, b, s)]
        L += ['if d>v[%d]: d=v[%d]' % (i, i), 'v[%d]-=d' % i]
        if i == HULL:
            L += ['if v[%d]==0: v[%d]=1' % (HULL, PSUNK)]
        if i == EHULL:
            L += ['if v[%d]==0: v[%d]=1' % (EHULL, ESUNK)]
        if i in (EHULL, ECREW) and side == 'player' and self.r.get('shock'):
            L += ['if d>=%d: v[%d]=max(0,v[%d]-(%d if v[%d]*2<=v[%d] else %d))' % (
                self.r['shock'], RESOLVE, RESOLVE, self.r['shock_hurt'], EHULL, MX + EHULL, self.r['shock_base'])]
        return L

    def effects(self, effs, side, ind):
        L = []
        for e in effs:
            op, sub = e['op'], []
            if op == 'add':
                sub = self.add(e['target'], e['value'])
            elif op == 'conditional_add':
                a, b = self.add(e['target'], e['when_true']), self.add(e['target'], e['when_false'])
                sub = ['if %s:' % self.term(e['predicate'])] + [' ' + x for x in (a or ['pass'])]
                if b:
                    sub += ['else:'] + [' ' + x for x in b]
            elif op == 'damage':
                sub = self.damage(e['target'], e['value'], side)
            elif op == 'create_prevention_pool':
                sub = ['v[%d]+=%d' % (POOL, e['value'])] if e['kind'] == 'damage' else ['v[%d]=1' % GUARD]
            elif op == 'change_range':
                s = e['steps'] if e['direction'] == 'closer' else -e['steps']
                mv = 'v[%d]=%s' % (RANGE, 'min(2,v[%d]+%d)' % (RANGE, s) if s > 0 else 'max(0,v[%d]-%d)' % (RANGE, -s))
                block = [S['c0'] + k for k, c in enumerate(self.cdef) if c.get('modifies', {}).get('blocks_opening_range')]
                if s < 0 and block:
                    mv = 'if not v[%d]: %s' % (block[0], mv)
                if e['forced']:
                    sub = ['if v[%d]: v[%d]=0' % (GUARD, GUARD), 'else:', ' ' + mv]
                else:
                    sub = [mv]
            elif op == 'capture_ship':
                sub = ['v[%d]=1' % CAP]
            elif op == 'boarding_toll':
                sub = ['d=(v[%d]+%d)//%d' % (ECREW, e['divisor'] - 1, e['divisor'])]
                for k, c in enumerate(self.cdef):
                    m = c.get('modifies', {}).get('boarding_toll')
                    if m:
                        sub += ['if v[%d]: d=max(0,d-%d); v[%d]=0' % (S['c0'] + k, -m, S['c0'] + k)]
                sub += ['v[%d]=max(0,v[%d]-d)' % (CREW, CREW)]
            elif op == 'apply_condition':
                k = self.cond[e['condition']]
                sub = ['v[%d]=max(v[%d],%d)' % (S['c0'] + k, S['c0'] + k, e['turns'])]
                if self.cdef[k].get('modifies', {}).get('blocks_escape_gain'):
                    sub += ['v[%d]=v[%d]=0' % (GP, GE)]
            elif op == 'clear_condition':
                sub = ['v[%d]=0' % (S['c0'] + self.cond[e['condition']])]
            elif op == 'create_surrender_offer':
                self.offers.append(e)
                n = len(self.offers)
                fb = self.effects(e['slot_occupied_fallback'], side, '')
                sub = ['if v[%d]==0: v[%d]=%d; v[%d]=v[%d]+%d' % (OFFER, OFFER, n, S['offer_exp'], TURN, e['expires_after_turns'])]
                if fb:
                    sub += ['else:'] + [' ' + x for x in fb]
            elif op in ('emit_fact', 'set_control', 'set_disposition'):
                continue
            else:
                raise ContentError('unknown op ' + op)
            if not sub:
                continue
            if e.get('when'):
                sub = ['if %s:' % self.test(e['when'])] + [' ' + x for x in sub]
            L += sub
        return [ind + x for x in L]

    def fn(self, name, reqs, effs, fall, side):
        dyn = [r for r in reqs if r.get('class', 'dynamic') == 'dynamic']
        b = self.effects(effs, side, '  ') or ['  pass']
        f = self.effects(fall, side, '  ') or ['  pass']
        src = ['def %s(v):' % name, ' r0=v[%d]; p0=v[%d]' % (RANGE, POS), ' if %s:' % self.test(dyn)] + b + [' else:'] + f
        ns = {}
        exec('\n'.join(src), ns)
        return ns[name]

    def pred(self, reqs):
        ns = {}
        exec('def p(v): return %s' % self.test(reqs), ns)
        return ns['p']


# ---------------------------------------------------------------- content
class Card:
    __slots__ = ('id', 'cmd', 'pow', 'phase', 'ranges', 'static', 'run', 'exhaust', 'assault', 'order', 'captures', 'retain', 'd', 'credit', 'quarter')


class World:
    """Compiled content plus rule switches. legacy=True reproduces the M0 paper rules."""

    def __init__(self, legacy=False):
        self.legacy = legacy
        if legacy:
            self.cardj = json.load(open(os.path.join(OLD, 'starter-deck.json')))['cards']
            en = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(OLD, 'enemies', '*.json')))]
            self.cond = {}
            self.rules = {'shock': 0}
            authored = []
            decks = {'starter': [c['id'] for c in self.cardj for _ in range(c['copies'])]}
        else:
            cj = json.load(open(os.path.join(DATA, 'cards.json')))
            self.cardj = cj['cards']
            en = json.load(open(os.path.join(DATA, 'enemies.json')))['enemies']
            self.cond = json.load(open(os.path.join(DATA, 'conditions.json')))
            sh = self.cond['resolve_shock']
            self.rules = {'shock': sh['minimum_applied_damage'], 'shock_base': sh['resolve_loss'], 'shock_hurt': sh['resolve_loss_when_enemy_hull_at_half'],
                          'unmanned': next(c['damage_reduction'] for c in self.cond['system_conditions'] if c['id'] == 'condition.system.enemy_short_handed')}
            authored = self.cond['authored_conditions']
            decks = {k: expand(d['cards']) for k, d in cj['decks'].items()}
        self.comp = Compiler(self.rules, authored)
        self.authored = authored
        self.cards, self.cix = [], {}
        for j in self.cardj:
            self._card(j, j['id'])
            if j.get('upgrade'):
                u = dict(j)
                u.update(j['upgrade']['changes'])
                self._card(u, j['id'] + '+')
        self.decks = {k: [self.cix[c] for c in d] for k, d in decks.items()}
        self.enemies = {e['id']: self._enemy(e) for e in en}
        self.offers = self.comp.offers
        self.offer_expiry = [self.comp.fn('x', [], o['rejection_expiry_fallback'], [], 'enemy') for o in self.offers]

    def _card(self, j, cid):
        c = Card()
        c.id, c.cmd, c.pow, c.phase, c.d = cid, j['command_cost'], j['powder_cost'], PHASE[j['timing']], j
        c.ranges = tuple(r in j['legal_ranges'] for r in RANGES)
        rq = j['requirements']
        st = [r for r in rq if r['class'] == 'static']
        c.static = self.comp.pred(st) if st else None
        gate = [{'class': 'dynamic', 'state': 'combat.range', 'operator': 'not_equals', 'value': r}
                for r in RANGES if r not in j['legal_ranges']]
        c.run = self.comp.fn('c', rq + gate, j['effects'], j['post_commit_fallback'], 'player')
        c.exhaust = j['destination'] == 'exhaust'
        c.retain = bool(j.get('retain'))
        c.assault = 'assault' in j['tags']
        c.captures = any(e['op'] == 'capture_ship' for e in j['effects'])
        c.order = j.get('order_hint', 5)
        facts = [e.get('fact', e) for e in j['effects'] if e['op'] in ('emit_fact', 'capture_ship')]
        c.credit = next((f['actor'] for f in facts if f.get('interpretation') == 'officer_credit'), None)
        c.quarter = any(f.get('fact_id') == 'combat.fact.quarter_promised' for f in facts)
        self.cix[cid] = len(self.cards)
        self.cards.append(c)

    def _enemy(self, e):
        E = type('Enemy', (), {})()
        E.id, E.d, E.stats = e['id'], e, e['stats']
        E.ids = [i['id'] for i in e['intents']]
        E.run = [self.comp.fn('i', i['dynamic_requirements'], i['effects'], i['fallback_effects'], 'enemy') for i in e['intents']]
        E.start = e.get('start', {'range': 'chase', 'position': 0})
        E.tier = e.get('tier', '')
        p = e['selection_policy']
        E.seq = [E.ids.index(x) for x in p['sequence']] if p['type'] == 'plan' else list(range(len(E.ids)))
        E.branches = [(self.comp.pred(b['when']), E.ids.index(b['intent']), b['cooldown_turns']) for b in p.get('branches', [])]
        if len(E.branches) > 4:
            raise ContentError('more than 4 branches: ' + E.id)
        ch = e.get('chase_plan')
        E.chase = [E.ids.index(x) for x in ch['sequence']] if ch else E.seq
        E.role = ch['player_role'] if ch else 'pursue'
        rules = e['surrender_policy']['player_demand_response']['rules']
        E.accepts = self.comp.pred(rules[0]['requirements']) if rules else (lambda v: False)
        E.threshold = next((r['value'] for r in rules[0]['requirements'] if r['state'] == 'enemy.resolve'), 0) if rules else 0
        rt = e['surrender_policy']['resolve_threshold']
        E.offer_at = rt['at_or_below'] if rt['enabled'] else -1
        E.offer_no = 0
        if rt['enabled']:
            self.comp.offers.append(rt['offer'])
            E.offer_no = len(self.comp.offers)
        # incoming pressure per intent and range, used only by bot heuristics
        return E


def expand(cards):
    return [c['card'] + ('+' if c.get('upgraded') else '') for c in cards for _ in range(c.get('copies', 1))]


SHIPS = {'full': (30, 18, 48, 10, 12), 'worn': (22, 14, 42, 8, 9), 'damaged': (15, 10, 34, 7, 7)}
SHIP_MAX = (30, 18, 48, 10, 12)


# ---------------------------------------------------------------- engine
class Battle:
    __slots__ = ('w', 'e', 'v', 'deck', 'hand', 'disc', 'exh', 'rng')

    def __init__(self, w, eid, deck, rng, ship='full', chase=False, engaged=False):
        self.w, self.e, self.rng = w, w.enemies[eid], rng
        v = [0] * SIZE
        v[:5] = SHIPS[ship] if isinstance(ship, str) else ship
        s = self.e.stats
        v[EHULL], v[ERIG], v[ECREW], v[RESOLVE], v[PRIZE] = s['hull'], s['rigging'], s['crew'], s['resolve'], s['prize_integrity']
        v[MX:MX + 13] = v[:13]
        v[MX:MX + 5] = SHIP_MAX
        v[MX + CREW] = v[CREW]              # conditions.json prize_crew_rule: a card brings back hands lost in this battle, never adds any
        v[MX + POS] = 3
        v[WEIGHT] = self.e.d.get('prize_weight_percent', 100)
        v[NEED] = 4
        v[TURN] = 1
        for i in range(4):
            v[S['b0'] + i] = -99
        v[RANGE], v[POS] = RANGES.index(self.e.start['range']), self.e.start['position']
        if chase:
            cm = w.cond['chase_mode']
            v[MODE], v[NEED] = 1, cm['escape_progress_required']
            v[RANGE], v[POS] = 0, 0
        elif engaged:                      # voyage.json contact_flow.orders "engage"
            if self.e.role == 'pursue':
                v[RANGE], v[EESC] = 0, 1
            else:
                v[POS] = min(3, v[POS] + 1)
        self.v = v
        self.deck = list(deck)
        rng.shuffle(self.deck)
        self.hand, self.disc, self.exh = [], [], []
        select(self.e, v)

    def draw(self):
        n = self.v[HAND]
        while len(self.hand) < n:
            if not self.deck:
                if not self.disc:
                    break
                self.deck, self.disc = self.disc, []
                self.rng.shuffle(self.deck)
            self.hand.append(self.deck.pop(0))

    def clean(self, plan):
        for c in plan:
            self.hand.remove(c)
            (self.exh if self.w.cards[c].exhaust else self.disc).append(c)
        keep = [c for c in self.hand if self.w.cards[c].retain]
        self.disc += [c for c in self.hand if not self.w.cards[c].retain]
        self.hand = keep


def select(E, v):
    """Section 6.2.7: branches first, then the authored sequence."""
    if v[MODE]:
        v[INTENT] = E.chase[(v[TURN] - 1) % len(E.chase)]
        return
    t = v[TURN]
    for i, (p, k, cd) in enumerate(E.branches):
        if t - v[S['b0'] + i] > cd and p(v):
            v[S['b0'] + i] = t
            v[INTENT] = k
            return
    c = v[S['cursor']]
    v[INTENT] = E.seq[c]
    v[S['cursor']] = (c + 1) % len(E.seq)


def start_turn(w, v):
    """Steps 2-3: system conditions, nightfall, authored start conditions, Command."""
    if w.legacy:
        v[CMD], v[HAND], v[GP], v[GE], v[BOK] = 3, 5, 99, 99, 1
        return
    t = w.sys
    v[CMD] = t['cmd_low'] if v[READY] <= t['ready'] else 3
    v[HAND] = t['hand_low'] if v[CREW] <= t['crew_hand'] else 5
    v[GP] = 0 if v[RIG] == 0 else (t['rig_gain'] if v[RIG] <= t['rig'] else t['gain'])
    v[GE] = 0 if v[ERIG] == 0 else (t['rig_gain'] if v[ERIG] * 2 <= v[MX + ERIG] else t['gain'])
    v[BOK] = int(v[CREW] > t['crew_board'])
    if v[TURN] >= t['night'] and not v[MODE]:
        v[NIGHT] = 1
        v[ESC] = min(v[NEED], v[ESC] + 1)
        v[EESC] = min(v[NEED], v[EESC] + 1)
        if v[ESC] >= v[NEED]:
            v[S['dark_p']] = 1
    for i, f, kind in w.starts:
        if v[i]:
            f(v)
            v[i] -= 1
    for i in w.locks:
        if v[i]:
            v[GP] = v[GE] = 0


def resolve(w, E, v, plan, order=None):
    """Steps 6-12 for one committed queue (already in phase order). Returns outcome index."""
    cards = w.cards
    if order is None:
        for c in plan:
            v[POWDER] -= cards[c].pow
        for c in plan:
            if v[PSUNK]:
                break
            cards[c].run(v)
        if not v[ESUNK]:
            E.run[v[INTENT]](v)
    acc = 3 if order == 'concede' else 4 if order in ('demand', 'accept') else 0
    if order == 'accept':
        v[OFFER] = 0
    # step 11
    v[POOL] = v[GUARD] = 0
    for i in w.ends:
        if v[i]:
            v[i] -= 1
    if not acc:
        if E.offer_at >= 0 and v[RESOLVE] <= E.offer_at and not v[OFFER] and not v[ESUNK] and not v[PSUNK]:
            v[OFFER], v[S['offer_exp']] = E.offer_no, v[TURN] + 1
        elif v[OFFER] and v[TURN] >= v[S['offer_exp']]:
            n = v[OFFER]
            v[OFFER] = 0
            w.offer_expiry[n - 1](v)
    if v[MODE] and not acc and not v[PSUNK] and not v[ESUNK]:
        o = chase_end(w, E, v)
        if o:
            return o
    # step 12
    if v[PSUNK]:
        return 1
    if v[ESUNK]:
        return 2
    if acc:
        return acc
    if v[CAP]:
        return 5
    if v[ESC] >= v[NEED]:
        return 6
    if v[EESC] >= v[NEED]:
        return 7
    return 0


def chase_end(w, E, v):
    """Chase mode, end of step 11. A chase never runs past its turn limit."""
    cm = w.cond['chase_mode']
    last = v[TURN] >= cm['turns']
    if E.role == 'pursue':
        v[ESC] = 0                         # chase_mode.pursue.player_escape_counts is false: the hunter does not run away
        if v[RANGE] >= 1 and v[POS] >= cm['catch_position']:
            if E.tier in cm['submits_when_caught_tiers']:
                return 4
            v[MODE], v[NEED], v[ESC], v[EESC], v[RANGE], v[TURN] = 0, 4, 0, 0, 1, 0      # a new full combat
        elif last:
            v[EESC] = v[NEED]
    elif last and v[ESC] < v[NEED]:
        miss = v[NEED] - v[ESC]
        v[HULL] = max(1, v[HULL] - miss * cm['cornered_price']['player.hull'])
        v[RIG] = max(0, v[RIG] - miss * cm['cornered_price']['player.rigging'])
        v[ESC] = v[NEED]
        v[S['missed']] = miss
    return 0


def advance(E, v):
    v[TURN] += 1
    select(E, v)


def finish_world(w):
    """Derived tables the engine reads every turn."""
    w.starts, w.locks, w.ends = [], [], []
    for k, c in enumerate(w.authored):
        i = S['c0'] + k
        if c['ticks_at'] == 'start_turn':
            w.starts.append((i, w.comp.fn('s', [], c['effects'], [], 'condition'), c['id']))
        else:
            w.ends.append(i)
        if c.get('modifies', {}).get('blocks_escape_gain'):
            w.locks.append(i)
    if not w.legacy:
        s = {c['id']: c for c in w.cond['system_conditions']}
        w.sys = {'ready': s['condition.system.ragged_crew']['threshold'], 'cmd_low': s['condition.system.ragged_crew']['command_refresh'],
                 'rig': s['condition.system.torn_rigging']['threshold'], 'rig_gain': s['condition.system.torn_rigging']['escape_gain_cap'],
                 'crew_board': s['condition.system.short_handed']['threshold'], 'crew_hand': s['condition.system.skeleton_crew']['threshold'],
                 'hand_low': s['condition.system.skeleton_crew']['hand_size'], 'night': w.cond['nightfall']['first_turn'],
                 'gain': w.cond['escape_rules']['card_gain_cap_per_turn']}
    return w


_W = {}


def world(legacy=False):
    if legacy not in _W:
        _W[legacy] = finish_world(World(legacy))
    return _W[legacy]


# ---------------------------------------------------------------- planning
def legal(w, v, hand):
    r, bok = v[RANGE], v[BOK]
    out = []
    for c in hand:
        k = w.cards[c]
        if k.ranges[r] and (bok or not k.assault) and (k.static is None or k.static(v)):
            out.append(c)
    return out


def plans(w, v, hand):
    """Every legal set of cards, in phase order. Movement permutations are kept because order matters there."""
    L = legal(w, v, hand)
    cards, cmd, pw = w.cards, v[CMD], v[POWDER]
    seen = {()}
    yield ()
    for n in range(1, min(len(L), 3) + 1):
        for p in itertools.combinations(L, n):
            if sum(cards[c].cmd for c in p) > cmd or sum(cards[c].pow for c in p) > pw:
                continue
            mv = [c for c in p if cards[c].phase == 0]
            rest = sorted((c for c in p if cards[c].phase), key=lambda c: (cards[c].phase, cards[c].order, c))
            for m in (itertools.permutations(mv) if len(mv) > 1 else (mv,)):
                q = tuple(m) + tuple(rest)
                if q not in seen:
                    seen.add(q)
                    yield q


# ---------------------------------------------------------------- bots
# Worth of a finished battle to a captain, in rough "one Hull point" units: an assumption about what
# a sensible player wants. These base values were not changed while the enemies were tuned.
# prize_weight_percent (enemies.json) scales the prize. It is a tuning number: a richer prize makes the
# competent bot stay longer, which moves C3. 03-savas.md section 11 says by how much.
VALUE = {'sunk': -200.0, 'surrender': -100.0, 'enemy_sunk': 10.0, 'prize_base': 40.0, 'prize_integrity': 60.0,
         'escape': -12.0, 'nightfall': -6.0, 'enemy_escape': -6.0}


def goods(v):
    return v[HULL] + 0.4 * v[RIG] + 0.7 * v[CREW] + 0.3 * v[READY] + 0.8 * v[POWDER]


def worth(v, o):
    g = goods(v)
    if o == 1:
        return VALUE['sunk']
    if o == 3:
        return g + VALUE['surrender']
    if o in (4, 5):
        return g + v[WEIGHT] * 0.01 * (VALUE['prize_base'] + VALUE['prize_integrity'] * v[PRIZE] / max(1, v[MX + PRIZE]))
    if o == 2:
        return g + VALUE['enemy_sunk']
    if o == 6:
        return g + (VALUE['nightfall'] if v[S['dark_p']] else VALUE['escape'])
    if o == 7:
        return g + VALUE['enemy_escape']
    return g


def potential(v, goal, thr):
    """How close a running battle is to the goal. Shared by greedy play and by rollouts."""
    x = v[HULL] * 1.1 + 0.4 * v[RIG] + 0.7 * v[CREW] + 0.8 * v[POWDER] + 0.3 * v[READY]
    if v[READY] <= 4:
        x -= 5
    h = v[HULL]
    if h < 10:
        x -= (10 - h) * 3
    if goal == 'flee':
        return x + 14 * v[ESC] + 2 * v[POS] - 5 * v[RANGE]
    ee = v[EESC]
    x += 0.04 * v[WEIGHT] * v[PRIZE] - 2.5 * ee * ee
    if v[ESC] >= 3 and not v[NIGHT]:
        x -= 20
    if v[EHULL] <= 4:
        x -= 25
    g = v[RESOLVE] - thr
    g = -W_RES * (g if g > 0 else 0) - (10 if v[RANGE] == 0 else 0)
    if goal == 'resolve':
        return x + g
    r = v[RANGE]
    need = 2 - v[POS]
    q = 2 * v[ERIG] - v[MX + ERIG]
    a = -W_POS * (need if need > 0 else 0) - W_RNG * (2 - r) - W_RIG * (q if q > 0 else 0) - 0.12 * v[ECREW]
    if goal == 'storm':
        q = 2 * v[ECREW] - v[MX + ECREW]
        q = -W_RNG * (2 - r) - W_CRW * (q if q > 0 else 0)
        if q > a:
            a = q
    return x + (a if a > g else g) + 0.15 * (g if a > g else a)


CONCEDE_AT = 12      # nobody strikes a ship that still floats well
W_RES, W_POS, W_RNG, W_RIG, W_CRW = 20.0, 14.0, 20.0, 7.0, 4.0


def incoming(E, v):
    t = v[:]
    t[POOL] = 0
    E.run[v[INTENT]](t)
    return (v[HULL] - t[HULL]) * 1.1 + (v[CREW] - t[CREW]) * 0.7


def quick(w, E, v, hand, goal, thr):
    """Cheap in-rollout policy: add the card that helps the goal most, up to three times."""
    cards = w.cards
    L = legal(w, v, hand)
    if not L:
        return ()
    cur = v[:]
    cmd, pw = v[CMD], v[POWDER]
    inc = incoming(E, v)
    base = potential(cur, goal, thr)
    pick = []
    while L and cmd > 0:
        best, bg, bs = None, 0.4, None
        for c in L:
            k = cards[c]
            if k.cmd > cmd or k.pow > pw:
                continue
            t = cur[:]
            t[POWDER] -= k.pow
            k.run(t)
            if t[CAP]:
                g = 200
            elif t[ESUNK]:
                g = -50
            else:
                g = potential(t, goal, thr) - base
                if t[POOL] > cur[POOL]:
                    g += min(t[POOL], inc) - min(cur[POOL], inc)
            g /= k.cmd or 1
            if g > bg:
                best, bg, bs = c, g, t
        if best is None:
            break
        pick.append(best)
        L.remove(best)
        cmd -= cards[best].cmd
        pw -= cards[best].pow
        cur = bs
        base = potential(cur, goal, thr)
    if len(pick) > 1:
        pick.sort(key=lambda c: (cards[c].phase, cards[c].order))
    return tuple(pick)


def rollout(w, E, v, deck, disc, held, goal, thr, rng, depth):
    """Plays on from a post-turn state with unknown draws shuffled. Returns estimated worth."""
    deck = deck[:]
    rng.shuffle(deck)
    disc = disc[:]
    cards = w.cards
    for _ in range(depth):
        start_turn(w, v)
        if v[PSUNK]:
            return goods(v) - 100.0
        if E.accepts(v) and not v[OFFER] or (v[OFFER] and w.offers[v[OFFER] - 1]['terms']['result'] == 'enemy_surrender'):
            return worth(v, 4)
        n = max(0, v[HAND] - len(held))
        if len(deck) < n:
            rng.shuffle(disc)
            deck += disc
            disc = []
        hand = held + deck[:n]
        del deck[:n]
        p = quick(w, E, v, hand, goal, thr)
        o = resolve(w, E, v, p)
        if o:
            return goods(v) - 100.0 if o == 1 else worth(v, o)
        for c in p:
            hand.remove(c)
            if not cards[c].exhaust:
                disc.append(c)
        held = [c for c in hand if cards[c].retain]
        disc += [c for c in hand if not cards[c].retain]
        advance(E, v)
    x = potential(v, goal, thr)
    base = goods(v)
    return base - 30.0 + max(-60.0, min(60.0, (x - base) * 0.5))


def goals_for(w, deck, style):
    if style == 'cautious':
        return ('flee',)
    storm = any(w.cards[c].captures and any(r['state'] == 'enemy.crew' for r in w.cards[c].d['requirements']) for c in deck)
    g = ['storm' if storm else 'board', 'resolve']
    if style != 'fighter':
        g.append('flee')
    return tuple(g)


def decide(b, bot, goals, samples, depth, strike=True):
    """Returns (plan, order). strike=False: the captain has sworn not to lower the colours."""
    w, E, v, rng = b.w, b.e, b.v, b.rng
    theirs = v[OFFER] and w.offers[v[OFFER] - 1]['terms']['result'] == 'enemy_surrender'
    can_demand = theirs or (not v[OFFER] and E.accepts(v))
    if bot == 'passive':
        return (), None
    P = list(plans(w, v, b.hand))
    if bot == 'random':
        k = rng.randrange(len(P) + (1 if can_demand else 0))
        return ((), 'demand') if k == len(P) else (P[k], None)
    if can_demand and bot != 'cautious':
        return (), ('accept' if theirs else 'demand')
    thr = E.threshold
    res = []
    for p in P:
        t = v[:]
        o = resolve(w, E, t, p)
        res.append((p, t, o))
    if bot == 'greedy':
        goals = ('flee',) if v[HULL] <= CONCEDE_AT else tuple(g for g in goals if g != 'flee') or ('flee',)
        best = None
        for p, t, o in res:
            x = worth(t, o) if o else goods(t) + max((potential(t, g, thr) - goods(t)) * 0.5 for g in goals) - 30
            if best is None or x > best[0]:
                best = (x, p)
        return best[1], None
    # competent / fighter / cautious: rollouts over the best few plans of every goal
    cand = {}
    for g in goals:
        sc = sorted(range(len(res)), key=lambda i: -(1e6 if res[i][2] == 5 else -1e6 if res[i][2] == 1 else potential(res[i][1], g, thr)))
        for i in sc[:3]:
            cand[i] = 1
    seeds = [rng.random() for _ in range(samples)]
    best = (goods(v) - 100.0, (), 'concede') if strike and v[HULL] <= CONCEDE_AT else (-1e9, (), None)
    for i in cand:
        p, t, o = res[i]
        if o:
            x = worth(t, o)
        else:
            hand = b.hand[:]
            for c in p:
                hand.remove(c)
            held = [c for c in hand if w.cards[c].retain]
            disc = b.disc + [c for c in hand if not w.cards[c].retain] + [c for c in p if not w.cards[c].exhaust]
            x = None
            for g in goals:
                s = 0.0
                for sd in seeds:
                    r = random.Random(sd)
                    u = t[:]
                    if not u[MODE]:       # the player knows her habits, not which order comes next
                        u[S['cursor']] = r.randrange(len(E.seq))
                    advance(E, u)
                    s += rollout(w, E, u, b.deck, disc, held, g, thr, r, depth)
                s /= len(seeds)
                if x is None or s > x:
                    x = s
        if x > best[0]:
            best = (x, p, None)
    return best[1], best[2]


# What the prize is worth to the captain in this contact, percent, when it is not the ship's own prize_weight_percent.
# patrol: a Crown patrol sells for about half a fair merchantman (economy.json targets). landfall: a final-voyage hunter's
# prize never counts toward the threshold, so only getting past her matters.
STAKES = {'prize': None, 'patrol': 50, 'landfall': 0}
OFFICERS = ['crew.mercer', 'crew.shaw', 'crew.baptiste', 'crew.cole', 'crew.rooke']
DARK, HURT, RISK, QUARTER, DRY, BATTLE = 1, 2, 4, 8, 16, 32      # flag bits of a battle record: conditions.json aftermath.state_paths


def play(w, eid, deck, bot, seed, ship='full', chase=False, samples=4, depth=6, log=None, weight=None, strike=True, refuse=False,
         engaged=False):
    """One battle. ship: a name from SHIPS or (hull, rigging, crew, readiness, powder). weight: what the prize is worth
    to this captain, percent, when the contact is not a plain prize. refuse=True: when the bot strikes, the same battle
    is also played on from that moment by a captain who does not; that record is returned in the last field.
    engaged=True: the battle opens the way a contact does when the captain attacks at once (voyage.json contact_flow):
    a ship that runs starts at chase range with 1 Escape, a ship that hunts gives the player Position +1."""
    rng = random.Random(seed)
    b = Battle(w, eid, w.decks[deck] if isinstance(deck, str) else deck, rng, ship, chase, engaged)
    v, E = b.v, b.e
    if weight is not None:
        v[WEIGHT] = weight
    goals = goals_for(w, b.deck, bot)
    if chase and E.role == 'evade':
        goals = ('flee',)
    return _fight(b, bot, goals, samples, depth, log, strike, refuse, v[:5], [0, 0, 0])


def _fight(b, bot, goals, samples, depth, log, strike, refuse, start, seen):
    """seen: [became a battle, flag bits, officer bits] gathered so far."""
    w, v, E, rng = b.w, b.v, b.e, b.rng
    other, before = None, v[:]
    while True:
        was = v[MODE]
        start_turn(w, v)
        b.draw()
        if v[PSUNK]:                       # fire sank her in step 2: `before` stays the last turn her captain could still have struck
            plan, order, o = (), None, 1
        else:
            before = v[:]
            t = v[:]
            t[POOL] = 0
            E.run[v[INTENT]](t)
            risk = RISK if t[PSUNK] else 0
            plan, order = decide(b, bot, goals, samples, depth, strike)
            if order == 'concede' and refuse:
                c = copy_battle(b)
                other = _fight(c, bot, goals, samples, depth, None, False, False, start, list(seen))
            if log is not None:
                log(b, plan, order)
            o = resolve(w, E, v, plan, order)
            seen[1] |= risk
            if order is None:
                for c in plan:
                    k = w.cards[c]
                    if k.credit and (v[CAP] or not k.captures):
                        seen[2] |= 1 << OFFICERS.index(k.credit)
                    if k.quarter:
                        seen[1] |= QUARTER
            if v[POWDER] == 0:
                seen[1] |= DRY
        if o:
            break
        b.clean(plan)
        if was and not v[MODE]:
            seen[0], seen[1] = 1, seen[1] | BATTLE
            b.deck, b.hand, b.disc, b.exh = b.deck + b.hand + b.disc + b.exh, [], [], []
            rng.shuffle(b.deck)
        advance(E, v)
        if v[TURN] > 40:
            raise RuntimeError('battle did not end: ' + E.id)
    if v[EHULL] < v[MX + EHULL] or v[ECREW] < v[MX + ECREW]:
        seen[1] |= HURT
    if v[S['dark_p']] and o == 6:
        seen[1] |= DARK
    end = before if o == 1 else v          # a sunk ship reports how she stood when her captain could still have struck
    share = v[PRIZE] / max(1, v[MX + PRIZE]) if o in (4, 5) else 0.0
    return (OUT[o], start[0] - end[HULL], start[1] - end[RIG], start[2] - end[CREW], start[3] - end[READY], start[4] - end[POWDER],
            round(share, 2), v[TURN], int(seen[1] & DARK), seen[0], v[S['missed']], worth(v, o), seen[1], seen[2], other)


def copy_battle(b):
    c = Battle.__new__(Battle)
    c.w, c.e, c.v = b.w, b.e, b.v[:]
    c.deck, c.hand, c.disc, c.exh = b.deck[:], b.hand[:], b.disc[:], b.exh[:]
    c.rng = random.Random()
    c.rng.setstate(b.rng.getstate())
    return c


# ---------------------------------------------------------------- legacy golden fixtures
def _flat(st):
    out = {}
    for side in ('player', 'enemy'):
        for k in ('hull', 'rigging', 'crew', 'readiness', 'powder', 'resolve', 'escape_progress'):
            if isinstance(st.get(side), dict) and k in st[side]:
                out['%s.%s' % (side, k)] = st[side][k]
    for src in (st, st.get('combat') if isinstance(st.get('combat'), dict) else {}):
        for k in ('range', 'position', 'prize_integrity'):
            if k in src:
                out['combat.' + k] = RANGES.index(src[k]) if k == 'range' else src[k]
    return out


def legacy_check():
    """Replays every golden fixture of prototypes/combat, branch included, on this engine."""
    w = world(True)
    short = {'hc': 'hold_course', 'board': 'board_and_seize', 'trim': 'trim_sails', 'come': 'come_about', 'fire': 'fire_round',
             'chain': 'chain_shot', 'brace': 'brace', 'rally': 'rally_hands', 'jury': 'jury_rig', 'break': 'break_off'}
    bad = values = battles = 0
    for f in sorted(glob.glob(os.path.join(OLD, 'fixtures', '*.json'))):
        base = json.load(open(f))
        for d in [base] + base.get('alternate_branches', []):
            battles += 1
            E = w.enemies[base['enemy_id']]
            b = Battle(w, base['enemy_id'], [], random.Random(0))
            v = b.v
            for k, x in _flat(d.get('initial_overrides') or base['initial_overrides']).items():
                v[X[k]] = x
            inst = base['initial_inventory'].get('instances') or {}
            diffs, o = [], 0
            for t in d['turns']:
                start_turn(w, v)
                v[INTENT] = E.ids.index(t['bound_enemy_intent'])
                q = []
                for x in t['player_queue']:
                    i = inst.get(x)
                    q.append(i if isinstance(i, str) else 'prototype.combat.' + (x.split('#')[0] if '#' in x else short[x.split('-')[0]]))
                q = sorted((w.cix[c] for c in q), key=lambda c: w.cards[c].phase)
                acc = 'accept' in json.dumps(t.get('system_order')).lower() if t.get('system_order') else False
                order = None
                if acc:
                    order = 'accept' if w.offers[v[OFFER] - 1]['terms']['result'] == 'enemy_surrender' else 'concede'
                o = resolve(w, E, v, tuple(q), order)
                key = [k for k in t if 'state' in k and 'end' in k] or [k for k in t if 'state' in k]
                for a, want in (_flat(t[key[0]]) if key else {}).items():
                    values += 1
                    if v[X[a]] != want:
                        diffs.append((t['turn'], a, v[X[a]], want))
                if not o:
                    v[TURN] += 1
            want = d.get('expected_outcome')
            ok = OUT[o] == want and not diffs
            bad += not ok
            print('%-46s %-16s %s' % (os.path.basename(f) if d is base else '   branch ' + d['branch_id'], OUT[o],
                                      'OK' if ok else 'DIFFERENT want %s %s' % (want, diffs[:4])))
    print('legacy-check: %d battles, %d state values, %d with differences' % (battles, values, bad))
    return bad == 0



# ---------------------------------------------------------------- lint and C6
FACE_MAX = 70
CARD_KEYS = {'id', 'name', 'text', 'face', 'pool', 'archetype', 'rarity', 'officer', 'command_cost', 'powder_cost', 'timing', 'legal_ranges',
             'requirements', 'effects', 'post_commit_fallback', 'destination', 'retain', 'tags', 'order_hint', 'upgrade'}
INTENT_KEYS = {'id', 'name', 'telegraph', 'target_system', 'static_requirements', 'dynamic_requirements', 'effects', 'fallback_effects'}
PLAYER_OPS = {'add', 'damage', 'create_prevention_pool', 'emit_fact', 'capture_ship', 'change_range', 'boarding_toll', 'apply_condition', 'clear_condition'}
ENEMY_OPS = {'add', 'damage', 'change_range', 'emit_fact', 'create_surrender_offer', 'apply_condition'}
CREW_IDS = {'crew.mercer', 'crew.shaw', 'crew.baptiste', 'crew.cole', 'crew.rooke'}
TRACKED = ['player.hull', 'player.rigging', 'player.crew', 'player.readiness', 'player.powder', 'player.escape_progress', 'enemy.hull',
           'enemy.rigging', 'enemy.crew', 'enemy.resolve', 'enemy.escape_progress', 'combat.position', 'combat.range', 'combat.prize_integrity']


def _numbers(effs):
    out = []
    for e in effs:
        if e['op'] in ('add', 'damage', 'create_prevention_pool') and e.get('kind') != 'forced_range_change':
            out.append(abs(e['value']))
        if e['op'] == 'apply_condition':
            out.append(e['turns'])
    return out


def lint():
    """Checks the three data files for closed vocabulary, matching text and C6."""
    w, err = world(), []
    cj = json.load(open(os.path.join(DATA, 'cards.json')))
    ej = json.load(open(os.path.join(DATA, 'enemies.json')))
    readers, writers = collections.defaultdict(set), collections.defaultdict(set)

    def bad(where, msg):
        err.append('%s: %s' % (where, msg))

    def words(where, t):
        if set(t) != {'tr', 'en'} or not all(isinstance(x, str) and x.strip() for x in t.values()):
            bad(where, 'text must be {tr, en}')

    def reads(where, reqs):
        for r in reqs:
            readers[r['state'].replace('_max', '')].add(where)
            if 'value_state' in r:
                readers[r['value_state'].replace('_max', '')].add(where)

    def writes(where, effs, ops):
        for e in effs:
            if e['op'] not in ops:
                bad(where, 'op not allowed here: ' + e['op'])
            if e['op'] in ('add', 'damage'):
                writers[e['target']].add(where)
                if e['op'] == 'add' and e['value'] < 0 and e['target'].split('.')[1] in ('hull', 'rigging', 'crew'):
                    bad(where, 'reductions of hull, rigging and crew must use damage')
            if e['op'] == 'change_range':
                writers['combat.range'].add(where)
            if e['op'] == 'boarding_toll':
                readers['enemy.crew'].add(where)
                writers['player.crew'].add(where)
            reads(where, e.get('when', []))

    ids = [c['id'] for c in cj['cards']]
    if len(ids) != len(set(ids)):
        bad('cards', 'duplicate id')
    for c in cj['cards']:
        k = c['id']
        if set(c) != CARD_KEYS:
            bad(k, 'keys %s' % sorted(set(c) ^ CARD_KEYS))
        if not re.match(r'^card\.[a-z0-9_]+$', k):
            bad(k, 'id shape')
        if (c['officer'] is not None) != (c['pool'] == 'officer') or c['officer'] and c['officer'] not in CREW_IDS:
            bad(k, 'officer')
        if c['powder_cost']:
            readers['player.powder'].add(k)
        words(k, c['name']), words(k, c['text']), words(k, c['upgrade']['text'])
        for face in (c['face'], c['upgrade']['face']):          # the short text on the card itself: 70 characters fit
            words(k, face)
            for lang, t in face.items():
                if len(t) > FACE_MAX:
                    bad(k, 'face %s has %d characters, at most %d' % (lang, len(t), FACE_MAX))
        up = dict(c)
        up.update(c['upgrade']['changes'])
        if not c['upgrade']['changes'] or not set(c['upgrade']['changes']) <= CARD_KEYS:
            bad(k, 'upgrade changes')
        for v, txt in ((c, c['text']), (up, c['upgrade']['text'])):
            for lang in ('tr', 'en'):
                have = set(int(x) for x in re.findall(r'\d+', txt[lang]))
                miss = [n for n in _numbers(v['effects'] + v['post_commit_fallback']) if n not in have]
                if miss:
                    bad(k, '%s text does not state %s' % (lang, miss))
                if (v['destination'] == 'exhaust') != (('Savaşta bir kez' if lang == 'tr' else 'Exhaust') in txt[lang]):
                    bad(k, lang + ' text and destination disagree')
            reads(k, v['requirements'])
            writes(k, v['effects'] + v['post_commit_fallback'], PLAYER_OPS)
            st = [dict(r, **{'class': 'dynamic'}) for r in v['requirements'] if r['class'] == 'static']
            for r in st:
                if r not in v['requirements']:
                    bad(k, 'static requirement without its dynamic twin: ' + r['state'])
    for name, d in cj['decks'].items():
        L = expand(d['cards'])
        want = {'start_13': (13, 13), 'archetype_18': (18, 18), 'late_21': (18, 22)}[d['stage']]
        if not want[0] <= len(L) <= want[1]:
            bad('deck ' + name, '%d cards' % len(L))
    for e in ej['enemies']:
        words(e['id'], e['name']), words(e['id'], e['description'])
        own = [i['id'] for i in e['intents']]
        used = e['selection_policy']['sequence'] + [b['intent'] for b in e['selection_policy']['branches']] + e['chase_plan']['sequence']
        if set(used) != set(own):
            bad(e['id'], 'intents unused or undefined: %s' % sorted(set(used) ^ set(own)))
        if not e['selection_policy']['branches']:
            bad(e['id'], 'no state-dependent branch')
        for b in e['selection_policy']['branches']:
            words(b['id'], b['tell'])
            reads(b['id'], b['when'])
        for i in e['intents']:
            if set(i) != INTENT_KEYS:
                bad(i['id'], 'keys')
            words(i['id'], i['name']), words(i['id'], i['telegraph'])
            reads(i['id'], i['static_requirements'] + i['dynamic_requirements'])
            writes(i['id'], i['effects'], ENEMY_OPS)
            writes(i['id'], i['fallback_effects'], ENEMY_OPS - {'create_surrender_offer'})
        for r in e['surrender_policy']['player_demand_response']['rules']:
            reads(e['id'] + '.surrender_policy', r['requirements'])
    for c in w.cond['system_conditions']:
        words(c['id'], c['name']), words(c['id'], c['text'])
        readers[c['state']].add(c['id'])
    for c in w.cond['authored_conditions']:
        words(c['id'], c['name']), words(c['id'], c['text'])
    readers['combat.prize_integrity'].add('aftermath.prize_value')
    readers['player.hull'].add('outcome.sunk_in_combat')
    readers['enemy.hull'].add('outcome.enemy_sunk')
    readers['player.escape_progress'].add('outcome.player_escape')
    readers['enemy.escape_progress'].add('outcome.enemy_escape')
    print('C6  value                     read by  changed by   example reader')
    ok6 = True
    for s in TRACKED:
        r, wr = readers[s], writers[s]
        if s == 'player.powder' and not wr:
            wr = {'powder cost of %d cards' % len(r)}
        ok6 &= bool(r) and bool(wr)
        ex = sorted(r, key=lambda x: (not x.startswith('condition.system'), x))
        print('    %-25s %5d %9d      %s' % (s, len(r), len(wr), ex[0] if ex else 'NOBODY'))
    for x in err:
        print('LINT ' + x)
    print('lint: %d cards, %d enemies, %d problems, C6 %s' % (len(ids), len(ej['enemies']), len(err), 'PASS' if ok6 else 'FAIL'))
    return not err and ok6


# ---------------------------------------------------------------- measuring
FIELDS = ['outcome', 'hull_loss', 'rigging_loss', 'crew_loss', 'readiness_loss', 'powder_used', 'prize_integrity_share', 'turns',
          'parted_at_nightfall', 'chase_became_battle', 'chase_points_short', 'worth', 'flags', 'officers', 'if_refused']


def _job(a):
    e, deck, bot, ship, chase, samples, depth, engaged, seed = a
    return play(world(), e, deck, bot, seed, ship, chase, samples, depth, engaged=engaged)


def run(cells, workers, base=0, engaged=False):
    """cells: list of (enemy, deck, bot, ship, chase, samples, n). Returns {cell key: [battle tuples]}."""
    J, K = [], []
    for e, d, b, sh, ch, sm, n in cells:
        for s in range(n):
            J.append((e, d, b, sh, ch, sm, 6, engaged, base + s))
            K.append((e, d, b, sh, ch, sm))
    G = collections.OrderedDict()
    if workers > 1:
        with Pool(workers) as p:
            R = p.map(_job, J, chunksize=16)
    else:
        R = list(map(_job, J))
    for k, r in zip(K, R):
        G.setdefault(k, []).append(r)
    return G


def share(L, *names):
    return 100.0 * sum(r[0] in names for r in L) / max(1, len(L))


def fail(L):
    return share(L, 'sunk_in_combat', 'player_surrender')


def success(L):
    return share(L, 'capture', 'enemy_surrender')


def med(L, i=7, q=0.5):
    s = sorted(r[i] for r in L)
    return s[min(len(s) - 1, int(q * len(s)))]


def avg(L, i):
    return sum(r[i] for r in L) / max(1, len(L))


ARCH = ['boarding', 'gunnery', 'intimidation']
SEVEN = ['starter'] + ARCH


def by_tier(w, t, role=None):
    """Enemies of a tier. role: 'pursue' for ships that run from the player, 'evade' for ships that hunt her."""
    return [e for e in w.enemies if w.enemies[e].tier == t and role in (None, w.enemies[e].role)]


def foes_for(w, tier, stakes='prize', chase_role=None):
    """Who can appear in a contact. A patrol or a final-voyage hunter is always a ship that hunts, never a trader;
    a chase only holds ships whose chase_plan.player_role is the role the captain plays."""
    return by_tier(w, tier, chase_role or (None if stakes == 'prize' else 'evade'))


def pick(G, enemies=None, decks=None, bot=None, ship='full', chase=False, samples=None):
    out = []
    for (e, d, b, sh, ch, sm), L in G.items():
        if (enemies is None or e in enemies) and (decks is None or d in decks) and b == bot and sh == ship and ch == chase and (samples is None or sm == samples):
            out += L
    return out


def row(name, L):
    win = [r for r in L if r[0] in ('capture', 'enemy_surrender')]
    print('  %-46s n%-5d success %3.0f  fail %3.0f  escape %3.0f  lost quarry %3.0f  sunk her %2.0f | turns %d (95%% %d, max %d) | hull -%.1f crew -%.1f powder -%.1f prize %.2f' % (
        name, len(L), success(L), fail(L), share(L, 'player_escape'), share(L, 'enemy_escape'), share(L, 'enemy_sunk'),
        med(L), med(L, 7, 0.95), max(r[7] for r in L), avg(L, 1), avg(L, 3), avg(L, 5), avg(win, 6)))


def chase_rows(w, G, T, decks, bot):
    """Short chases with a full ship. A hunted ship always gets away; what counts is the price."""
    for t in T:
        for role in ('pursue', 'evade'):
            foes = [e for e in T[t] if w.enemies[e].role == role]
            L = pick(G, foes, decks, bot, 'full', True)
            if not L:
                continue
            name = '%s %s %s %s tier' % (bot, '+'.join(x[:5] for x in decks), role, t)
            caught = [r for r in L if r[9] or r[0] == 'enemy_surrender' and not r[9]]
            if role == 'pursue':
                print('  %-46s n%-5d caught %3.0f  took a prize %3.0f  fail %3.0f  | hull -%.1f' % (name, len(L), 100.0 * len(caught) / len(L), success(L), fail(L), avg(L, 1)))
            else:
                print('  %-46s n%-5d away unhurt by the price %3.0f  fail %3.0f  | hull -%.1f rigging -%.1f' % (
                    name, len(L), 100.0 * sum(r[0] == 'player_escape' and not r[10] for r in L) / len(L), fail(L), avg(L, 1), avg(L, 2)))


def measure(n, workers, extra, base=0, opening='start'):
    """Plays the C1-C5 matrix and prints pass or fail for each criterion.
    opening 'start': every battle opens as enemies.json start says. 'contact': as a contact opens when the captain attacks at once."""
    w = world()
    t0 = time.time()
    E = list(w.enemies)
    T = {t: by_tier(w, t) for t in ('easy', 'normal', 'hard')}
    cells = [(e, 'starter', 'passive', sh, False, 4, 10) for e in E for sh in ('full', 'damaged')]
    cells += [(e, 'starter', 'random', 'full', False, 4, 1000) for e in E]
    cells += [(e, d, 'greedy', 'full', False, 4, max(40, n)) for e in E for d in ['starter']]
    cells += [(e, d, 'competent', 'full', False, 4, n) for e in E for d in SEVEN]
    if extra:
        cells += [(e, d, 'random', 'damaged', False, 4, 400) for e in E for d in ['starter']]
        cells += [(e, d, 'competent', ship, False, 4, max(20, n // 2)) for e in E for d in SEVEN for ship in ('worn', 'damaged')]
        cells += [(e, d, 'competent', 'full', True, 4, max(20, n // 2)) for e in E for d in SEVEN]
        cells += [(e, 'starter', 'random', 'full', True, 4, 400) for e in E]
    G = run(cells, workers, base, opening == 'contact')
    print('PER ENEMY, full ship, opening: ' + opening)
    for bot, decks in (('passive', ['starter']), ('random', ['starter']), ('greedy', ['starter']), ('competent', SEVEN)):
        for d in decks:
            for e in E:
                row('%s %s vs %s' % (bot, d, e[6:]), pick(G, [e], [d], bot))
    if extra:
        print('PER TIER, damaged ship (Hull 15, Rigging 10, Crew 34, Readiness 7, Powder 7)')
        for bot, decks in (('random', ['starter']), ('competent', SEVEN)):
            for t in T:
                row('%s %s vs %s tier' % (bot, '+'.join(x[:5] for x in decks), t), pick(G, T[t], decks, bot, 'damaged'))
        print('PER TIER, worn ship (Hull 22, Rigging 14, Crew 42, Readiness 8, Powder 9)')
        for decks in (['starter'], ARCH):
            for t in T:
                row('competent %s vs %s tier' % ('+'.join(x[:5] for x in decks), t), pick(G, T[t], decks, 'competent', 'worn'))
        print('PER TIER, short chases, full ship')
        for bot, decks in (('competent', ['starter']), ('competent', ARCH), ('random', ['starter'])):
            chase_rows(w, G, T, decks, bot)
    res = []

    def crit(i, ok, text):
        res.append(ok)
        print('%s %-4s %s' % (i, 'PASS' if ok else 'FAIL', text))
    print('CRITERIA')
    P = pick(G, None, None, 'passive') + pick(G, None, None, 'passive', 'damaged')
    crit('C1', success(P) + share(P, 'enemy_sunk') == 0, 'doing nothing took a prize in %.0f%% of %d battles' % (success(P) + share(P, 'enemy_sunk'), len(P)))
    rn, rh = fail(pick(G, T['normal'], ['starter'], 'random')), fail(pick(G, T['hard'], ['starter'], 'random'))
    each = ', '.join('%s %.0f' % (e[6:], fail(pick(G, [e], ['starter'], 'random'))) for e in T['normal'] + T['hard'])
    crit('C2', 5 <= rn <= 25 and 25 <= rh <= 60, 'random play sinks: normal %.1f%% (5-25), hard %.1f%% (25-60) [%s]' % (rn, rh, each))
    cn, ch = fail(pick(G, T['normal'], SEVEN, 'competent')), fail(pick(G, T['hard'], SEVEN, 'competent'))
    each = ', '.join('%s %s' % (e[6:], '/'.join('%.0f' % fail(pick(G, [e], [d], 'competent')) for d in SEVEN)) for e in T['normal'] + T['hard'])
    crit('C3', cn <= 12 and 12 <= ch <= 40, 'competent play sinks or strikes: normal %.1f%% (max 12), hard %.1f%% (12-40) [%s]' % (cn, ch, each))
    M = pick(G, None, SEVEN, 'competent')
    tm = {t: med(pick(G, T[t], SEVEN, 'competent')) for t in T}
    crit('C4', 6 <= med(M) <= 9 and all(6 <= x <= 9 for x in tm.values()) and med(M, 7, 0.95) <= 12, 'median %d turns (easy %d, normal %d, hard %d), 95%% within %d, longest %d' % (
        med(M), tm['easy'], tm['normal'], tm['hard'], med(M, 7, 0.95), max(r[7] for r in M)))
    # The criteria speak of tiers. This stricter line asks the same of every single ship, so that no ship hides behind an average.
    lim = {'normal': ((5, 25), (0, 12)), 'hard': ((25, 60), (12, 40))}
    out = []
    for t in lim:
        for e in T[t]:
            for name, (lo, hi), x in (('random', lim[t][0], fail(pick(G, [e], ['starter'], 'random'))), ('competent', lim[t][1], fail(pick(G, [e], SEVEN, 'competent')))):
                if not lo <= x <= hi:
                    out.append('%s %s %.1f%% (%d-%d)' % (e[6:], name, x, lo, hi))
    print('     each ship inside the C2 and C3 range of her tier: ' + ('yes' if not out else 'NO, ' + '; '.join(out)))
    s = {d: success(pick(G, T['normal'], [d], 'competent')) for d in ARCH}
    crit('C5', max(s.values()) - min(s.values()) < 20, 'success against normal enemies: ' + ', '.join('%s %.0f%%' % x for x in s.items()) + ' (starter %.0f%%)' % success(pick(G, T['normal'], ['starter'], 'competent')))
    print('%d battles in %.0f s, %d workers' % (sum(map(len, G.values())), time.time() - t0, workers))
    return all(res)


BANDS = [('healthy', 26, 30), ('worn', 16, 25), ('damaged', 1, 15)]


def entry_state(rng):
    """How ships really arrive at a fight during a run: half of them freshly outfitted, half anywhere between that and a wreck."""
    if rng.random() < 0.5:
        return (rng.randint(26, 30), rng.randint(14, 18), rng.randint(42, 48), rng.randint(7, 10), rng.randint(8, 12))
    h = rng.randint(5, 27)
    return (h, max(0, min(18, h * 18 // 30 + rng.randint(-5, 6))), rng.randint(28, 48), rng.randint(1, 10), rng.randint(0, 12))


def _entry_job(a):
    """One measured battle for outcomes.json, with the refused-to-strike branch."""
    mode, role, tier, stakes, stage, pol, i = a
    w = world()
    rng = random.Random('%s/%s/%s/%s/%s/%s/%d' % a)
    foes = foes_for(w, tier, stakes, role)
    decks = _stage_decks(stage)
    foe, deck, ship = foes[i % len(foes)], decks[i // len(foes) % len(decks)], entry_state(rng)
    r = play(w, foe, deck, pol, rng.getrandbits(40), ship, mode == 'chase', weight=STAKES[stakes], refuse=True, engaged=mode == 'battle')

    def rec(x):
        return [OUT.index(x[0]) - 1] + list(x[1:6]) + [int(round(100 * x[6]))]
    row = [w_index(w, foe), STYLES.index(deck.split('_')[0])] + list(ship) + rec(r) + [r[12], r[13], r[7]]
    return row + (rec(r[14]) + [r[14][12], r[14][13]] if r[14] else [])


STYLES = ['starter', 'boarding', 'gunnery', 'intimidation']


def _stage_decks(stage):
    return {'start_13': ['starter'], 'archetype_18': ARCH, 'late_21': [d + '_late' for d in ARCH]}[stage]


def export(n, workers):
    """Writes outcomes.json: single battles, each with the exact ship that entered it and the exact ship that left."""
    w = world()
    t0 = time.time()
    stages = ('start_13', 'archetype_18', 'late_21')
    tiers = ('easy', 'normal', 'hard')
    plan = [('battle', None, t, 'prize', st, 'competent', n) for t in tiers for st in stages]
    plan += [('battle', None, 'hard', 'patrol', st, 'competent', n) for st in stages]
    plan += [('battle', None, 'hard', 'landfall', 'late_21', pol, 3 * n // 2) for pol in ('competent', 'cautious')]
    plan += [('battle', None, t, 'prize', st, pol, 3 * n // 4) for pol in ('fighter', 'random') for t in tiers for st in stages]
    plan += [('battle', None, 'hard', 'patrol', st, pol, 3 * n // 4) for pol in ('fighter', 'random') for st in stages]
    # 'pursue' comes first on purpose: a reader that ignores player_role keeps the last cell, which is the hunted one it always had.
    plan += [('chase', role, t, 'prize', st, pol, n // 2) for role in ('pursue', 'evade') for pol in ('competent', 'random')
             for t in tiers if by_tier(w, t, role) for st in stages]
    jobs = [c[:6] + (i,) for c in plan for i in range(c[6])]
    with Pool(workers) as p:
        rows = p.map(_entry_job, jobs, chunksize=12)
    names, fights, at = OUT[1:], [], 0
    for mode, role, tier, stakes, stage, pol, k in plan:
        L, at = rows[at:at + k], at + k
        summary = {}
        for band, lo, hi in BANDS:
            B = [r for r in L if lo <= r[2] <= hi]
            if B:
                end = [r for r in B if names[r[7]] in ('player_surrender', 'sunk_in_combat')]
                lived = [r for r in end if len(r) > 17 and names[r[17]] != 'sunk_in_combat']
                summary[band] = {'battles': len(B), 'outcome_percent': {o: round(100.0 * sum(names[r[7]] == o for r in B) / len(B), 1) for o in names if any(names[r[7]] == o for r in B)},
                                 'average_loss': dict((x, round(sum(r[8 + j] for r in B) / len(B), 1)) for j, x in enumerate(('hull', 'rigging', 'crew', 'readiness', 'powder'))),
                                 **({'survived_after_refusing_to_strike_percent': round(100.0 * len(lived) / len(end), 1)} if end else {})}
        fights.append({'mode': mode, 'player_role': role, 'tier': tier, 'stakes': stakes, 'deck_stage': stage, 'policy': pol, 'summary_by_hull_at_start': summary, 'battles': L})
    data = {'schema_version': 3, 'generated_by': 'python3 tools/foundation/combat_sim.py --export --games %d' % n,
            'warning': 'Bot results. They describe the rules, not human players.',
            'policies': {'competent': 'rollout bot: may win, flee or strike', 'fighter': 'same bot, never chooses to flee', 'cautious': 'same bot, always tries to flee', 'random': 'any legal set of cards, never strikes'},
            'player_roles': {'pursue': 'chase only: the captain hunts a ship that runs; a ship that does not submit when caught fights on in the same record, see chase_became_battle',
                             'evade': 'chase only: the captain is hunted and always gets away, at a price', 'null': 'full battle'},
            'openings': {'battle': 'as a contact opens when the captain attacks at once (voyage.json contact_flow): a ship that runs starts at chase range with 1 Escape, a ship that hunts gives the player Position +1',
                         'chase': 'chase range, Position 0'},
            'stakes': {'prize': 'the prize is worth prize_weight_percent', 'patrol': 'the prize is worth %d percent; only ships that hunt' % STAKES['patrol'],
                       'landfall': 'final voyage hunter: the prize is worth nothing; only ships that hunt'},
            'bands': {b: 'Hull %d-%d at the start' % (lo, hi) for b, lo, hi in BANDS},
            'enemies': [{'enemy': e, 'tier': w.enemies[e].tier, 'chase_player_role': w.enemies[e].role, 'prize_weight_percent': w.enemies[e].d['prize_weight_percent']} for e in w.enemies],
            'styles': STYLES, 'outcomes': names, 'officers': OFFICERS,
            'flag_bits': {'parted_at_nightfall': DARK, 'enemy_was_hurt': HURT, 'sink_risk_was_revealed': RISK, 'quarter_was_promised': QUARTER, 'powder_reached_zero': DRY, 'chase_became_battle': BATTLE},
            'battle_fields': ['enemy_index', 'style_index', 'hull', 'rigging', 'crew', 'readiness', 'powder', 'outcome_index', 'hull_loss', 'rigging_loss', 'crew_loss',
                              'readiness_loss', 'powder_used', 'prize_left_percent', 'flags', 'officer_bits', 'turns', 'then, only when the bot struck: the same battle had the captain refused',
                              'outcome_index', 'hull_loss', 'rigging_loss', 'crew_loss', 'readiness_loss', 'powder_used', 'prize_left_percent', 'flags', 'officer_bits'],
            'notes': ['Fields 3-7 are the ship at the start. Minus losses are repairs made during the battle.',
                      'A sunk ship reports her state at the start of the last turn in which her captain could still have struck.',
                      'sink_risk_was_revealed is set only when a revealed intent could really have sunk the ship, so refusing to strike without that danger earns nothing.',
                      'In a chase record without chase_became_battle a prize is worth chase_mode.prize_value_percent; with it, the full value.',
                      'Draw whole rows, never averages: losses and outcomes belong together.'],
            'fights': fights}
    with open(os.path.join(DATA, 'outcomes.json'), 'w') as f:
        txt = json.dumps(data, ensure_ascii=False, indent=1)
        f.write(re.sub(r'\[\s+(-?[\d.]+,\s+)+-?[\d.]+\s+\]', lambda m: re.sub(r'\s+', '', m.group(0)), txt) + '\n')
    print('outcomes.json: %d kinds of fight, %d battles in %.0f s' % (len(fights), len(jobs), time.time() - t0))


def w_index(w, e):
    return list(w.enemies).index(e)


def trace(eid, deck, seed, bot, ship, chase):
    w = world()

    def nm(c):
        return w.cards[c].d['name']['en'] + ('+' if w.cards[c].id.endswith('+') else '')

    def log(b, plan, order):
        v = b.v
        print('T%-2d %-9s pos %+d | you H%d R%d C%d Rd%d P%d Esc%d | %s H%d R%d C%d Res%d Esc%d prize %d' % (
            v[TURN], RANGES[v[RANGE]], v[POS], v[0], v[1], v[2], v[3], v[4], v[ESC], b.e.id[6:], v[EHULL], v[ERIG], v[ECREW], v[RESOLVE], v[EESC], v[PRIZE]))
        print('    intent %-22s hand: %s' % (b.e.d['intents'][v[INTENT]]['name']['en'], ', '.join(map(nm, b.hand))))
        print('    plays  %s' % (order or ' + '.join(map(nm, plan)) or 'nothing'))
    r = play(w, eid, deck, bot, seed, ship, chase, log=log)
    print(dict(zip(FIELDS, r)))


def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--legacy-check', action='store_true')
    a.add_argument('--lint', action='store_true')
    a.add_argument('--measure', action='store_true')
    a.add_argument('--damaged', action='store_true', help='with --measure: also play the worn and the damaged ship and the short chases')
    a.add_argument('--export', action='store_true')
    a.add_argument('--games', type=int, default=80, help='battles per enemy and deck for the competent bot')
    a.add_argument('--workers', type=int, default=3)
    a.add_argument('--opening', default='start', choices=['start', 'contact'], help='with --measure: how battles open')
    a.add_argument('--trace', metavar='ENEMY')
    a.add_argument('--deck', default='starter')
    a.add_argument('--bot', default='competent')
    a.add_argument('--ship', default='full', choices=list(SHIPS))
    a.add_argument('--chase', action='store_true')
    a.add_argument('--seed-base', type=int, default=0, help='with --measure: use another set of random battles')
    a.add_argument('--seed', type=int, default=1)
    o = a.parse_args()
    ok = True
    if o.legacy_check:
        ok &= legacy_check()
    if o.lint:
        ok &= lint()
    if o.measure:
        ok &= measure(o.games, o.workers, o.damaged, o.seed_base, o.opening)
    if o.export:
        export(o.games, o.workers)
    if o.trace:
        trace(o.trace, o.deck, o.seed, o.bot, o.ship, o.chase)
    if not (o.legacy_check or o.lint or o.measure or o.export or o.trace):
        a.print_help()
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
