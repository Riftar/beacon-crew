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

## Sprite atlas

The [generated PNG](assets/sprites/beacon-crew-sprites.png) and
[frame map](assets/sprites/beacon-crew-sprites.json) provide art for the
Amber and Blue runners, keepers, and links, both recharge pads, all three
beacon ownership states, and the arena wall. The transparent atlas is
384 × 288 pixels with a 4 × 3 grid of 96 × 96 frames. Frame rectangles
are in atlas pixels. Content bounds and the shared pivot (48, 84) are
relative to each frame.

The [Runner hover atlas](assets/sprites/beacon-runner-hover.png) adds four
poses per team in 96 × 96 cells. Its [animation manifest](assets/sprites/beacon-runner-hover.json)
specifies a 480 ms repeating clip and the same frame-relative pivot as
the static atlas. The vertical lift is baked into the frames.

The atlases are bundled for future use. The current replay uses its
original board tokens.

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
