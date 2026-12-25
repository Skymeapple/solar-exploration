// KINDRED: a universe with one law, read four ways.
//
//   H = sum_i 1/2 (v_i^2 + lambda^2 w_i^2)  -  (1/N) sum_{i<j} cos(th_i - th_j) / sqrt(r_ij^2 + eps^2)
//
// State is integer: places on a 2^-40 lattice, hue as a uint64 whose overflow *is* the
// circle (2^64 = one turn). Every kick and drift adds a rounded function of the variables it
// does not change, so each step has an exact integer inverse.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define Q 1099511627776.0            // 2^40 lattice units per unit length / velocity
#define TURN 18446744073709551616.0  // 2^64 hue units per turn
#define TAU 6.283185307179586

static int N;
static double LAM, EPS;
static int64_t *X[3], *V[3], *W;     // place, velocity, hue rate (2^-40 rad per unit time)
static uint64_t *T;                  // hue
static float *x, *y, *z, *c, *s, *A[4], *Phi;

static void *mem(size_t b) { return aligned_alloc(64, (b + 63) / 64 * 64); }

// One potential, two derivatives: along place (kinship) and along hue (persuasion).
static void field(void) {
  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    x[i] = X[0][i] / Q; y[i] = X[1][i] / Q; z[i] = X[2][i] / Q;
    double th = T[i] * (TAU / TURN);
    c[i] = cos(th); s[i] = sin(th);
  }
  const float e2 = EPS * EPS;
  #pragma omp parallel for schedule(dynamic, 64)
  for (int i = 0; i < N; i++) {
    double sx = 0, sy = 0, sz = 0, sw = 0, sp = 0;
    const float xi = x[i], yi = y[i], zi = z[i], ci = c[i], si = s[i];
    for (int b = 0; b < N; b += 2048) {
      int e = b + 2048 < N ? b + 2048 : N;
      float fx = 0, fy = 0, fz = 0, fw = 0, fp = 0;
      #pragma omp simd reduction(+:fx,fy,fz,fw,fp)
      for (int j = b; j < e; j++) {
        float dx = x[j] - xi, dy = y[j] - yi, dz = z[j] - zi;
        float u = 1.0f / sqrtf(dx * dx + dy * dy + dz * dz + e2);
        float k = (ci * c[j] + si * s[j]) * u;   // cos(th_i - th_j) / r
        float g = k * u * u;
        fx += g * dx; fy += g * dy; fz += g * dz;
        fw += (ci * s[j] - si * c[j]) * u;       // sin(th_j - th_i) / r
        fp += k;
      }
      sx += fx; sy += fy; sz += fz; sw += fw; sp += fp;
    }
    A[0][i] = sx / N; A[1][i] = sy / N; A[2][i] = sz / N;
    A[3][i] = sw / N / (LAM * LAM);
    Phi[i] = (sp - 1 / EPS) / N;                 // drop self-energy
  }
}

static void kick(double h, int sign) {
  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    for (int k = 0; k < 3; k++) V[k][i] += sign * llrint(A[k][i] * h * Q);
    W[i] += sign * llrint(A[3][i] * h * Q);
  }
}
static void drift(double h, int sign) {
  const double turn = h / Q / TAU * TURN;
  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    for (int k = 0; k < 3; k++) X[k][i] += sign * llrint(V[k][i] * h);
    T[i] += (uint64_t)(sign * llrint(W[i] * turn));
  }
}
// Leapfrog is a palindrome, so the inverse is the same sequence with every sign flipped.
static void step(double h, int sign) {
  kick(h / 2, sign); drift(h, sign); field(); kick(h / 2, sign);
}

static uint64_t hash(void) {
  uint64_t a = 14695981039346656037ull;
  for (int i = 0; i < N; i++) {
    uint64_t q[8] = {X[0][i], X[1][i], X[2][i], V[0][i], V[1][i], V[2][i], W[i], T[i]};
    for (int k = 0; k < 8; k++) { a ^= q[k]; a *= 1099511628211ull; a ^= a >> 31; }
  }
  return a;
}

static void ledger(FILE *f, double t) {
  double kin = 0, rot = 0, pot = 0, p[3] = {0}, l[3] = {0}, sp = 0, r2 = 0;
  for (int i = 0; i < N; i++) {
    double q[3], v[3], w = W[i] / Q;
    for (int k = 0; k < 3; k++) { q[k] = X[k][i] / Q; v[k] = V[k][i] / Q; p[k] += v[k]; r2 += q[k] * q[k]; }
    kin += (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) / 2;
    rot += LAM * LAM * w * w / 2;
    pot -= Phi[i] / 2;
    sp += LAM * LAM * w;
    for (int k = 0; k < 3; k++) l[k] += q[(k+1)%3] * v[(k+2)%3] - q[(k+2)%3] * v[(k+1)%3];
  }
  fprintf(f, "%.5f,%.8f,%.8f,%.8f,%.8f,%.3e,%.3e,%.3e,%.4f,%016llx\n", t, (kin + rot + pot) / N, kin / N, rot / N, pot / N,
    sqrt(p[0]*p[0] + p[1]*p[1] + p[2]*p[2]) / N, sqrt(l[0]*l[0] + l[1]*l[1] + l[2]*l[2]) / N, sp / N, sqrt(r2 / N),
    (unsigned long long)hash());
  fflush(f);
}

