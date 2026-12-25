# Kindred

A universe with one law, read four ways, and a 15-second film of it: [`kindred.mp4`](kindred.mp4).

$$H=\sum_i \tfrac12\left(v_i^2+\lambda^2\omega_i^2\right)-\frac1N\sum_{i<j}\frac{\cos(\theta_i-\theta_j)}{r_{ij}}$$

| | Law | Where it is in the equation |
|---|---|---|
| i | **Everything is a place and a hue.** | The state: a position in space and an angle θ on a circle. Nothing else exists. |
| ii | **Like hues fall together. Opposites fall apart.** | −∂H/∂**x**: gravity multiplied by cos(θᵢ−θⱼ). |
| iii | **Nearness persuades. Neighbours grow alike.** | −∂H/∂θ: the same term, differentiated the other way. |
| iv | **Nothing is ever lost.** | Hamiltonian flow is invertible: each instant holds every other one. |

Laws ii and iii are not separate assumptions. They are the two derivatives of one potential, so agreement
causes closeness and closeness causes agreement. The one constant, λ, is a length: it sets how reluctant a hue is to turn.

**What follows without being put in**

- *White is the vacuum.* When every hue is equally present the forces cancel. The film begins as such a ball, and
  the colour rule makes "all hues together" literally sum to white.
- *White is unstable.* Chance imbalances grow, so colour appears, then clouds, then galaxies of a single hue.
- *Matter keeps its distance.* Opposite galaxies repel, so they do not all end in one heap.
- *Symmetry pays for conservation.* Only differences of place, direction and hue enter H, so momentum, angular
  momentum and total hue-momentum are conserved, as is energy.

It is an invented universe, not a claim about ours. Its relatives are Newtonian gravity, the XY model and Kuramoto synchronisation.

## The film

49,152 grains, every pair interacting. No keyframed motion: only the camera, exposure and clock are directed.
The rewind under law iv is a real one. The simulator (`universe.c`) keeps its state in integers, and each update adds a
rounded function of the variables it leaves alone, so every step has an exact inverse even though the motion is sensitive to the smallest push.

| Check | Result |
|---|---|
| Film run, forward then back | 49,152 of 49,152 grains return to their exact starting state; all 560 frame hashes match |
| Control: move one grain by 10⁻⁶ before turning back (4,096 grains) | none of the 4,096 returns exactly |
| Energy error when the time step halves | falls about fourfold, as a second-order integrator should |
| Law iii in the film run | likeness of 32 nearest neighbours rises from 0.16 to 0.88; it would be 0.80 had hues stayed frozen |

The film replays the recorded forward states for the rewind, which the hashes show are the same states the return trip visits.

In the score, hue chooses the note (a pentatonic scale laid round the circle mostly in fifths, so neighbouring hues sound consonant), and how tightly
that hue is bound sets its loudness. Bells struck on the way out are played backwards on the way home.

## Run it

Needs gcc with OpenMP, ffmpeg, Node with Playwright, and Python with NumPy and SciPy. Check the laws on small universes, in about a minute:

```bash
./verify.sh
```

Remake the film (about 20 minutes on four cores, 600 MB of scratch space):

```bash
./make_film.sh /path/to/scratch
```
