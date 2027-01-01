// engine.h - "Tozlu Bant" ses motoru
// Tarayici prototipindeki engine3.js'in C++ hali (kaset dongusu cikarildi).
// Platformdan bagimsiz: ESP32'de de bilgisayarda da derlenir.
#pragma once
#pragma GCC optimize("O2")
#include <math.h>
#include <stdint.h>
#include <string.h>

namespace synth {

// ---- hizli matematik (ESP32'de sinf/powf/tanf cok yavas) ----
static float SINT[1025];
static bool sintReady = false;
inline void initSin() { if (sintReady) return; for (int i = 0; i <= 1024; i++) SINT[i] = sinf(6.283185307f * i / 1024); sintReady = true; }
// faz 0..1 -> sin
inline float fsin(float ph) {
  ph -= (int)ph; if (ph < 0) ph += 1;
  float x = ph * 1024; int i = (int)x; float f = x - i;
  return SINT[i] + (SINT[i + 1] - SINT[i]) * f;
}
inline float fcos(float ph) { return fsin(ph + .25f); }
// 2^x (|x| < ~20), hata < %0.01
inline float fexp2(float x) {
  float fl = floorf(x), f = x - fl;
  float p = 1 + f * (0.6931472f + f * (0.2402265f + f * (0.0555041f + f * (0.0096181f + f * 0.0013334f))));
  union { float f; int32_t i; } u; u.i = ((int32_t)fl + 127) << 23;
  return p * u.f;
}
// tan(x), 0..1.3 rad
inline float ftan(float x) { float x2 = x * x; return x * (15 - x2) / (15 - 6 * x2); }

static const int NV = 10;      // toplam ses: 6 akor + 4 susleme
static const int CH = 6;       // akor sesleri
static const int BLK = 32;     // kontrol hizi: 32 ornekte bir
static const float TAU = 6.283185307f;

// Ses karakteri (preset). Varsayilan = Tozlu Bant.
struct Preset {
  float saw = .55f, tri = .45f, sin_ = 0, pul = 0, det = 7;
  float atk = .5f, dec = 2, sus = 1, rel = 1.6f;
  float cut = 1300, env = .5f, res = .12f;
  float wow = 1, flut = .6f, cho = .25f, drive = 1.8f, hiss = .012f, damp = .45f, glide = .09f;
  bool retrig = false;
};

// Canli kontroller (0..1). Asama 2'de potlar/joystick/ivmeolcer bunlari degistirir.
struct Knobs {
  float tone = .5f, space = .5f, life = .4f, vol = .7f, age = .35f;
  float drops = 0;       // bandin kisa ses dususleri: 0 = kapali (arizaya benziyordu), 1 = eski hali
  float tx = 0, ty = 0;  // egim (asama 3)
};

class Engine {
 public:
  Preset P;
  Knobs K;

  void begin(float sr) {
    SR = sr; bs = BLK / SR; initSin();
    static const float PAN[NV] = {0, -.3f, -.55f, .15f, .55f, .35f, -.6f, -.2f, .2f, .6f};
    for (int i = 0; i < NV; i++) {
      Voice &v = V[i];
      memset(&v, 0, sizeof(v));
      v.f = v.ft = 220; v.p1 = rnd(); v.p2 = rnd(); v.i1 = v.i2 = .005f;
      setPan(v, PAN[i]);
      v.sw = rnd(); v.swr = .025f + rnd() * .06f;
      v.br = rnd(); v.brr = .03f + rnd() * .05f;
      v.swg = 1; v.orn = i >= CH; v.sus = 1; v.kt = 1;
    }
    float rs = SR / 44100.f;
    static const int fl[4] = {1931, 2477, 2953, 3547}, al[4] = {142, 379, 163, 331};
    for (int j = 0; j < 4; j++) {
      FL[j] = (int)lroundf(fl[j] * rs); if (FL[j] > FMAX) FL[j] = FMAX;
      AL[j] = (int)lroundf(al[j] * rs); if (AL[j] > AMAX) AL[j] = AMAX;
    }
  }

  // Akor calar: notes = MIDI notalari (en fazla 6, -1 = bos), amps = ses seviyeleri
  void chord(const int *notes, const float *amps, int n) {
    curN = 0;
    for (int i = 0; i < CH; i++) {
      Voice &v = V[i];
      int nn = i < n ? notes[i] : -1;
      if (nn < 0) { v.gate = 0; continue; }
      cur[curN++] = nn;
      v.ft = mtof(nn); v.kt = powf(v.ft / 261.6f, .35f);
      if (!v.gate && v.lvl < .02f) v.f = v.ft;
      if (!v.gate || P.retrig) v.st = 0;
      v.gate = 1; v.amp = amps[i];
    }
  }
  void off() { for (int i = 0; i < CH; i++) V[i].gate = 0; nextT = -1; }
  // Tek nota (asama 3: strum seridi)
  void pluck(int note, float amp, float pan) { trig(note, amp, .04f, pan); }

