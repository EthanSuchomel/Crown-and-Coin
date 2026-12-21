// Software renderer for the Hi3D castle models: orthographic camera, base-colour texture, smooth normals,
// one directional light with a PCF shadow map, optional shadow catcher on the ground plane.
// usage: render DIR OUT.rgba W H SS yaw pitch scale cx cy cz lightAz lightEl amb dif shadowOn groundShadow groundY [unlit]
// writes straight RGBA8 (alpha = coverage; ground-shadow pixels carry black with alpha = shadow strength)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

typedef struct { float x, y, z; } V3;
static float *P, *UV; static uint32_t *I; static uint8_t *TEX; static int NV, NT, TW, TH;

static void *readall(const char *path, long *n) {
    FILE *f = fopen(path, "rb"); if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END); *n = ftell(f); fseek(f, 0, SEEK_SET);
    void *b = malloc(*n); if (fread(b, 1, *n, f) != (size_t)*n) { perror("read"); exit(1); } fclose(f); return b;
}
static int jint(const char *js, const char *key) { const char *p = strstr(js, key); return p ? atoi(p + strlen(key) + 2) : 0; }

static inline float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
// ---- detail fill: where the model's texture is smeared (low detail), add stone bricks on walls and cobbles on the ground
static uint8_t *DM = NULL; static int DMW = 0;   // detail map in texture space, 0..255 (low = smeared)
static float DLO = 0.45f, DHI = 1.25f, DSC = 32.f;  // D thresholds (map value / DSC = D)
static float NOFIX[6]; static int NOFIX_ON = 0;   // a world box left as the model has it (the keep's doorway)
static float BRICK_H = 0.0150f, BRICK_L = 0.031f, COBBLE = 0.022f;
static inline uint32_t hash2(int a, int b) { uint32_t h = (uint32_t)a * 374761393u + (uint32_t)b * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
static inline float h01(int a, int b) { return (hash2(a, b) & 0xffffff) / 16777216.0f; }
static inline float smooth01(float a, float b, float x) { float t = (x - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
static float dmap(float u, float v) {
    int x = (int)(u * DMW), y = (int)(v * DMW); if (x < 0) x = 0; if (y < 0) y = 0; if (x >= DMW) x = DMW - 1; if (y >= DMW) y = DMW - 1;
    return DM[(size_t)y * DMW + x] / DSC;
}
// brightness factor of a running-bond stone wall at (u along the wall, v up)
static float bricks(float u, float v) {   // chunky, rounded stones like the model's outer walls
    float rv = v / BRICK_H; int row = (int)floorf(rv); float fv = rv - row;
    float off = h01(row, 7) * BRICK_L;
    float L = BRICK_L * (0.75f + 0.55f * h01(row, 3));
    float uu = u + off; int col = (int)floorf(uu / L); float fu = uu / L - col;
    float lenr = L / BRICK_H;   // brick length in row heights
    float mv = 0.11f, mu = mv / lenr;
    float du = fminf(fu, 1 - fu) * lenr, dv = fminf(fv, 1 - fv);   // distances to the brick's edges, in row heights
    float e = fminf(du, dv);
    if (e < mv * 0.5f) return 0.58f;                                   // mortar
    float round = smooth01(mv * 0.5f, mv * 0.5f + 0.22f, e);           // rounded edges
    float tone = 0.88f + 0.22f * h01(row * 131 + col, 11);
    float lit = 1 + 0.10f * (fv - 0.5f);                                // a touch lighter toward the top of each stone
    return tone * lit * (0.72f + 0.34f * round);
}
// cobbles: jittered-grid Voronoi; dark joints, rounded stones
static float cobbles(float x, float z) {
    float gx = x / COBBLE, gz = z / COBBLE; int ix = (int)floorf(gx), iz = (int)floorf(gz);
    float d1 = 9, d2 = 9; int bid = 0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        int cx = ix + i, cz = iz + j; float px = cx + 0.15f + 0.7f * h01(cx, cz), pz = cz + 0.15f + 0.7f * h01(cz + 9157, cx);
        float d = (gx - px) * (gx - px) + (gz - pz) * (gz - pz);
        if (d < d1) { d2 = d1; d1 = d; bid = cx * 7919 + cz; } else if (d < d2) d2 = d;
    }
    float e = sqrtf(d2) - sqrtf(d1);   // 0 on the joint
    if (e < 0.06f) return 0.6f + 0.25f * e / 0.06f;
    return (0.9f + 0.18f * h01(bid, 5)) * (1 + 0.08f * smooth01(0.06f, 0.35f, e));
}


static void sample(float u, float v, float *o) {   // bilinear, texture v flipped as glTF (0 at top)
    float x = u * TW - 0.5f, y = v * TH - 0.5f;
    int x0 = (int)floorf(x), y0 = (int)floorf(y); float fx = x - x0, fy = y - y0;
    int xs[2] = { x0 < 0 ? 0 : x0 >= TW ? TW - 1 : x0, x0 + 1 < 0 ? 0 : x0 + 1 >= TW ? TW - 1 : x0 + 1 };
    int ys[2] = { y0 < 0 ? 0 : y0 >= TH ? TH - 1 : y0, y0 + 1 < 0 ? 0 : y0 + 1 >= TH ? TH - 1 : y0 + 1 };
    for (int c = 0; c < 3; c++) {
        float a = TEX[((size_t)ys[0] * TW + xs[0]) * 3 + c], b = TEX[((size_t)ys[0] * TW + xs[1]) * 3 + c];
        float d = TEX[((size_t)ys[1] * TW + xs[0]) * 3 + c], e = TEX[((size_t)ys[1] * TW + xs[1]) * 3 + c];
        o[c] = ((a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy) / 255.f;
    }
}

// a view: x right, y up, z toward the viewer
typedef struct { V3 r, u, f; } Basis;
static Basis basis(float yawDeg, float pitchDeg) {
    float y = yawDeg * (float)M_PI / 180, p = pitchDeg * (float)M_PI / 180;
    // yaw about world Y, then pitch down about the view's x
    V3 r = { cosf(y), 0, -sinf(y) };            // world dir that maps to screen right
    V3 z0 = { sinf(y), 0, cosf(y) };           // toward viewer before pitch
    V3 Y = { 0, 1, 0 };
    V3 u = { Y.x * cosf(p) - z0.x * sinf(p), Y.y * cosf(p) - z0.y * sinf(p), Y.z * cosf(p) - z0.z * sinf(p) };
    V3 f = { Y.x * sinf(p) + z0.x * cosf(p), Y.y * sinf(p) + z0.y * cosf(p), Y.z * sinf(p) + z0.z * cosf(p) };
    Basis b = { r, u, f }; return b;
}
static inline float dot3(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

int main(int argc, char **argv) {
    if (argc < 20) { fprintf(stderr, "args\n"); return 1; }
    const char *dir = argv[1], *out = argv[2];
    int W = atoi(argv[3]), H = atoi(argv[4]), SS = atoi(argv[5]);
    float yaw = atof(argv[6]), pitch = atof(argv[7]), scale = atof(argv[8]);
    V3 C = { atof(argv[9]), atof(argv[10]), atof(argv[11]) };
    float laz = atof(argv[12]), lel = atof(argv[13]), amb = atof(argv[14]), dif = atof(argv[15]);
    int shadowOn = atoi(argv[16]); float gShadow = atof(argv[17]), groundY = atof(argv[18]);
    int unlit = atoi(argv[19]); float slaz = argc > 21 ? atof(argv[20]) : 0, slel = argc > 21 ? atof(argv[21]) : 0;
    char path[1024]; long n;
    if (argc > 23 && strcmp(argv[22], "-") != 0) { long dn; DM = readall(argv[22], &dn); DMW = atoi(argv[23]); if (getenv("NOFIX")) { NOFIX_ON = sscanf(getenv("NOFIX"), "%f,%f,%f,%f,%f,%f", NOFIX, NOFIX + 1, NOFIX + 2, NOFIX + 3, NOFIX + 4, NOFIX + 5) == 6; } if (getenv("DLO")) DLO = atof(getenv("DLO")); if (getenv("DHI")) DHI = atof(getenv("DHI")); }
    snprintf(path, sizeof path, "%s/info.json", dir); char *js = readall(path, &n); js = realloc(js, n + 1); js[n] = 0;
    NV = jint(js, "\"nv\""); NT = jint(js, "\"nt\""); TW = jint(js, "\"tw\""); TH = jint(js, "\"th\"");
    snprintf(path, sizeof path, "%s/P.f32", dir); P = readall(path, &n);
    snprintf(path, sizeof path, "%s/UV.f32", dir); UV = readall(path, &n);
    snprintf(path, sizeof path, "%s/I.u32", dir); I = readall(path, &n);
    snprintf(path, sizeof path, "%s/tex.rgb", dir); TEX = readall(path, &n);

    // smooth vertex normals (area weighted)
    float *N = calloc((size_t)NV * 3, sizeof(float));
    for (int t = 0; t < NT; t++) {
        uint32_t a = I[t * 3], b = I[t * 3 + 1], c = I[t * 3 + 2];
        float *pa = P + a * 3, *pb = P + b * 3, *pc = P + c * 3;
        float e1[3] = { pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2] }, e2[3] = { pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2] };
        float nx = e1[1] * e2[2] - e1[2] * e2[1], ny = e1[2] * e2[0] - e1[0] * e2[2], nz = e1[0] * e2[1] - e1[1] * e2[0];
        uint32_t v[3] = { a, b, c };
        for (int k = 0; k < 3; k++) { N[v[k] * 3] += nx; N[v[k] * 3 + 1] += ny; N[v[k] * 3 + 2] += nz; }
    }
    for (int v = 0; v < NV; v++) { float *q = N + v * 3; float l = sqrtf(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]); if (l > 0) { q[0] /= l; q[1] /= l; q[2] /= l; } }

    Basis cam = basis(yaw, pitch);
    int RW = W * SS, RH = H * SS; float S = scale * SS;
    float cx = dot3(C, cam.r), cy = dot3(C, cam.u);
    float *depth = malloc((size_t)RW * RH * sizeof(float)); int32_t *tri = malloc((size_t)RW * RH * 4);
    float *bary = malloc((size_t)RW * RH * 2 * sizeof(float));
    for (size_t i = 0; i < (size_t)RW * RH; i++) { depth[i] = -1e30f; tri[i] = -1; }
    float *SX = malloc((size_t)NV * 3 * sizeof(float));
    for (int v = 0; v < NV; v++) {
        V3 w = { P[v * 3], P[v * 3 + 1], P[v * 3 + 2] };
        SX[v * 3] = RW * 0.5f + (dot3(w, cam.r) - cx) * S;
        SX[v * 3 + 1] = RH * 0.5f - (dot3(w, cam.u) - cy) * S;
        SX[v * 3 + 2] = dot3(w, cam.f);
    }
    for (int t = 0; t < NT; t++) {
        uint32_t a = I[t * 3], b = I[t * 3 + 1], c = I[t * 3 + 2];
        float x0 = SX[a * 3], y0 = SX[a * 3 + 1], z0 = SX[a * 3 + 2], x1 = SX[b * 3], y1 = SX[b * 3 + 1], z1 = SX[b * 3 + 2], x2 = SX[c * 3], y2 = SX[c * 3 + 1], z2 = SX[c * 3 + 2];
        float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (fabsf(area) < 1e-12f) continue;
        int minx = (int)floorf(fminf(x0, fminf(x1, x2))), maxx = (int)ceilf(fmaxf(x0, fmaxf(x1, x2)));
        int miny = (int)floorf(fminf(y0, fminf(y1, y2))), maxy = (int)ceilf(fmaxf(y0, fmaxf(y1, y2)));
        if (minx < 0) minx = 0; if (miny < 0) miny = 0; if (maxx > RW - 1) maxx = RW - 1; if (maxy > RH - 1) maxy = RH - 1;
        for (int y = miny; y <= maxy; y++) for (int x = minx; x <= maxx; x++) {
            float px = x + 0.5f, py = y + 0.5f;
            float w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area;
            float w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area;
            float w2 = 1 - w0 - w1;
            if (w0 < -1e-6f || w1 < -1e-6f || w2 < -1e-6f) continue;
            float z = w0 * z0 + w1 * z1 + w2 * z2; size_t i = (size_t)y * RW + x;
            if (z > depth[i]) { depth[i] = z; tri[i] = t; bary[i * 2] = w0; bary[i * 2 + 1] = w1; }
        }
    }
    // shadow map from the light
    float az = (unlit == 2 && argc > 21 ? slaz : laz) * (float)M_PI / 180, el = (unlit == 2 && argc > 21 ? slel : lel) * (float)M_PI / 180;
    V3 L = { cosf(el) * sinf(az), sinf(el), cosf(el) * cosf(az) };   // toward the light
    // light basis: f = L, r = normalize(Y x f)... pick r perpendicular
    V3 lr = { L.z, 0, -L.x }; { float l = sqrtf(lr.x * lr.x + lr.z * lr.z); if (l < 1e-6f) { lr.x = 1; lr.z = 0; } else { lr.x /= l; lr.z /= l; } }
    V3 lu = { L.y * lr.z - L.z * lr.y, L.z * lr.x - L.x * lr.z, L.x * lr.y - L.y * lr.x };
    int SM = 4096; float SMS = SM / 1.9f; float *sm = NULL;
    if (shadowOn || gShadow > 0) {
        sm = malloc((size_t)SM * SM * sizeof(float)); for (size_t i = 0; i < (size_t)SM * SM; i++) sm[i] = -1e30f;
        float *LX = malloc((size_t)NV * 3 * sizeof(float));
        for (int v = 0; v < NV; v++) { V3 w = { P[v * 3], P[v * 3 + 1], P[v * 3 + 2] }; LX[v * 3] = SM * 0.5f + dot3(w, lr) * SMS; LX[v * 3 + 1] = SM * 0.5f - dot3(w, lu) * SMS; LX[v * 3 + 2] = dot3(w, L); }
        for (int t = 0; t < NT; t++) {
            uint32_t a = I[t * 3], b = I[t * 3 + 1], c = I[t * 3 + 2];
            float x0 = LX[a * 3], y0 = LX[a * 3 + 1], z0 = LX[a * 3 + 2], x1 = LX[b * 3], y1 = LX[b * 3 + 1], z1 = LX[b * 3 + 2], x2 = LX[c * 3], y2 = LX[c * 3 + 1], z2 = LX[c * 3 + 2];
            float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (fabsf(area) < 1e-12f) continue;
            int minx = (int)floorf(fminf(x0, fminf(x1, x2))), maxx = (int)ceilf(fmaxf(x0, fmaxf(x1, x2)));
            int miny = (int)floorf(fminf(y0, fminf(y1, y2))), maxy = (int)ceilf(fmaxf(y0, fmaxf(y1, y2)));
            if (minx < 0) minx = 0; if (miny < 0) miny = 0; if (maxx > SM - 1) maxx = SM - 1; if (maxy > SM - 1) maxy = SM - 1;
            for (int y = miny; y <= maxy; y++) for (int x = minx; x <= maxx; x++) {
                float px = x + 0.5f, py = y + 0.5f;
                float w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area, w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area, w2 = 1 - w0 - w1;
                if (w0 < -1e-6f || w1 < -1e-6f || w2 < -1e-6f) continue;
                float z = w0 * z0 + w1 * z1 + w2 * z2; size_t i = (size_t)y * SM + x; if (z > sm[i]) sm[i] = z;
            }
        }
        free(LX);
    }
    #define LIT(w, bias) ({ float _x = SM * 0.5f + dot3(w, lr) * SMS, _y = SM * 0.5f - dot3(w, lu) * SMS, _z = dot3(w, L); float _s = 0; int _n = 0; \
        for (int _dy = -2; _dy <= 2; _dy++) for (int _dx = -2; _dx <= 2; _dx++) { int _i = (int)_x + _dx, _j = (int)_y + _dy; _n++; \
            if (_i < 0 || _j < 0 || _i >= SM || _j >= SM) { _s += 1; continue; } _s += (_z >= sm[(size_t)_j * SM + _i] - (bias)) ? 1 : 0; } _s / _n; })

    // shade at SS, then box-filter down
    float *acc = calloc((size_t)W * H * 4, sizeof(float));
    float bias = 3.0f / SMS;
    for (int y = 0; y < RH; y++) for (int x = 0; x < RW; x++) {
        size_t i = (size_t)y * RW + x; int t = tri[i]; float r = 0, g = 0, b = 0, a = 0;
        if (t >= 0 && unlit != 2) {
            uint32_t ia = I[t * 3], ib = I[t * 3 + 1], ic = I[t * 3 + 2]; float w0 = bary[i * 2], w1 = bary[i * 2 + 1], w2 = 1 - w0 - w1;
            float u = w0 * UV[ia * 2] + w1 * UV[ib * 2] + w2 * UV[ic * 2], v = w0 * UV[ia * 2 + 1] + w1 * UV[ib * 2 + 1] + w2 * UV[ic * 2 + 1];
            float col[3]; sample(u, v, col);
            if (DM) {   // smeared texture: put stone detail back in
                float wfix = 1 - smooth01(DLO, DHI, dmap(u, v));
                if (wfix > 0.01f) {
                    V3 wp = { w0 * P[ia * 3] + w1 * P[ib * 3] + w2 * P[ic * 3], w0 * P[ia * 3 + 1] + w1 * P[ib * 3 + 1] + w2 * P[ic * 3 + 1], w0 * P[ia * 3 + 2] + w1 * P[ib * 3 + 2] + w2 * P[ic * 3 + 2] };
                    float gx = w0 * N[ia * 3] + w1 * N[ib * 3] + w2 * N[ic * 3], gy = w0 * N[ia * 3 + 1] + w1 * N[ib * 3 + 1] + w2 * N[ic * 3 + 1], gz = w0 * N[ia * 3 + 2] + w1 * N[ib * 3 + 2] + w2 * N[ic * 3 + 2];
                    float gl = sqrtf(gx * gx + gy * gy + gz * gz) + 1e-9f; gx /= gl; gy /= gl; gz /= gl;
                    float f;
                    if (NOFIX_ON && wp.x > NOFIX[0] && wp.x < NOFIX[1] && wp.y > NOFIX[2] && wp.y < NOFIX[3] && wp.z > NOFIX[4] && wp.z < NOFIX[5]) wfix = 0;
                    if (fabsf(gy) < 0.55f) {   // wall: bricks along the wall's direction, the direction snapped to 15 degrees so a flat wall's joints stay straight
                        float a = atan2f(gx, gz); float step = (float)M_PI / 12; a = roundf(a / step) * step;
                        f = bricks(wp.x * cosf(a) - wp.z * sinf(a), wp.y); }
                    else f = cobbles(wp.x, wp.z);
                    float m = 1 - wfix + wfix * f;
                    for (int c = 0; c < 3; c++) col[c] = clampf(col[c] * m, 0, 1);
                }
            }
            float k = 1;
            if (!unlit) {
                V3 nn = { w0 * N[ia * 3] + w1 * N[ib * 3] + w2 * N[ic * 3], w0 * N[ia * 3 + 1] + w1 * N[ib * 3 + 1] + w2 * N[ic * 3 + 1], w0 * N[ia * 3 + 2] + w1 * N[ib * 3 + 2] + w2 * N[ic * 3 + 2] };
                float nl = sqrtf(dot3(nn, nn)); if (nl > 0) { nn.x /= nl; nn.y /= nl; nn.z /= nl; }
                if (dot3(nn, cam.f) < 0) { nn.x = -nn.x; nn.y = -nn.y; nn.z = -nn.z; }   // back faces seen through gaps
                float d = dot3(nn, L); if (d < 0) d = 0;
                float s = 1;
                if (shadowOn && d > 0) { V3 w = { w0 * P[ia * 3] + w1 * P[ib * 3] + w2 * P[ic * 3], w0 * P[ia * 3 + 1] + w1 * P[ib * 3 + 1] + w2 * P[ic * 3 + 1], w0 * P[ia * 3 + 2] + w1 * P[ib * 3 + 2] + w2 * P[ic * 3 + 2] }; s = LIT(w, bias); }
                k = amb + dif * d * s;
            }
            r = col[0] * k; g = col[1] * k; b = col[2] * k; a = 1;
        } else if (gShadow > 0 && (t < 0 || unlit == 2)) {
            // ground plane at groundY under this screen pixel: invert the camera
            float sxv = (x + 0.5f - RW * 0.5f) / S + cx, syv = -(y + 0.5f - RH * 0.5f) / S + cy;
            // w = sxv*r + syv*u + zf*f with w.y = groundY
            if (fabsf(cam.f.y) > 1e-6f) {
                float zf = (groundY - sxv * cam.r.y - syv * cam.u.y) / cam.f.y;
                V3 w = { sxv * cam.r.x + syv * cam.u.x + zf * cam.f.x, groundY, sxv * cam.r.z + syv * cam.u.z + zf * cam.f.z };
                float s = LIT(w, bias); r = g = b = 0; a = gShadow * (1 - s);
            }
        }
        size_t o = ((size_t)(y / SS) * W + x / SS) * 4;
        acc[o] += r * a; acc[o + 1] += g * a; acc[o + 2] += b * a; acc[o + 3] += a;   // premultiplied sum
    }
    uint8_t *img = malloc((size_t)W * H * 4); float inv = 1.0f / (SS * SS);
    for (size_t i = 0; i < (size_t)W * H; i++) {
        float a = acc[i * 4 + 3] * inv;
        for (int c = 0; c < 3; c++) { float v = a > 0 ? acc[i * 4 + c] * inv / a : 0; img[i * 4 + c] = (uint8_t)(clampf(powf(clampf(v, 0, 1), 1.0f), 0, 1) * 255 + 0.5f); }
        img[i * 4 + 3] = (uint8_t)(clampf(a, 0, 1) * 255 + 0.5f);
    }
    FILE *f = fopen(out, "wb"); fwrite(img, 1, (size_t)W * H * 4, f); fclose(f);
    return 0;
}
