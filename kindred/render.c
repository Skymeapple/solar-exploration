// Renders recorded states to raw linear-light -> sRGB frames on stdout.
// Colour rule: channel k = (1/2 + 1/2 cos(hue - 2 pi k/3))^1.5, so all hues together make white.
// argv: state.f32 N shots.txt W H first last ; shots.txt has one line per film frame:
//   state_index  scale  cx cy cz  yaw pitch  exposure
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define TAU 6.2831853f
static int W, H;
typedef struct { float idx, scale, cx, cy, cz, yaw, pitch, expo; } Shot;

static void blur(float *a, int w, int h, float sig) {  // three box passes per axis
  int r = (int)(sig + .5f); if (r < 1) return;
  float n = 1.f / (2 * r + 1);
  #pragma omp parallel
  {
    float *t = malloc(sizeof(float) * 3 * (w > h ? w : h));
    for (int axis = 0; axis < 2; axis++) {
      int L = axis ? h : w, M = axis ? w : h, st = axis ? 3 * w : 3;
      #pragma omp for
      for (int m = 0; m < M; m++) {
        float *p = a + (axis ? 3L * m : 3L * m * w);
        for (int pass = 0; pass < 3; pass++) {
          for (int k = 0; k < 3; k++) {
            float s = 0;
            for (int i = 0; i <= r && i < L; i++) s += p[(long)i * st + k];
            for (int i = 0; i < L; i++) {
              t[3 * i + k] = s * n;
              if (i + r + 1 < L) s += p[(long)(i + r + 1) * st + k];
              if (i - r >= 0) s -= p[(long)(i - r) * st + k];
            }
          }
          for (int i = 0; i < L; i++) memcpy(p + (long)i * st, t + 3 * i, 12);
        }
      }
    }
    free(t);
  }
}

