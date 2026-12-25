// Site plan (metres). +x = east, -z = north, y = up. Origin = centre of the garden footprint.
// Siting follows the riverside (Western Outwork) hypothesis: garden against the west side of the
// Southern Palace, Euphrates immediately west, Imgur-Enlil wall to the north, Ishtar Gate NE,
// Etemenanki c. 850 m south-south-east.
export const RIVER = { xEast: -82, xWest: -232, level: -2.6 };
export const GROUND = 0;

// Five terraces, each 5 m high (Diodorus: top gallery 50 cubits ~ 25 m), rising like a theatre
// from the river (west) towards the palace (east). 120 x 120 m base (4 plethra).
export const TIERS = [0, 1, 2, 3, 4].map((i) => ({
  i,
  y0: i * 5,
  y1: (i + 1) * 5,
  xw: -60 + 18 * i,       // west face
  xe: 63,                 // east face: built against the palace (one-sided 'theatre', Diodorus 2.10.2)
  zh: 60,                 // half-width north-south: sheer flank walls, terraces step only towards the river
}));
export const PARAPET = 1.5;   // parapet height above the slab top y1 (1.1 m above the walk)
export const STAIR_W = 8;          // central monumental stair on the river front
export const CASCADE_Z = [-21, 21]; // twin water chutes flanking the stair, set on arcade piers (arch centres at -52.5+7k)
export const SOIL = 1.0;           // planting soil depth over the waterproofing (Diodorus: deep enough for large trees)

export const PALACE = { x0: 66, x1: 388, z0: -95, z1: 95 };  // Southern Palace ~322 x 190 m
export const WALL_N = { z: -112, thick: 7, h: 18, towerH: 23 };   // Imgur-Enlil
export const WALL_N2 = { z: -130, thick: 4, h: 12, towerH: 15 };  // Nimit-Enlil
export const MOAT = { z0: -400, z1: -355, x1: 470 };          // outer moat, river to the end of the outer wall (PROC.x + 60)
export const MOAT2 = { x0: 470, x1: 1500, z0: -175, z1: -140 }; // moat before the inner walls east of the outer wall's return
export const WALL_OUT = { z: -345, thick: 6, h: 15, towerH: 19 }; // outer wall round the Northern Palace (Koldewey's Hauptburg / Vorwerk)
export const GATE = { x: 410, z: -121 };
export const PROC = { x: 410, half: 10 };
export const NPALACE = { x0: -70, x1: 388, z0: -330, z1: -140 }; // Northern Palace: north of Imgur-Enlil, inside the outer wall, river to Processional Way
export const ETEMENANKI = { x: 165, z: 850 };
export const ESAGILA = { x: 110, z: 1160 };
export const BRIDGE_Z = 1075;
// Water stair of shadufs on the north flank of the garden
// basins[0] is the river itself; basins[k>=1] stand on brick platforms rising from the quay top (y 0.3)
// to the head basin at ~27.1 m, which spills into a bitumen-lined channel on a solid feeder wall
// built against the garden's north flank, ending in the summit cistern.
export const WATERSTAIR = { z: -67, x0: -84, stages: 11, dx: 4.6, dy: 2.68, y1: 0.3 };

// ---- shared contract for planting / figures (pass 2) ----
// Walks & paving on every tier sit at y1 + WALK; planting beds are raised brick planters whose soil
// surface is at y1 + SOIL_TOP (soil ~1.0 m deep over the slab & waterproofing layers).
export const WALK = 0.4;
export const SOIL_TOP = 0.95;
// Summit features
export const PAVILION = { x0: 32.5, x1: 46, z0: -12, z1: 12 };   // columns; back wall at x 46.5-47.5
export const CISTERN = { x0: 16, x1: 28, z0: -58.5, z1: -48 };   // head cistern against the north parapet, fed by the feeder channel
export const SUMMIT_RILL_X = 14;  // N-S channel along the summit's west edge feeding both chutes (bridged at the stair head)
// Rectangles [x0, z0, x1, z1] of planting beds on tier i (soil surface y = TIERS[i].y1 + SOIL_TOP).
// Paved gaps are left for: the central stair axis (|z| < 5.5), the water rills (|z| 20..22),
// the walk at the foot of the next tier (3 m), the summit pavilion and the head cistern.
export function bedRects(i) {
  const t = TIERS[i], nx = TIERS[i + 1];
  const zsegs = [[-t.zh + 1.25, -22], [-20, -5.5], [5.5, 20], [22, t.zh - 1.25]];
  const out = [];
  if (nx) { for (const [a, b] of zsegs) out.push([t.xw + 1.25, a, nx.xw - 3, b]); return out; }
  // summit
  const xa = SUMMIT_RILL_X + 1.5;             // 15.5, east of the summit channel
  out.push([xa, CISTERN.z1 + 1.5, PAVILION.x0 - 2, -22], [CISTERN.x1 + 1.5, -t.zh + 1.25, PAVILION.x0 - 2, CISTERN.z1 + 1.5]);
  out.push([xa, -20, PAVILION.x0 - 2, -5.5], [xa, 5.5, PAVILION.x0 - 2, 20], [xa, 22, PAVILION.x0 - 2, t.zh - 1.25]);
  out.push([PAVILION.x0 - 2, -t.zh + 1.25, t.xe - 1.25, PAVILION.z0 - 3], [PAVILION.x0 - 2, PAVILION.z1 + 3, t.xe - 1.25, t.zh - 1.25]);
  out.push([PAVILION.x1 + 4.5, PAVILION.z0 - 1, t.xe - 1.25, PAVILION.z1 + 1]); // starts behind the dark chamber (back at x 49.9) so no lit kerb shows through the door
  return out.filter(([a, b, c, d]) => c - a >= 2 && d - b >= 2);
}
