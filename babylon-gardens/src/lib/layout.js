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
  xe: 60 - 2 * i,         // east face
  zh: 60 - 5 * i,         // half-width north-south
}));
export const PARAPET = 1.15;
export const STAIR_W = 8;          // central monumental stair on the river front
export const CASCADE_Z = [-24, 24]; // twin water cascades flanking the stair

export const PALACE = { x0: 70, x1: 330, z0: -95, z1: 170 };
export const WALL_N = { z: -112, thick: 7, h: 18, towerH: 23 };   // Imgur-Enlil
export const WALL_N2 = { z: -130, thick: 4, h: 12, towerH: 15 };  // Nimit-Enlil
export const MOAT = { z0: -195, z1: -150 };
export const GATE = { x: 380, z: -121 };
export const PROC = { x: 380, half: 10 };
export const ETEMENANKI = { x: 330, z: 850 };
export const ESAGILA = { x: 190, z: 1150 };
export const BRIDGE_Z = 760;
// Water stair of shadufs on the north flank of the garden
export const WATERSTAIR = { z: -67, x0: -84, stages: 11, dx: 4.6, dy: 2.5 };
