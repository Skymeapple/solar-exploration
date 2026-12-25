# Outbound

A game that plays itself. A rocket flies from the Moon to the heliopause, steering and firing on its own.
You shape the ship: which abilities it carries, how they grow, and what the lab builds between flights.
Leave the autopilot on and it makes those choices too.

Open `game/index.html` in a browser. There is nothing to install or build.

## Three loops

| Loop | Length | What improves |
|---|---|---|
| Upgrade | about 10 s to 1 min | Kills give data. A full bar offers three upgrades; one is taken. |
| Flight | about 5 min at 1x | Ten legs, each ending in a guardian. A lost hull ends the flight and pays science. |
| Voyage | about 10 to 20 flights | Science buys permanent lab upgrades. Reaching the heliopause opens a tougher voyage that pays 50% more. |

## Abilities

There are six abilities and four slots, so no flight carries everything. Each has six levels. Levels 1 to 3 are
shared; at level 4 the ability forks into one of two branches, which gives twelve finished forms:

| Ability | Branch A | Branch B |
|---|---|---|
| Pulse laser | Splitter: bolts split on impact | Lance: bolts pass through |
| Seeker probes | Swarm: many probes | Heavy charge: big blasts |
| Solar arc | Storm: fast, long chains | Overload: stuns, triple damage to guardians |
| Gravity well | Singularity: collapses for burst damage | Slingshot: double data, so faster upgrades |
| Guard drones | Wide patrol: up to 7 drones | Salvager: kills repair the hull |
| Magnetic shield | Reflector: hits release a shockwave | Regenerator: repairs the hull while full |

Once every slot is full and finished, upgrades become Overcharge: +8% damage each, without limit.

## The autopilot

- **Steering:** ten times a second it scores nine heights by incoming damage and flies to the safest.
- **Upgrades:** it favours finishing what it owns and follows the focus you set (balanced, firepower, survival).
- **Learning:** after each flight it records how much further than usual each branch went, and leans on that at
  the next fork. The page shows these figures under each branch.

## Files

`sim.js` holds every rule and number and never touches the page, so `balance.js` can fly whole careers without a
screen. Flights are seeded: the same seed gives the same flight.

```bash
node game/balance.js
```

It fails if a career cannot be won, a flight never ends, the first win comes too early or too late, or one branch is
much weaker than the rest. To try other difficulty values, add the career count, then health growth per leg, damage growth per leg and
starting damage:

```bash
node game/balance.js 8 1.62 1.25 2.6
```
