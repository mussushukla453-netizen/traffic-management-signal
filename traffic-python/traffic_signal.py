"""Smart Traffic Signal Management System - simulation core (pure Python).

Compares a fixed-timer signal with a density-based (smart) signal on a
four-way intersection. Vehicles are generated with a seeded random generator,
so both signals always see exactly the same traffic.
"""
from collections import deque
from math import ceil

LANES = ["North", "East", "South", "West"]           # signal order
WEIGHT = {"bike": 0.5, "car": 1.0, "bus": 2.5}       # density weight of a vehicle
CLEAR_TIME = {"bike": 1.6, "car": 2.0, "bus": 3.2}   # seconds to clear the stop line

MIN_GREEN = 10     # seconds, minimum green for a lane
AVAILABLE = 60     # seconds shared according to density
MAX_GREEN = 60     # seconds, maximum green for a lane
FIXED_GREEN = 30   # seconds, green of the fixed timer
YELLOW = 3         # seconds
DT = 0.1           # simulation step in seconds
SEED = 42

UNBALANCED = [8, 3.5, 2, 3]   # vehicles per minute: North, East, South, West
BALANCED = [4, 4, 4, 4]


def _imul(a, b):
    """32-bit integer multiply, like Math.imul in JavaScript."""
    return (a * b) & 0xFFFFFFFF


def mulberry32(seed):
    """Small seeded random generator (same sequence as the web version)."""
    s = seed & 0xFFFFFFFF

    def rnd():
        nonlocal s
        s = (s + 0x6D2B79F5) & 0xFFFFFFFF
        t = _imul(s ^ (s >> 15), 1 | s)
        t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return rnd


class Sim:
    """One intersection, one signal mode ('smart' or 'fixed')."""

    def __init__(self, mode, rates, seed=SEED):
        self.mode = mode
        self.rates = rates                       # vehicles per minute per lane
        self.t = 0.0
        self.arrival_rng = [mulberry32(seed + i * 101) for i in range(4)]
        self.type_rng = [mulberry32(seed + i * 977 + 5) for i in range(4)]
        self.queues = [deque() for _ in range(4)]    # each item: (type, arrival time)
        self.crossing = deque()                      # vehicles just crossing (for drawing)
        self.cur = 0                                 # lane that has the signal now
        self.phase = "G"                             # 'G' green, 'Y' yellow
        self.passed = 0
        self.wait_sum = 0.0
        self.max_queue = 0
        self.release_in = 0.0
        self._begin_green()

    # ---- density and green time ----
    def density(self, lane):
        return sum(WEIGHT[v[0]] for v in self.queues[lane])

    def _begin_green(self):
        d = [self.density(i) for i in range(4)]
        total = sum(d)
        if self.mode == "fixed":
            self.green = FIXED_GREEN
        else:
            share = d[self.cur] / total if total else 0
            self.green = min(MAX_GREEN, MIN_GREEN + share * AVAILABLE)
        self.left = self.green
        self.phase = "G"
        self.release_in = 0.0

    # ---- one simulation step of 0.1 s ----
    def step(self):
        self.t += DT
        for i in range(4):
            q = self.queues[i]
            if self.arrival_rng[i]() < self.rates[i] / 60 * DT:
                r = self.type_rng[i]()
                q.append(("bike" if r < 0.4 else "car" if r < 0.9 else "bus", self.t))
            self.max_queue = max(self.max_queue, len(q))
        self.left -= DT
        if self.phase == "G":
            self.release_in -= DT
            q = self.queues[self.cur]
            if self.release_in <= 0 and q:
                vtype, arrived = q.popleft()
                self.wait_sum += self.t - arrived
                self.passed += 1
                self.release_in = CLEAR_TIME[vtype]
                self.crossing.append((self.cur, vtype, self.t))
        while self.crossing and self.t - self.crossing[0][2] > 2.5:
            self.crossing.popleft()
        if self.left <= 0:
            if self.phase == "G":
                self.phase, self.left = "Y", YELLOW
            else:
                self.cur = (self.cur + 1) % 4
                self._begin_green()

    def run_until(self, seconds):
        while self.t < seconds - 1e-9:
            self.step()

    # ---- statistics ----
    def waiting(self):
        return sum(len(q) for q in self.queues)

    def average_wait(self):
        """Average waiting time of all vehicles, including those still waiting."""
        total, n = self.wait_sum, self.passed
        for q in self.queues:
            for _, arrived in q:
                total += self.t - arrived
                n += 1
        return total / n if n else 0.0

    def signal_text(self, lane):
        if lane != self.cur:
            return "Red"
        return f"Green ({ceil(self.left)} s left)" if self.phase == "G" else "Yellow"


def run_hour(mode, rates, seconds=3600, sample_every=300):
    """Simulate one hour and return the summary and the wait-time series."""
    sim = Sim(mode, list(rates))
    series, next_sample = [], sample_every
    while sim.t < seconds - 1e-9:
        sim.step()
        if sim.t >= next_sample - 1e-9:
            series.append(round(sim.average_wait(), 1))
            next_sample += sample_every
    return {
        "avg_wait": round(sim.average_wait(), 1),
        "max_queue": sim.max_queue,
        "passed": sim.passed,
        "still_waiting": sim.waiting(),
        "series": series,
    }