static uint64_t rs;
static double rnd(void) {            // splitmix64
  uint64_t q = (rs += 0x9E3779B97F4A7C15ull);
  q = (q ^ (q >> 30)) * 0xBF58476D1CE4E5B9ull; q = (q ^ (q >> 27)) * 0x94D049BB133111EBull;
  return (q ^ (q >> 31)) / TURN;
}

int main(int argc, char **argv) {
  if (argc < 11) {
    fprintf(stderr, "universe N lambda eps H0 dt frames substeps seed outdir mode\n"
                    "mode: 0 forward, 1 forward then back, 2 as 1 but move one grain by 2^-20 before turning\n");
    return 2;
  }
  N = atoi(argv[1]); LAM = atof(argv[2]); EPS = atof(argv[3]);
  double H0 = atof(argv[4]), dt = atof(argv[5]);
  int F = atoi(argv[6]), S = atoi(argv[7]); rs = strtoull(argv[8], 0, 10);
  const char *out = argv[9]; int mode = atoi(argv[10]);
  for (int k = 0; k < 3; k++) { X[k] = mem(8L*N); V[k] = mem(8L*N); }
  W = mem(8L*N); T = mem(8L*N); Phi = mem(4L*N);
  x = mem(4L*N); y = mem(4L*N); z = mem(4L*N); c = mem(4L*N); s = mem(4L*N);
  for (int k = 0; k < 4; k++) A[k] = mem(4L*N);

  // The beginning: a unit ball of every hue at once (white), flying apart as v = H0 x.
  for (int i = 0; i < N; i++) {
    double q[3], r;
    do { r = 0; for (int k = 0; k < 3; k++) { q[k] = 2 * rnd() - 1; r += q[k] * q[k]; } } while (r > 1);
    for (int k = 0; k < 3; k++) { X[k][i] = llrint(q[k] * Q); V[k][i] = llrint(H0 * q[k] * Q); }
    W[i] = 0; T[i] = (uint64_t)(rnd() * TURN);
  }

  char fn[512]; snprintf(fn, 512, "%s/ledger.csv", out); FILE *lg = fopen(fn, "w");
  snprintf(fn, 512, "%s/state.f32", out); FILE *st = fopen(fn, "wb");
  if (!lg || !st) { perror(out); return 1; }
  fprintf(lg, "t,H,place_kinetic,hue_kinetic,potential,momentum,angular_momentum,hue_momentum,rms_radius,hash\n");
  uint64_t *seen = malloc(8L * (F + 1)); float *rec = malloc(20L * N);
  field();
  for (int f = 0; ; f++) {
    for (int i = 0; i < N; i++) {    // record: x y z hue[turns] binding
      float *r = rec + 5L * i; r[0] = x[i]; r[1] = y[i]; r[2] = z[i]; r[3] = T[i] / TURN; r[4] = Phi[i];
    }
    fwrite(rec, 20, N, st); ledger(lg, f * S * dt); seen[f] = hash();
    if (f == F) break;
    for (int k = 0; k < S; k++) step(dt, 1);
  }
  fclose(st);
  if (!mode) return 0;

  if (mode == 2) X[0][0] += 1 << 20;      // 1e-6: large enough for the float32 forces to feel
  int bad = 0; double worst = 0;
  for (int f = F; f > 0; f--) {
    for (int k = 0; k < S; k++) step(dt, -1);
    bad += hash() != seen[f - 1];
  }
  rs = strtoull(argv[8], 0, 10);     // regenerate the beginning and compare grain by grain
  int home = 0; double ms = 0;
  for (int i = 0; i < N; i++) {
    double q[3], r, d = 0; int same = W[i] == 0;
    do { r = 0; for (int k = 0; k < 3; k++) { q[k] = 2 * rnd() - 1; r += q[k] * q[k]; } } while (r > 1);
    for (int k = 0; k < 3; k++) {
      same &= X[k][i] == llrint(q[k] * Q) && V[k][i] == llrint(H0 * q[k] * Q);
      double e = (X[k][i] - llrint(q[k] * Q)) / Q; d += e * e;
    }
    same &= T[i] == (uint64_t)(rnd() * TURN);
    home += same; ms += d; if (d > worst) worst = d;
  }
  printf("mode %d: grains home exactly %d/%d; frames whose hash differs on the way back %d/%d; rms miss %.3e, worst %.3e\n",
         mode, home, N, bad, F, sqrt(ms / N), sqrt(worst));
  return mode == 1 && (home != N || bad);
}
