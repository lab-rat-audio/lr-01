// chords.h - akor kurma ve seslendirme (prototip 3'teki build()/voice() ile ayni mantik)
#pragma once
#include <string.h>

namespace chords {

// Joystick yonleri (asama 2). NONE = duz uclu akor.
enum Dir { NONE = -1, D_7 = 0, D_MAJ7, D_ADD9, D_6, D_SUS4, D_SUS2, D_FLIP, D_WIDE };

static const int MAJ[7] = {0, 2, 4, 5, 7, 9, 11};
static const char *NN[12] = {"C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"};

struct Chord { int root; int r[4]; int n; bool wide; };
struct Voicing { int notes[6]; float amps[6]; int n; };

inline int at(int deg, int i) { int k = deg + i; return MAJ[k % 7] + 12 * (k / 7); }

// deg: 0..6 (I..VII), key: 0..11 (0 = C), dir: joystick yonu
inline Chord build(int deg, int key, int dir) {
  int iv[4] = {at(deg, 0), at(deg, 2), at(deg, 4), 0};
  int n = 3; bool wide = false;
  switch (dir) {
    case D_7: iv[3] = at(deg, 6); n = 4; break;
    case D_MAJ7: iv[3] = iv[0] + 11; n = 4; break;
    case D_ADD9: iv[3] = at(deg, 8); n = 4; break;
    case D_6: iv[3] = at(deg, 5); n = 4; break;
    case D_SUS4: iv[1] = at(deg, 3); break;
    case D_SUS2: iv[1] = at(deg, 1); break;
    case D_FLIP: { int t = iv[1] - iv[0]; iv[1] = iv[0] + (t == 4 ? 3 : 4); if (iv[2] - iv[0] == 6) iv[2] = iv[0] + 7; } break;
    case D_WIDE: wide = true; break;
  }
  Chord c; c.n = n; c.wide = wide; c.root = (key + iv[0]) % 12;
  for (int i = 0; i < n; i++) c.r[i] = iv[i] - iv[0];
  return c;
}

// Sicak, yakin seslendirme: bas + (besli) + orta sesler + ustte hafif kok
inline Voicing voice(const Chord &c) {
  int mids[4], m = c.n;
  for (int i = 0; i < m; i++) {
    int pc = (c.root + c.r[i]) % 12, best = 0, bd = 99;
    for (int x = 52; x <= 74; x++) if (x % 12 == pc) { int d = x > 62 ? x - 62 : 62 - x; if (d < bd) { bd = d; best = x; } }
    mids[i] = best;
  }
  for (int pass = 0; pass < 2; pass++) {
    for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) if (mids[j] < mids[i]) { int t = mids[i]; mids[i] = mids[j]; mids[j] = t; }
    if (pass == 0 && c.wide && m >= 3) mids[1] += 12; else break;
  }
  Voicing v; v.n = 0;
  int b = 36 + c.root; if (b > 45) b -= 12;
  v.notes[v.n] = b; v.amps[v.n++] = .75f;
  if (m == 3) { v.notes[v.n] = b + 7; v.amps[v.n++] = .38f; }
  for (int i = 0; i < m; i++) { v.notes[v.n] = mids[i]; v.amps[v.n++] = .48f; }
  int t = mids[m - 1] + 1; while (t % 12 != c.root) t++;
  if (v.n < 6) { v.notes[v.n] = t; v.amps[v.n++] = .2f; }
  return v;
}

// Akor adi, ornek: "Am7", "Fadd9", "Bdim"
inline void name(const Chord &c, char *out) {
  auto h = [&](int n) { for (int i = 0; i < c.n; i++) if (c.r[i] == n) return true; return false; };
  const char *q;
  if (h(5) && !h(3) && !h(4)) q = "sus4";
  else if (h(2) && !h(3) && !h(4)) q = "sus2";
  else {
    bool dim = !h(4) && h(6) && !h(7), maj = h(4);
    q = maj ? "" : (dim ? "dim" : "m");
    if (c.n > 3) {
      int t = c.r[3];
      if (t == 14) q = maj ? "add9" : (dim ? "dimadd9" : "madd9");
      else if (t == 9) q = maj ? "6" : (dim ? "dim6" : "m6");
      else if (t == 11) q = maj ? "maj7" : "mM7";
      else if (t == 10) q = maj ? "7" : (dim ? "m7b5" : "m7");
    }
  }
  strcpy(out, NN[c.root]); strcat(out, q);
}

}  // namespace chords