  // Stereo float cikis, n ornek
  void process(float *L, float *R, int n) {
    const float wI = .52f / SR, fI = 6.1f / SR, cI = .37f / SR, base = SR * .008f;
    for (int s = 0; s < n; s++) {
      if (cnt <= 0) { control(); cnt = BLK; }
      cnt--;
      float l = 0, r = 0;
      for (int i = 0; i < NV; i++) {
        Voice &v = V[i];
        if (!v.gate && v.lvl < 1e-5f) continue;
        if (v.gate) {
          if (v.st == 0) { v.lvl += (1.25f - v.lvl) * v.ca; if (v.lvl >= 1) { v.lvl = 1; v.st = 1; } }
          else v.lvl += (v.sus - v.lvl) * v.cd;
        } else v.lvl -= v.lvl * v.cr;
        float p = v.p1 + v.i1; if (p >= 1) p -= 1; v.p1 = p;
        float q = v.p2 + v.i2; if (q >= 1) q -= 1; v.p2 = q;
        float x = (osc(p, v.i1, v) + .8f * osc(q, v.i2, v)) * .5f;
        float v3 = x - v.s2, v1 = v.a1 * v.s1 + v.a2 * v3, v2 = v.s2 + v.a2 * v.s1 + v.a3 * v3;
        v.s1 = 2 * v1 - v.s1; v.s2 = 2 * v2 - v.s2;
        float y = v2 * v.lvl * v.amp * v.swg;
        l += y * v.gl; r += y * v.gr;
      }
      if (P.hiss > 0) {
        hs1 += (rnd() * 2 - 1 - hs1) * .3f; hs2 += (rnd() * 2 - 1 - hs2) * .3f;
        float h = P.hiss * (.25f + act) * (.4f + 1.4f * K.age);
        l += hs1 * h; r += hs2 * h;
      }
      l *= .32f; r *= .32f;
      // bant: wow + flutter + chorus
      dl[dw] = l; drr[dw] = r;
      wowp += wI; if (wowp >= 1) wowp -= 1;
      flp += fI; if (flp >= 1) flp -= 1;
      chp += cI; if (chp >= 1) chp -= 1;
      float am = .35f + 1.3f * K.age;
      float wd = base + SR * (.0012f * P.wow * am * fsin(wowp) + .00004f * P.flut * am * fsin(flp));
      float cd = SR * .0016f * P.cho, cm = P.cho;
      float c1 = wd + cd * (1 + fsin(chp)), c2 = wd + cd * (1 + fcos(chp));
      l = tap(dl, wd) * (1 - .45f * cm) + tap(dl, c1) * .6f * cm;
      r = tap(drr, wd) * (1 - .45f * cm) + tap(drr, c2) * .6f * cm;
      dw = (dw + 1) & DM;
      dg += (dgT - dg) * .004f; l *= dg; r *= dg;
      // reverb: 4 hatli FDN
      float iL = ap(1, ap(0, l)) * .35f, iR = ap(3, ap(2, r)) * .35f;
      float a = FB[0][FI[0]], b = FB[1][FI[1]], c = FB[2][FI[2]], e = FB[3][FI[3]];
      FZ[0] += (a - FZ[0]) * dmp; FZ[1] += (b - FZ[1]) * dmp; FZ[2] += (c - FZ[2]) * dmp; FZ[3] += (e - FZ[3]) * dmp;
      float hh = (FZ[0] + FZ[1] + FZ[2] + FZ[3]) * .5f;
      FB[0][FI[0]] = (FZ[0] - hh) * FG[0] + iL; FB[1][FI[1]] = (FZ[1] - hh) * FG[1] + iR;
      FB[2][FI[2]] = (FZ[2] - hh) * FG[2] + iL; FB[3][FI[3]] = (FZ[3] - hh) * FG[3] + iR;
      for (int j = 0; j < 4; j++) if (++FI[j] >= FL[j]) FI[j] = 0;
      l = l * dry + (a * .7f + c * .5f - e * .2f) * wet;
      r = r * dry + (b * .7f + e * .5f - c * .2f) * wet;
      // satürasyon + ton + DC
      l = sc(l * P.drive) * satN; r = sc(r * P.drive) * satN;
      lo1 += (l - lo1) * oc; lo2 += (r - lo2) * oc;
      dc1 = lo1 - dx1 + .9995f * dc1; dx1 = lo1;
      dc2 = lo2 - dx2 + .9995f * dc2; dx2 = lo2;
      L[s] = sc(dc1 * vol) * .92f; R[s] = sc(dc2 * vol) * .92f;
    }
  }