int main(int c, char **v) {
  if (c < 8) return 2;
  long N = atol(v[2]); W = atoi(v[4]); H = atoi(v[5]); int a = atoi(v[6]), b = atoi(v[7]);
  FILE *f = fopen(v[1], "rb"), *sf = fopen(v[3], "r"); if (!f || !sf) return 1;
  Shot *S = malloc(sizeof(Shot) * 100000); int ns = 0;
  while (fscanf(sf, "%f %f %f %f %f %f %f %f", &S[ns].idx, &S[ns].scale, &S[ns].cx, &S[ns].cy, &S[ns].cz, &S[ns].yaw, &S[ns].pitch, &S[ns].expo) == 8) ns++;
  if (b > ns) b = ns;
  float *A = malloc(20 * N), *B = malloc(20 * N); int ia = -1;
  long px = (long)W * H; int w4 = W / 4, h4 = H / 4;
  int nt = omp_get_max_threads();
  float *acc = malloc(12 * px * nt), *img = malloc(12 * px), *g1 = malloc(12L * w4 * h4), *g2 = malloc(12L * w4 * h4);
  uint8_t *out = malloc(3 * px);
  const float res = H / 1080.f;
  for (int n = a; n < b; n++) {
    Shot s = S[n], q = S[n + 1 < ns ? n + 1 : n];
    int i0 = (int)s.idx; float fr = s.idx - i0;
    if (i0 != ia) {
      fseek(f, 20L * N * i0, SEEK_SET); if (fread(A, 20, N, f) != (size_t)N) return 1;
      if (fread(B, 20, N, f) != (size_t)N) memcpy(B, A, 20 * N);
      ia = i0;
    }
    memset(acc, 0, 12 * px * nt);
    float shut = 0.5f * (q.idx - s.idx);                       // 180 degree shutter
    float cyw = cosf(s.yaw), syw = sinf(s.yaw), cp = cosf(s.pitch), sp = sinf(s.pitch);
    #pragma omp parallel
    {
      float *I = acc + 3 * px * omp_get_thread_num();
      #pragma omp for
      for (long i = 0; i < N; i++) {
        float *p = A + 5 * i, *r = B + 5 * i, dh = r[3] - p[3]; dh -= roundf(dh);
        float hue = p[3] + fr * dh, bind = p[4] + fr * (r[4] - p[4]), col[3], uv[2][3];
        for (int e = 0; e < 2; e++) {
          float t = fr + e * shut, X = p[0] + t * (r[0] - p[0]) - s.cx, Y = p[1] + t * (r[1] - p[1]) - s.cy, Z = p[2] + t * (r[2] - p[2]) - s.cz;
          float x1 = cyw * X + syw * Z, z1 = -syw * X + cyw * Z, y1 = cp * Y - sp * z1; z1 = sp * Y + cp * z1;
          float d = 3.2f * s.scale + z1;                       // eye sits 3.2 scales back
          if (d < 0.25f * s.scale) { uv[e][2] = -1; continue; }
          float m = 3.2f * s.scale / d;
          uv[e][0] = W * .5f + x1 / s.scale * m * H * .5f; uv[e][1] = H * .5f - y1 / s.scale * m * H * .5f; uv[e][2] = m;
        }
        if (uv[0][2] < 0 || uv[1][2] < 0) continue;
        for (int k = 0; k < 3; k++) col[k] = powf(.5f + .5f * cosf(TAU * (hue - k / 3.f)), 1.5f);
        float m = uv[0][2];
        float sig = res * (.62f + .25f * m + .9f * fabsf(m - 1) * (m > 1 ? 1.6f : .4f)), flux = m * m * (1 + 1.5f * fmaxf(bind, 0));
        if (flux > 12) flux = 12;
        if (sig > 7 * res) sig = 7 * res;
        float len = hypotf(uv[1][0] - uv[0][0], uv[1][1] - uv[0][1]);
        int sub = 1 + (int)(len / (1.2f * sig)); if (sub > 24) sub = 24;
        int R = (int)ceilf(2.6f * sig); float amp = s.expo * flux * res * res / (TAU * sig * sig * sub), iv = .5f / (sig * sig);
        for (int j = 0; j < sub; j++) {
          float t = sub > 1 ? j / (float)(sub - 1) : 0, u = uv[0][0] + t * (uv[1][0] - uv[0][0]), w = uv[0][1] + t * (uv[1][1] - uv[0][1]);
          if (!(u > -R && u < W + R && w > -R && w < H + R)) continue;
          int x0 = (int)floorf(u), y0 = (int)floorf(w);
          for (int y = y0 - R < 0 ? 0 : y0 - R; y <= y0 + R && y < H; y++)
            for (int x = x0 - R < 0 ? 0 : x0 - R; x <= x0 + R && x < W; x++) {
              float g = amp * expf(-((x - u) * (x - u) + (y - w) * (y - w)) * iv), *o = I + 3 * ((long)y * W + x);
              o[0] += g * col[0]; o[1] += g * col[1]; o[2] += g * col[2];
            }
        }
      }
      #pragma omp for
      for (long i = 0; i < 3 * px; i++) { float t = 0; for (int k = 0; k < nt; k++) t += acc[3 * px * k + i]; img[i] = t; }
      #pragma omp for
      for (int y = 0; y < h4; y++) for (int x = 0; x < w4; x++) for (int k = 0; k < 3; k++) {
        float t = 0; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) t += img[3 * ((4L * y + j) * W + 4 * x + i) + k];
        g1[3 * ((long)y * w4 + x) + k] = g2[3 * ((long)y * w4 + x) + k] = t / 16;
      }
    }
    blur(g1, w4, h4, 2.2f * res); blur(g2, w4, h4, 17 * res);
    #pragma omp parallel for
    for (int y = 0; y < H; y++) {
      uint32_t rng = (y + 1) * 2654435761u ^ (n * 40503u); rng |= 1;
      for (int x = 0; x < W; x++) {
        float gx = (x + .5f) / 4 - .5f, gy = (y + .5f) / 4 - .5f; if (gx < 0) gx = 0; if (gy < 0) gy = 0;
        int X = (int)gx, Y = (int)gy; if (X > w4 - 2) X = w4 - 2; if (Y > h4 - 2) Y = h4 - 2;
        float fx = gx - X, fy = gy - Y, L[3], mx = 0;
        if (fx > 1) fx = 1; if (fy > 1) fy = 1;
        long o = 3 * ((long)Y * w4 + X);
        for (int k = 0; k < 3; k++) {
          #define BI(g) ((1-fy)*((1-fx)*g[o+k]+fx*g[o+3+k])+fy*((1-fx)*g[o+3*w4+k]+fx*g[o+3*w4+3+k]))
          L[k] = .62f * img[3 * ((long)y * W + x) + k] + .55f * BI(g1) + .5f * BI(g2);
          if (L[k] > mx) mx = L[k];
        }
        // Compress the brightest channel, keep the ratios: cores stay coloured, then gently bleach.
        float comp = mx > 0 ? (1 - expf(-mx)) / mx : 1, bl = 1 - expf(-mx * .09f);
        float dx = (x - W * .5f) / W, dy = (y - H * .5f) / W, vig = 1 - .55f * (dx * dx + dy * dy);
        for (int k = 0; k < 3; k++) {
          float t = L[k] * comp; t += (1 - t) * bl * .8f; t *= vig;
          t = t <= .0031308f ? 12.92f * t : 1.055f * powf(t, 1 / 2.4f) - .055f;
          rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5;  // dither against banding
          float o8 = t * 255 + (rng >> 8) / 16777216.f; out[3 * ((long)y * W + x) + k] = o8 > 255 ? 255 : (uint8_t)o8;
        }
      }
    }
    fwrite(out, 3, px, stdout);
  }
  return 0;
}
