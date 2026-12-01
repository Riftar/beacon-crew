# Beacon Crew

Inspect a match between two teams of fictional bots competing to occupy
scoring tiles. Each bot weighs available actions and records its choice,
utility score, and reason so you can inspect its behavior turn by turn.

## Quick start

Requires Python 3.9 or newer. Run from the project folder.

```sh
python3 beacon_crew.py
python3 beacon_crew.py --html arena.html
python3 -m unittest discover -s tests -v
```

Open `arena.html` with a browser. Use **Restart**, **Play**, **Step**, or the
timeline slider to move through the match. Select a bot in the inspector to
see its chosen action, all available scores, and the outcome of its move.
Each option lists target coordinates as one-based column and row.

## Match rules

Amber and Blue have three bots each. Each beacon earns one point per turn
for its current occupant. Bots move one tile at a time, spend energy when
moving or holding a beacon, and replenish it on their own team's recharge
pads. Exhausted bots can move on alternate turns. Walls and occupied tiles
restrict pathfinding. If bots propose the same destination, the match
rotates which one has priority.

Utility scores use path distance, energy, staffing at beacons, and the
bot's role. Runners value reaching beacons, Keepers value holding them,
and Links value supporting a teammate nearby. The seed changes their
preferred beacon lanes and starting movement priority.

Use `--seed` and `--turns` to run a different match, `--json` to export
the full decision trace, and `python3 fixtures/generate.py` to regenerate
the bundled scenarios. The simulator and replay work offline without
third-party packages. MIT licensed.