  float activity() const { return act; }

 private:
  struct Voice {
    float f, ft, p1, p2, i1, i2, lvl, amp, gl, gr, s1, s2, a1, a2, a3, dr, dt, dc;
    float sw, swr, br, brr, swg, hold, ca, cd, cr, sus, ws, wt, wi, wp, kt;
    int gate, st, orn;
  };
  Voice V[NV];
  float SR = 44100, bs = BLK / 44100.f;
  uint32_t seed = 0x2545F491u;
  int cur[CH], curN = 0;

  static const int DM = 2047;
  float dl[2048] = {0}, drr[2048] = {0};
  int dw = 0;
  static const int FMAX = 3600, AMAX = 400;
  float FB[4][FMAX] = {{0}}, AB[4][AMAX] = {{0}};
  int FL[4], AL[4], FI[4] = {0}, AI[4] = {0};
  float FZ[4] = {0}, FG[4] = {0};

  int cnt = 0;
  float act = 0, wowp = 0, flp = 0, chp = 0, hs1 = 0, hs2 = 0, lo1 = 0, lo2 = 0;
  float dc1 = 0, dc2 = 0, dx1 = 0, dx2 = 0, dmp = .3f, wet = .3f, dry = 1, oc = .5f;
  float satN = 1, glc = .1f, vol = .5f, nextT = -1, vibp = 0, txs = 0, tys = 0;
  float dg = 1, dgT = 1, dgt = 0;
  int anyGate = 0, nextN = 0;
  uint32_t ctl = 0;
  float cA = 0, cD = 0, cR = 0, oA = 0, oD = 0, oR = 0, det = 1;

  float rnd() { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed * 2.3283064e-10f; }
  static float blep(float t, float dt) {
    if (t < dt) { t /= dt; return t + t - t * t - 1; }
    if (t > 1 - dt) { t = (t - 1) / dt; return t * t + t + t + 1; }
    return 0;
  }
  static float sc(float x) { if (x > 3) return 1; if (x < -3) return -1; float x2 = x * x; return x * (27 + x2) / (27 + 9 * x2); }
  static float mtof(float m) { return 440.f * powf(2.f, (m - 69) / 12.f); }
  float k1(float t) { return 1 - expf(-1.f / ((t > .001f ? t : .001f) * SR)); }
  static void setPan(Voice &v, float p) { v.gl = cosf((p + 1) * 0.7853982f); v.gr = sinf((p + 1) * 0.7853982f); }

