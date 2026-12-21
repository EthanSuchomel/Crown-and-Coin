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
