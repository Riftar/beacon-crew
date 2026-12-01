"""An inspectable utility AI match over a fictional beacon arena."""

from collections import Counter, deque
from dataclasses import dataclass
from random import Random


MAP = (
    "...............",
    "....#..*..#....",
    ".A..#.....#..B.",
    "......#.#......",
    ".A.....*.....B.",
    "......#.#......",
    ".A..#.....#..B.",
    "....#..*..#....",
    "...............",
)
WIDTH, HEIGHT = len(MAP[0]), len(MAP)
WALKABLE = {(x, y) for y, row in enumerate(MAP) for x, char in enumerate(row) if char != "#"}
BEACONS = tuple((7, y) for y in (1, 4, 7))
PADS = {"amber": tuple((1, y) for y in (2, 4, 6)), "blue": tuple((13, y) for y in (2, 4, 6))}
ROLES = ("Runner", "Keeper", "Link")
MAX_ENERGY = 10


@dataclass
class Bot:
    id: str
    team: str
    role: str
    point: tuple
    lane: int
    energy: int = MAX_ENERGY
    last: str = "Ready"


@dataclass(frozen=True)
class Option:
    action: str
    target: tuple
    score: int
    reason: str

    def payload(self):
        return {"action": self.action, "target": self.target, "score": self.score, "reason": self.reason}


def neighbors(point):
    x, y = point
    return ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def paths(start, occupied):
    """Return reachable tiles with their distance and first step."""
    frontier = deque([start])
    result = {start: (0, start)}
    while frontier:
        point = frontier.popleft()
        distance, first = result[point]
        for neighbor in neighbors(point):
            if neighbor in WALKABLE and neighbor not in occupied and neighbor not in result:
                result[neighbor] = distance + 1, neighbor if distance == 0 else first
                frontier.append(neighbor)
    return result


def decide(bot, allies, reach, claims, pads):
    options = [Option("Wait", bot.point, 5, "Stay on the current tile.")]
    for target in BEACONS:
        if target not in reach:
            continue
        distance, _ = reach[target]
        at_beacon = target == bot.point
        lane_bonus = max(0, 11 - 4 * abs(bot.lane - target[1]))
        role_bonus = 12 if bot.role == "Keeper" and at_beacon else 6 if bot.role == "Runner" else 0
        score = 59 - 3 * distance + lane_bonus + role_bonus
        score -= (8 - min(8, bot.energy)) * 3 + 26 * claims[target]
        if at_beacon:
            score += 10
        action = "Hold beacon" if at_beacon else "Claim beacon"
        reason = "Keep scoring on this tile." if at_beacon else "Reach an available scoring tile."
        options.append(Option(action, target, score, reason))

    available = [point for point in pads if point in reach]
    if available:
        target = min(available, key=lambda point: (reach[point][0], point))
        distance, _ = reach[target]
        restore = 20 if bot.energy <= 3 else 0
        committed = 38 if bot.last == "Recharge" and bot.energy < 9 else 0
        score = 10 + (MAX_ENERGY - bot.energy) * 5 - distance * 2 + restore + committed
        reason = f"Energy is {bot.energy}/{MAX_ENERGY}. Recover at a team pad."
        options.append(Option("Recharge", target, score, reason))

    support = [
        (ally.energy, reach[target][0], ally.id, target)
        for ally in allies if ally.point in BEACONS
        for target in neighbors(ally.point) if target in reach and target not in BEACONS
    ]
    if support:
        energy, distance, ally, target = min(support)
        score = 22 + (16 if bot.role == "Link" else 0) + (8 - energy) * 2 - distance * 2
        options.append(Option("Support", target, score, f"Stay near teammate {ally} at a beacon."))
    options.sort(key=lambda entry: entry.score, reverse=True)
    return options


def make_bots(seed):
    rng = Random(seed)
    bots = []
    for team, pads in PADS.items():
        lanes = [point[1] for point in BEACONS]
        rng.shuffle(lanes)
        bots.extend(Bot(f"{team[0].upper()}{index + 1}", team, ROLES[index], point, lanes[index])
                    for index, point in enumerate(pads))
    return bots


def run(seed, turns=48):
    if type(turns) is not int or not 1 <= turns <= 240:
        raise ValueError("turns must be an integer from 1 to 240")
    bots = make_bots(seed)
    points = dict.fromkeys(PADS, 0)
    frames = []

    def snapshot(turn, decisions):
        frames.append({
            "turn": turn, "score": points.copy(),
            "bots": [
                {"id": bot.id, "x": bot.point[0], "y": bot.point[1], "team": bot.team,
                 "role": bot.role, "energy": bot.energy, "lane": bot.lane,
                 "decision": decisions.get(bot.id)}
                for bot in bots
            ],
            "beacons": [
                [x, y, next((bot.team for bot in bots if bot.point == (x, y)), None)]
                for x, y in BEACONS
            ],
        })

    snapshot(0, {})
    for tick in range(1, turns + 1):
        occupied = {bot.point for bot in bots}
        reserved = set()
        claims = {team: Counter() for team in PADS}
        decisions = {}
        destinations = {}
        # Rotate the first actor so ties in movement priority do not always favor one bot.
        offset = (tick - 1 + seed) % len(bots)
        for bot in bots[offset:] + bots[:offset]:
            reach = paths(bot.point, occupied)
            allies = [ally for ally in bots if ally.team == bot.team and ally.id != bot.id]
            options = decide(bot, allies, reach, claims[bot.team], PADS[bot.team])
            picked = options[0]
            next_point = reach[picked.target][1]
            if next_point in reserved:
                next_point, outcome = bot.point, "Waiting for space"
            elif bot.energy == 0 and tick % 2 and next_point != bot.point:
                next_point, outcome = bot.point, "Catching breath"
            else:
                outcome = "Moved" if next_point != bot.point else "Stayed"
            reserved.add(next_point)
            if picked.action in ("Claim beacon", "Hold beacon"):
                claims[bot.team][picked.target] += 1
            destinations[bot.id] = next_point
            decisions[bot.id] = {"choice": picked.payload(), "options": [item.payload() for item in options],
                                 "outcome": outcome}

        for bot in bots:
            next_point = destinations[bot.id]
            if next_point != bot.point or next_point in BEACONS:
                bot.energy = max(0, bot.energy - 1)
            bot.point = next_point
            if next_point in PADS[bot.team]:
                bot.energy = min(MAX_ENERGY, bot.energy + 4)
            if next_point in BEACONS:
                points[bot.team] += 1
            bot.last = decisions[bot.id]["choice"]["action"]
        snapshot(tick, decisions)

    highest = max(points.values())
    leading = [team for team, score in points.items() if score == highest]
    return {
        "seed": seed, "turns": turns, "map": MAP, "max_energy": MAX_ENERGY,
        "winner": leading[0] if len(leading) == 1 else None,
        "frames": frames,
    }