  float ap(int j, float x) {
    float *b = AB[j]; int i = AI[j]; float y = b[i]; float v = x + y * .6f;
    b[i] = v; AI[j] = i + 1 >= AL[j] ? 0 : i + 1; return y - v * .6f;
  }
  float tap(const float *b, float d) const {
    float p = dw - d; if (p < 0) p += 2048;
    int i = (int)p; float f = p - i;
    return b[i & DM] * (1 - f) + b[(i + 1) & DM] * f;
  }
  void trig(int note, float amp, float hold, float pan) {
    int k = CH;
    for (int i = CH + 1; i < NV; i++) if (V[i].lvl < V[k].lvl) k = i;
    Voice &v = V[k];
    v.f = v.ft = mtof(note); v.kt = 1; v.gate = 1; v.st = 0; v.hold = hold; v.amp = amp; v.s1 = v.s2 = 0;
    setPan(v, pan);
  }
  void pickOrn() {
    int mids[CH], m = 0;
    for (int i = 0; i < curN; i++) if (cur[i] >= 50) mids[m++] = cur[i];
    if (!m) return;
    int n = mids[(int)(rnd() * m) % m] + 12; if (n < 64) n += 12; if (n > 91) n -= 12;
    trig(n, .2f + rnd() * .12f, .12f + rnd() * .35f, rnd() * 1.4f - .7f);
    if (rnd() < K.life * .55f) {
      int up = 999;
      for (int i = 0; i < m; i++) { int x = mids[i]; while (x <= n) x += 12; if (x < up) up = x; }
      if (up <= 96) { nextN = up; nextT = .22f + rnd() * .3f; }
    }
  }
  float osc(float p, float inc, const Voice &v) {
    float o = 0;
    if (v.ws != 0 || v.wp != 0) {
      float sa = 2 * p - 1 - blep(p, inc); o += v.ws * sa;
      if (v.wp != 0) { float q = p + .5f; if (q >= 1) q -= 1; o += v.wp * .5f * (sa - (2 * q - 1 - blep(q, inc))); }
    }
    if (v.wt != 0) o += v.wt * (4 * fabsf(p - .5f) - 1);
    if (v.wi != 0) o += v.wi * fsin(p);
    return o;
  }
  void control() {
    txs += (K.tx - txs) * .06f; tys += (K.ty - tys) * .06f;
    float life = K.life, tm = fexp2((K.tone - .5f) * 4 + tys * 2.2f);
    vibp += 5.2f * bs; if (vibp > 1) vibp -= 1;
    float vib = fsin(vibp) * fabsf(txs) * 28;
    bool slow = (ctl++ & 7) == 0;  // agir katsayilar her 8 kontrol adiminda (~6 ms)
    if (slow) {
      cA = k1(P.atk / 3); cD = k1(P.dec / 3); cR = k1(P.rel / 3); oA = k1(.004f); oD = k1(.9f); oR = k1(.5f);
      glc = 1 - expf(-bs / P.glide); det = powf(2.f, P.det / 1200.f);
    }
    float drc = bs / 1.5f;
    float sum = 0; anyGate = 0;
    for (int i = 0; i < NV; i++) {
      Voice &v = V[i];
      if (v.orn) {
        v.ca = oA; v.cd = oD; v.cr = oR; v.sus = 0; v.ws = 0; v.wt = .55f; v.wi = .45f; v.wp = 0;
        if (v.gate && (v.hold -= bs) <= 0) v.gate = 0;
      } else {
        v.ca = cA; v.cd = cD; v.cr = cR; v.sus = P.sus; v.ws = P.saw; v.wt = P.tri; v.wi = P.sin_; v.wp = P.pul;
        if (v.gate) anyGate = 1;
      }
      if (--v.dc <= 0) { v.dc = (.8f + rnd() * 2.5f) / bs; v.dt = (rnd() * 2 - 1) * (1.2f + life * 12); }
      v.dr += (v.dt - v.dr) * drc; v.f += (v.ft - v.f) * glc;
      float fr = v.f * fexp2((v.dr + vib) * (1.f / 1200.f));
      v.i1 = fr / SR; v.i2 = fr * det / SR;
      v.sw += v.swr * bs; if (v.sw > 1) v.sw -= 1;
      v.br += v.brr * bs; if (v.br > 1) v.br -= 1;
      v.swg = v.orn ? 1 : 1 - life * .5f * (.5f + .5f * fsin(v.sw));
      float fc = v.orn ? (1800 + 2400 * v.lvl) * tm
                       : P.cut * tm * (1 + P.env * 2 * v.lvl) * (1 + .3f * life * fsin(v.br)) * v.kt;
      if (fc < 60) fc = 60; if (fc > SR * .4f) fc = SR * .4f;
      float g = ftan(3.1415927f * fc / SR), k = 2 - 2 * (v.orn ? .05f : P.res);
      v.a1 = 1 / (1 + g * (g + k)); v.a2 = g * v.a1; v.a3 = g * v.a2;
      sum += v.lvl * v.amp;
    }
    act += ((sum < 1.5f ? sum : 1.5f) - act) * .02f;
    if (anyGate && life > .05f && rnd() < life * life * .8f * bs) pickOrn();
    if (nextT >= 0) { nextT -= bs; if (nextT < 0 && anyGate) trig(nextN, .2f + rnd() * .12f, .12f + rnd() * .35f, rnd() * 1.4f - .7f); }
    if (slow) {
      float t60 = 1.2f + powf(K.space, 1.5f) * 14;
      for (int j = 0; j < 4; j++) FG[j] = powf(10.f, -3.f * FL[j] / (SR * t60));
      dmp = 1 - expf(-TAU * (1200 + (1 - P.damp) * 5000 * sqrtf(tm)) / SR);
      wet = K.space * .8f; dry = 1 - K.space * .3f;
      float ocf = 5000 * tm + 2500; if (ocf > 16000) ocf = 16000;
      oc = 1 - expf(-TAU * ocf / SR);
      satN = 1 / powf(P.drive, .75f); vol = K.vol * K.vol * 3.6f;
    }
    float age = K.age;
    if (dgt > 0) { dgt -= bs; if (dgt <= 0) dgT = 1; }
    else if (rnd() < K.drops * age * age * .25f * bs) { dgT = .35f + rnd() * .35f; dgt = .06f + rnd() * .18f; }
  }
};

}  // namespace synth
