// =====================================================================
//  Lab Rat Audio LR-01  /  firmware: CHORD (asama 3: tam cihaz)
//  ESP32-S3 N16R8 / Arduino IDE "ESP32S3 Dev Module", esp32 core 4.x
//
//  7 akor tusu, joystick (akor rengi), 4 pot (TONE LIFE ROOM VOL),
//  enkoder (ton / strum seviyesi), SEQ HOLD CHAR, 4 dokunmatik strum seridi,
//  egim (vibrato + parlaklik), 128x64 OLED. Ses: Tozlu Bant motoru (engine.h).
// =====================================================================
#define DEVICE_NAME "LR-01"     // donanim: hangi firmware yuklenirse yuklensin ayni kalir
#define FIRMWARE_NAME "CHORD"   // bu firmware

#include <ESP_I2S.h>
#include <Wire.h>
#include <driver/touch_sens.h>
#include "engine.h"
#include "chords.h"
#include "oled.h"

// ---- USB SES: USB Mode = "USB-OTG (TinyUSB)" ile derlenirse bilgisayar cihazi stereo ses girisi olarak gorur ----
// "Hardware CDC and JTAG" ile derlenirse bu bolum hic girmez, eskisi gibi calisir.
// Gorunen ad (LR-01) build_opt.h dosyasinda: USB, setup() baslamadan acilir.
// Yeniden yuklemek icin gerekirse enkodere (GPIO0 = BOOT) basili tutup USB'yi tak.
#define USB_AUDIO (!ARDUINO_USB_MODE)
#if USB_AUDIO
#include "USB.h"
#include "USBAudioCard.h"
USBAudioCard uac(44100, UAC_BPS_16, UAC_SPK_NONE, UAC_MIC_STEREO);
volatile bool usbRec = false; volatile uint32_t usbSent = 0, usbLost = 0;
static void onUsbAudio(void *, esp_event_base_t, int32_t id, void *d) {
  if (id == ARDUINO_USB_AUDIO_CARD_INTERFACE_ENABLE_EVENT) usbRec = ((arduino_usb_audio_card_event_data_t *)d)->interface_enable.enable;
}
#endif

// ---------------- HANGI CIHAZ? ----------------
// 1 = lehimli LR-01 (tus 1 = GPIO46, GPIO12 = pil olcumu)
// 0 = breadboard (tus 1 = GPIO12, pil gostergesi yok)
#define LR01_SOLDERED 1

// ---------------- HANGI PARCALAR BAGLI? ----------------
// Montaj sirasinda henuz lehimlenmemis parcayi 0 yap: bosta kalan pin okunmaz,
// yerine sabit deger kullanilir. Biten cihazda hepsi 1. (Ekran ve egim kendiliginden algilanir.)
#define HAVE_POTS 1
#define HAVE_JOYSTICK 1
#define HAVE_ENCODER 1
#define HAVE_STRUM 1
const float POT_DEFAULT[4] = {.5f, .4f, .4f, .35f};     // potlar yokken: TONE LIFE ROOM VOL

// ---------------- PIN HARITASI ----------------
const int PIN_BCK = 41, PIN_LCK = 42, PIN_DIN = 47;     // PCM5102A
#if LR01_SOLDERED
const int KEY_PINS[7] = {46, 13, 14, 15, 16, 17, 18};   // akor tuslari (diger bacak GND)
const int PIN_BAT = 12;                                 // MT3608 VIN+ -> 10k -> GPIO12 -> 10k -> GND
const int SDA_PIN = 40, SCL_PIN = 39;                   // OLED + MPU6050 (lehimli cihazda siyah tel = SDA, mavi tel = SCL)
#else
const int KEY_PINS[7] = {12, 13, 14, 15, 16, 17, 18};
const int PIN_BAT = -1;                                 // olcum yok
const int SDA_PIN = 39, SCL_PIN = 40;                   // OLED + MPU6050
#endif
const int POT_PINS[4] = {3, 7, 8, 9};                   // TONE LIFE ROOM VOL
const int JOY_X = 10, JOY_Y = 6;
const int ENC_A = 21, ENC_B = 38;
const int LADDER = 11;                                  // SEQ HOLD CHAR ENK-BAS
const int ENC_SW = 0;                                   // encoder KEY (basinca GND). 44 (RX) USB cipiyle cakisir; 0 = BOOT: acilirken basili tutma
const int TOUCH_PINS[4] = {1, 2, 4, 5};                 // strum seritleri

// ---------------- AYARLAR (gerekirse degistir) ----------------
const bool OLED_SH1106 = false;      // ekran 2 piksel kayik / kenarda cizgi varsa true yap
bool POT_INVERT[4] = {false, false, false, false};
bool JOY_INVERT_X = false, JOY_INVERT_Y = false, JOY_SWAP_XY = false;
bool TILT_INVERT_X = false, TILT_INVERT_Y = false, TILT_SWAP_XY = false;
const int ENC_STEPS = 4;             // bir tik icin adim (tik basina 2 ton atliyorsa 2'yi dene, hic atlamiyorsa 2)
const float JOY_DEAD = 0.35f;
const float BAT_SCALE = 2.0f;        // 10k/10k bolucu; multimetre farkli derse: 2.0 * gercek / ekrandaki
const float TILT_DEAD = 0.06f, TILT_RANGE = 0.40f;  // g cinsinden

const int SR = 44100, FRAMES = 64;

// ---------------- SES ----------------
synth::Engine engine;
I2SClass i2s;
struct Cmd { int8_t type; int8_t n; int8_t notes[6]; float amps[6]; };
enum { CMD_CHORD = 1, CMD_OFF, CMD_PRESET, CMD_PLUCK };
QueueHandle_t cmdQ;
volatile float cpuLoad = 0;

struct PresetDef { const char *name; synth::Preset p; };
PresetDef PRESETS[4];
void definePresets() {
  synth::Preset p;  // Tozlu Bant varsayilan
  PRESETS[0] = {"DUSTY TAPE", p};
  p = synth::Preset(); p.saw = .1f; p.tri = .6f; p.sin_ = .4f; p.det = 3; p.atk = .012f; p.dec = 2.5f; p.sus = .3f; p.rel = 1.2f;
  p.cut = 900; p.env = 1.6f; p.res = .05f; p.wow = .3f; p.flut = .3f; p.cho = .1f; p.drive = 1.2f; p.hiss = 0; p.damp = .6f; p.glide = .04f; p.retrig = true;
  PRESETS[1] = {"FELT", p};
  p = synth::Preset(); p.saw = .8f; p.tri = 0; p.sin_ = .25f; p.det = 12; p.atk = 1.4f; p.dec = 2; p.sus = 1; p.rel = 3.5f;
  p.cut = 800; p.env = .9f; p.res = .18f; p.wow = .2f; p.flut = .1f; p.cho = .6f; p.drive = 1.3f; p.hiss = 0; p.damp = .3f; p.glide = .2f;
  PRESETS[2] = {"GLOW PAD", p};
  p = synth::Preset(); p.saw = 0; p.tri = 0; p.sin_ = .5f; p.pul = .55f; p.det = 4; p.atk = .2f; p.dec = 2; p.sus = 1; p.rel = .9f;
  p.cut = 1500; p.env = .2f; p.res = .1f; p.wow = .35f; p.flut = .2f; p.cho = .3f; p.drive = 2.4f; p.hiss = .004f; p.damp = .5f; p.glide = .08f;
  PRESETS[3] = {"REED ORGAN", p};
}

void audioTask(void *) {
  static float L[FRAMES], R[FRAMES];
  static int16_t out[FRAMES * 2];
  const float blockUs = 1e6f * FRAMES / SR;
  for (;;) {
    Cmd c;
    while (xQueueReceive(cmdQ, &c, 0) == pdTRUE) {
      if (c.type == CMD_CHORD) { int nt[6]; for (int i = 0; i < 6; i++) nt[i] = c.notes[i]; engine.chord(nt, c.amps, c.n); }
      else if (c.type == CMD_OFF) engine.off();
      else if (c.type == CMD_PRESET) engine.P = PRESETS[c.n].p;
      else if (c.type == CMD_PLUCK) engine.pluck(c.notes[0], c.amps[0], c.amps[1]);
    }
    uint32_t t0 = micros();
    engine.process(L, R, FRAMES);
    for (int i = 0; i < FRAMES; i++) { out[2 * i] = (int16_t)(L[i] * 32000.f); out[2 * i + 1] = (int16_t)(R[i] * 32000.f); }
    cpuLoad = cpuLoad * .99f + .01f * ((micros() - t0) / blockUs);
#if USB_AUDIO
    if (usbRec) { uint16_t w = uac.write(out, sizeof(out)); usbSent += w; usbLost += sizeof(out) - w; }
#endif
    i2s.write((uint8_t *)out, sizeof(out));
  }
}

// ---------------- DURUM ----------------
int keyRoot = 0;                 // 0 = C
int presetIdx = 0;
bool holdOn = false;
int seqState = 0;                // 0 kapali, 1 kayit, 2 calma
float strumLevel = .6f;
int encMode = 0;                 // 0 = KEY, 1 = STRUM
int8_t heldStack[7]; int heldN = 0;
bool keyState[7]; uint32_t keyLowT[7];   // keyLowT: temasin en son goruldugu an
const uint32_t KEY_RELEASE_MS = 60;      // temas bundan kisa koparsa tus hala basili sayilir (basma gecikmez)
int joyDir = chords::NONE;
int lastDeg = -1, lastDir = chords::NONE;  // HOLD icin
int curDeg = -1, curDir = chords::NONE;    // su an calan
chords::Chord curChord; bool haveChord = false;
float potVal[4] = {-1, -1, -1, -1}, potShown[4] = {-1, -1, -1, -1};

// gecici ekran bilgisi (pot cevirince vb.)
char popLabel[16] = ""; int popValue = -1; uint32_t popUntil = 0;
void popup(const char *label, int value) { strncpy(popLabel, label, 15); popLabel[15] = 0; popValue = value; popUntil = millis() + 1200; }

// akor dizisi
struct SeqEv { int8_t deg, dir; uint32_t dur; };
SeqEv seq[64]; int seqN = 0, seqI = 0;
uint32_t seqT0 = 0, recT0 = 0; int recDeg = -2, recDir = 0;

// ---------------- AKOR CALMA ----------------
void sendChordNow(int deg, int dir) {
  chords::Chord ch = chords::build(deg, keyRoot, dir);
  chords::Voicing v = chords::voice(ch);
  Cmd c; c.type = CMD_CHORD; c.n = v.n;
  for (int i = 0; i < 6; i++) { c.notes[i] = i < v.n ? v.notes[i] : -1; c.amps[i] = i < v.n ? v.amps[i] : 0; }
  xQueueSend(cmdQ, &c, 0);
  curChord = ch; haveChord = true;
}
void sendOff() { Cmd c; c.type = CMD_OFF; c.n = 0; xQueueSend(cmdQ, &c, 0); }

void recordEvent(int deg, int dir) {
  if (seqState != 1) return;
  if (deg == recDeg && dir == recDir) return;
  uint32_t now = millis();
  if (recDeg != -2 && seqN < 64) {
    uint32_t d = now - recT0;
    if (d > 120 && !(seqN == 0 && recDeg < 0)) seq[seqN++] = {(int8_t)recDeg, (int8_t)recDir, d};
  }
  recDeg = deg; recDir = dir; recT0 = now;
}

float tiltZeroX = 0, tiltZeroY = 0, accX = 0, accY = 0;

// Hangi akor calmali? Oncelik: basili tus > dizi > HOLD
void resolve() {
  int deg = -1, dir = chords::NONE;
  if (heldN) { deg = heldStack[heldN - 1]; dir = joyDir; }
  else if (seqState == 2 && seqN) { deg = seq[seqI].deg; dir = seq[seqI].dir; }
  else if (holdOn && lastDeg >= 0) { deg = lastDeg; dir = joyDir >= 0 ? joyDir : lastDir; }
  if (heldN) recordEvent(deg, dir); else recordEvent(-1, 0);
  if (deg == curDeg && dir == curDir) return;
  bool fresh = curDeg < 0 && deg >= 0;
  curDeg = deg; curDir = dir;
  if (deg >= 0) { sendChordNow(deg, dir); if (fresh) { tiltZeroX = accX; tiltZeroY = accY; } }
  else sendOff();
}

// ---------------- AKOR TUSLARI ----------------
void updateKeys() {
  uint32_t now = millis();
  for (int k = 0; k < 7; k++) {
    bool contact = digitalRead(KEY_PINS[k]) == LOW;
    if (contact) keyLowT[k] = now;
    bool down = contact || (keyState[k] && now - keyLowT[k] < KEY_RELEASE_MS);
    if (down == keyState[k]) continue;
    keyState[k] = down;
    if (down) {
      // HOLD acikken calan akorun tusuna tekrar basmak susturur
      if (holdOn && !heldN && curDeg == k && seqState != 2) { lastDeg = -1; continue; }
      heldStack[heldN++] = k; lastDeg = k; lastDir = joyDir;
      tiltZeroX = accX; tiltZeroY = accY;
    } else {
      int j = 0; for (int i = 0; i < heldN; i++) if (heldStack[i] != k) heldStack[j++] = heldStack[i];
      heldN = j;
    }
  }
}

// ---------------- POTLAR ----------------
const char *POT_NAME[4] = {"TONE", "LIFE", "ROOM", "VOL"};
void updatePots() {
#if !HAVE_POTS
  engine.K.tone = POT_DEFAULT[0]; engine.K.life = POT_DEFAULT[1];
  engine.K.space = POT_DEFAULT[2]; engine.K.vol = POT_DEFAULT[3];
  return;
#endif
  auto clip = [](float v) { v = (v - .02f) / .96f; return v < 0 ? 0.f : (v > 1 ? 1.f : v); };
  for (int i = 0; i < 4; i++) {
    float v = analogRead(POT_PINS[i]) / 4095.f;
    if (POT_INVERT[i]) v = 1 - v;
    potVal[i] = potVal[i] < 0 ? v : potVal[i] + (v - potVal[i]) * .15f;
    float c = clip(potVal[i]);
    if (potShown[i] < 0) potShown[i] = c;
    else if (fabsf(c - potShown[i]) > .015f) { potShown[i] = c; popup(POT_NAME[i], (int)(c * 100 + .5f)); }
  }
  engine.K.tone = clip(potVal[0]); engine.K.life = clip(potVal[1]);
  engine.K.space = clip(potVal[2]); engine.K.vol = clip(potVal[3]);
}

// ---------------- JOYSTICK ----------------
const int DIR_MAP[8] = {chords::D_7, chords::D_ADD9, chords::D_SUS4, chords::D_SUS2, chords::D_FLIP, chords::D_6, chords::D_WIDE, chords::D_MAJ7};
const char *DIR_NAME[8] = {"7", "maj7", "add9", "6", "sus4", "sus2", "maj/min", "wide"};
float joyCx = 2048, joyCy = 2048;
void calibrateJoy() {
  long sx = 0, sy = 0;
  for (int i = 0; i < 32; i++) { sx += analogRead(JOY_X); sy += analogRead(JOY_Y); delay(2); }
  joyCx = sx / 32.f; joyCy = sy / 32.f;
}
void updateJoy() {
#if !HAVE_JOYSTICK
  joyDir = chords::NONE; return;
#endif
  float x = analogRead(JOY_X) - joyCx, y = analogRead(JOY_Y) - joyCy;
  x /= x > 0 ? (4095 - joyCx) : joyCx; y /= y > 0 ? (4095 - joyCy) : joyCy;
  if (JOY_SWAP_XY) { float t = x; x = y; y = t; }
  if (JOY_INVERT_X) x = -x;
  if (JOY_INVERT_Y) y = -y;
  int d = chords::NONE;
  if (sqrtf(x * x + y * y) > JOY_DEAD) {
    int i = (int)lroundf((atan2f(y, x) + 1.5707963f) / 0.7853982f);
    d = DIR_MAP[((i % 8) + 8) % 8];
  }
  joyDir = d;
}

// ---------------- ENKODER ----------------
volatile int encRaw = 0; volatile uint8_t encPrev = 0;
void IRAM_ATTR encISR() {
  static const int8_t T[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
  uint8_t s = (digitalRead(ENC_A) << 1) | digitalRead(ENC_B);
  encRaw += T[(encPrev << 2) | s]; encPrev = s;
}
int encUsed = 0;
void updateEncoder() {
  int steps = (encRaw - encUsed) / ENC_STEPS;
  if (!steps) return;
  encUsed += steps * ENC_STEPS;
  if (encMode == 0) {
    keyRoot = ((keyRoot + steps) % 12 + 12) % 12;
    popup("KEY", -1);
    if (curDeg >= 0) sendChordNow(curDeg, curDir);
  } else {
    strumLevel += steps * .05f; if (strumLevel < 0) strumLevel = 0; if (strumLevel > 1) strumLevel = 1;
    popup("STRUM", (int)(strumLevel * 100 + .5f));
  }
}

// ---------------- FONKSIYON TUSLARI (direnc merdiveni) ----------------
enum { FB_NONE = -1, FB_SEQ, FB_HOLD, FB_CHAR, FB_ENC };
int ladderClass(int v) {
  if (v < 600) return FB_NONE;
  if (v > 3500) return FB_SEQ;
  if (v > 2950) return FB_HOLD;
  if (v > 2350) return FB_CHAR;
  if (v > 1500) return FB_ENC;
  return FB_NONE;
}
int fbStable = FB_NONE, fbLast = FB_NONE, fbCount = 0; uint32_t fbDownT = 0; bool fbLongDone = false;
void onFnPress(int b) {
  if (b == FB_HOLD) {
    holdOn = !holdOn;
    if (holdOn && curDeg >= 0) { lastDeg = curDeg; lastDir = curDir; }
    if (!holdOn) lastDeg = -1;
    popup(holdOn ? "HOLD ON" : "HOLD OFF", -1);
  } else if (b == FB_CHAR) {
    presetIdx = (presetIdx + 1) % 4;
    Cmd c; c.type = CMD_PRESET; c.n = presetIdx; xQueueSend(cmdQ, &c, 0);
    popup(PRESETS[presetIdx].name, -1);
  } else if (b == FB_ENC) {
    encMode ^= 1;
    popup(encMode ? "STRUM" : "KEY", encMode ? (int)(strumLevel * 100 + .5f) : -1);
  } else if (b == FB_SEQ) {
    if (seqState == 0) { seqState = 1; seqN = 0; recDeg = -2; popup("REC", -1); }
    else if (seqState == 1) {
      recordEvent(-3, 0);  // son akoru kapat
      while (seqN && seq[seqN - 1].deg < 0) seqN--;
      if (seqN) { seqState = 2; seqI = 0; seqT0 = millis(); popup("PLAY", -1); }
      else { seqState = 0; popup("EMPTY", -1); }
    } else { seqState = 0; popup("STOP", -1); }
  }
}
void updateLadder() {
  int c = ladderClass(analogRead(LADDER));
  if (HAVE_ENCODER && c == FB_NONE && digitalRead(ENC_SW) == LOW) c = FB_ENC;
  if (c == fbLast) fbCount++; else { fbLast = c; fbCount = 0; }
  if (fbCount == 2 && c != fbStable) {  // 3 ardisik ayni okuma (~30 ms)
    fbStable = c;
    if (c != FB_NONE) { onFnPress(c); fbDownT = millis(); fbLongDone = false; }
  }
  // SEQ uzun basma: diziyi sil
  if (fbStable == FB_SEQ && !fbLongDone && millis() - fbDownT > 900) {
    fbLongDone = true; seqState = 0; seqN = 0; popup("CLEAR", -1);
  }
}
void seqTick() {
  if (seqState != 2 || !seqN) return;
  if (millis() - seqT0 >= seq[seqI].dur) { seqT0 = millis(); seqI = (seqI + 1) % seqN; }
}

// ---------------- STRUM (dokunmatik) ----------------
touch_sensor_handle_t tsens = NULL;
touch_channel_handle_t tch[4];
float touchBase[4]; bool touchOn[4];
bool touchBegin() {
  static touch_sensor_sample_config_t smp[1] = {TOUCH_SENSOR_V2_DEFAULT_SAMPLE_CONFIG(500, TOUCH_VOLT_LIM_L_0V5, TOUCH_VOLT_LIM_H_2V2)};
  touch_sensor_config_t sc = TOUCH_SENSOR_DEFAULT_BASIC_CONFIG(1, smp);
  esp_err_t e = touch_sensor_new_controller(&sc, &tsens);
  for (int i = 0; i < 4 && e == ESP_OK; i++) {
    touch_channel_config_t cc = {}; cc.active_thresh[0] = 2000;
    cc.charge_speed = TOUCH_CHARGE_SPEED_7; cc.init_charge_volt = TOUCH_INIT_CHARGE_VOLT_DEFAULT;
    e = touch_sensor_new_channel(tsens, TOUCH_PINS[i], &cc, &tch[i]);
  }
  touch_sensor_filter_config_t fc = TOUCH_SENSOR_DEFAULT_FILTER_CONFIG();
  if (e == ESP_OK) e = touch_sensor_config_filter(tsens, &fc);
  if (e == ESP_OK) e = touch_sensor_enable(tsens);
  if (e == ESP_OK) e = touch_sensor_start_continuous_scanning(tsens);
  delay(300);
  for (int i = 0; i < 4; i++) {
    float s = 0; for (int k = 0; k < 8; k++) { uint32_t v = 0; touch_channel_read_data(tch[i], TOUCH_CHAN_DATA_TYPE_SMOOTH, &v); s += v; delay(10); }
    touchBase[i] = s / 8; touchOn[i] = false;
  }
  return e == ESP_OK;
}
void pluckPad(int i) {
  chords::Chord ch = haveChord ? curChord : chords::build(0, keyRoot, chords::NONE);
  int base = 60 + ch.root; if (base > 66) base -= 12;
  int n = ch.n, idx = i % n, oct = i / n;
  int note = base + ch.r[idx] + 12 * oct;
  Cmd c; c.type = CMD_PLUCK; c.n = 1; c.notes[0] = note; c.amps[0] = .15f + .45f * strumLevel; c.amps[1] = -.5f + i * .33f;
  if (strumLevel > 0) xQueueSend(cmdQ, &c, 0);
}
void updateTouch() {
  for (int i = 0; i < 4; i++) {
    uint32_t v = 0; touch_channel_read_data(tch[i], TOUCH_CHAN_DATA_TYPE_SMOOTH, &v);
    float on = touchBase[i] * 1.05f + 200, off = touchBase[i] * 1.03f + 120;
    if (!touchOn[i] && v > on) { touchOn[i] = true; pluckPad(i); }
    else if (touchOn[i] && v < off) touchOn[i] = false;
    if (!touchOn[i]) touchBase[i] += (v - touchBase[i]) * .002f;  // yavas ortam takibi
  }
}

// ---------------- EGIM (MPU6050) ----------------
bool mpuOk = false;
void mpuBegin() {
  Wire.beginTransmission(0x68); mpuOk = Wire.endTransmission() == 0;
  if (!mpuOk) return;
  Wire.beginTransmission(0x68); Wire.write(0x6B); Wire.write(0); Wire.endTransmission();
}
void updateTilt() {
  if (!mpuOk) return;
  Wire.beginTransmission(0x68); Wire.write(0x3B); Wire.endTransmission(false);
  if (Wire.requestFrom(0x68, 4) != 4) return;
  int16_t ax = (Wire.read() << 8) | Wire.read(), ay = (Wire.read() << 8) | Wire.read();
  float x = ax / 16384.f, y = ay / 16384.f;
  if (TILT_SWAP_XY) { float t = x; x = y; y = t; }
  if (TILT_INVERT_X) x = -x;
  if (TILT_INVERT_Y) y = -y;
  accX += (x - accX) * .3f; accY += (y - accY) * .3f;
  auto shape = [](float d) {
    float a = fabsf(d) - TILT_DEAD; if (a < 0) return 0.f;
    a /= TILT_RANGE; if (a > 1) a = 1; return d < 0 ? -a : a;
  };
  if (curDeg >= 0) { engine.K.tx = shape(accX - tiltZeroX); engine.K.ty = shape(accY - tiltZeroY); }
  else { engine.K.tx = 0; engine.K.ty = 0; }
}

// ---------------- PIL ----------------
// Yuzde yaklasiktir: LiPo egrisinden okunur, yuk altinda biraz dusuk cikar.
float batMv = 0;          // yumusatilmis pil gerilimi (mV), 0 = okunmadi
int batPct = -1;          // ekrandaki yuzde, -1 = gosterme
bool batWarned = false;
int batteryPercent(float mv) {
  static const struct { int mv, pct; } T[] = {{3300, 0}, {3500, 5}, {3600, 10}, {3680, 20}, {3740, 30}, {3780, 40},
                                              {3820, 50}, {3870, 60}, {3930, 70}, {4000, 80}, {4080, 90}, {4170, 100}};
  const int n = sizeof(T) / sizeof(T[0]);
  if (mv <= T[0].mv) return 0;
  for (int i = 1; i < n; i++)
    if (mv < T[i].mv) return T[i - 1].pct + (int)((mv - T[i - 1].mv) * (T[i].pct - T[i - 1].pct) / (T[i].mv - T[i - 1].mv));
  return 100;
}
void updateBattery() {
  if (PIN_BAT < 0) return;
  uint32_t sum = 0;
  for (int i = 0; i < 8; i++) sum += analogReadMilliVolts(PIN_BAT);
  float mv = sum / 8.f * BAT_SCALE;
  if (mv < 2500) { batMv = 0; batPct = -1; return; }     // anahtar kapali, USB'den calisiyor
  batMv = batMv < 1 ? mv : batMv + (mv - batMv) * .1f;
  int p = batteryPercent(batMv);
  if (batPct < 0 || abs(p - batPct) >= 2) batPct = p;    // yuzde ileri geri oynamasin
  if (batPct <= 10 && !batWarned) { batWarned = true; popup("LOW BATTERY", -1); }
  if (batPct >= 20) batWarned = false;
}

// ---------------- EKRAN ----------------
const char *ROM[7] = {"I", "ii", "iii", "IV", "V", "vi", "vii"};
const int8_t NEXT[7][3] = {{3, 4, 5}, {4, 6, 3}, {5, 3, -1}, {4, 0, 1}, {0, 5, -1}, {3, 1, 4}, {0, 2, -1}};
bool oledOk = false;
void drawScreen() {
  using namespace oled;
  clear();
  char buf[24];
  // ust satir: ton + durum
  snprintf(buf, sizeof(buf), "KEY %s", chords::NN[keyRoot]); text(0, 0, buf);
  const char *st = seqState == 1 ? "REC" : seqState == 2 ? "PLAY" : "";
  int x = 128;
  if (batPct >= 0) { char b[16]; snprintf(b, sizeof(b), "%d%%", batPct); x -= textW(b); text(x, 0, b); x -= 6; }
  if (holdOn) { x -= textW("HOLD") + 1; text(x, 0, "HOLD"); x -= 6; }
  if (*st) { x -= textW(st); text(x, 0, st); }
  // orta: akor adi
  if (curDeg >= 0) {
    chords::name(curChord, buf);
    int s = strlen(buf) <= 5 ? 3 : 2;
    textC(s == 3 ? 14 : 18, buf, s);
    char sub[16]; snprintf(sub, sizeof(sub), "%s%s%s", ROM[curDeg], curDir >= 0 ? "  " : "", curDir >= 0 ? DIR_NAME[curDir] : "");
    textC(40, sub);
  } else {
    textC(22, "-", 2);
  }
  // alt: gecici bilgi ya da derece kutulari
  if (millis() < popUntil) {
    rect(0, 50, 128, 14, false);
    text(3, 54, popLabel);
    if (popValue >= 0) {
      rect(52, 54, 52, 7, false); rect(53, 55, popValue * 50 / 100, 5, true);
      snprintf(buf, sizeof(buf), "%d", popValue); textR(54, buf);
    } else if (!strcmp(popLabel, "KEY")) textR(54, chords::NN[keyRoot]);
  } else {
    int cur = curDeg;
    for (int i = 0; i < 7; i++) {
      int bx = 8 + i * 17, by = 53;
      bool sug = false;
      if (cur >= 0) for (int k = 0; k < 3; k++) if (NEXT[cur][k] == i) sug = true;
      if (i == cur) rect(bx, by, 11, 11, true);
      else if (sug) rect(bx, by, 11, 11, false);
      else rect(bx + 5, by + 5, 2, 2, true);
    }
  }
  show();
}

// ---------------- KURULUM ----------------
void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\n=== " DEVICE_NAME " / " FIRMWARE_NAME " ===");
#if USB_AUDIO
  uac.onEvent(onUsbAudio); uac.begin();
#endif
  pinMode(48, INPUT_PULLDOWN);   // karttaki RGB LED: kullanilmiyor, bosta kalip yandaki pinden (47) sinyal kapmasin
  definePresets();
  for (int k = 0; k < 7; k++) { pinMode(KEY_PINS[k], INPUT_PULLUP); keyState[k] = false; keyLowT[k] = 0; }
  analogReadResolution(12);
  if (PIN_BAT >= 0) pinMode(PIN_BAT, INPUT);   // pull-up YOK: olcumu bozar
  updateBattery();

  Wire.begin(SDA_PIN, SCL_PIN, 400000);
  oledOk = oled::begin(OLED_SH1106);
  if (oledOk) { oled::clear(); oled::textC(14, DEVICE_NAME, 3); oled::textC(46, FIRMWARE_NAME); oled::show(); for (int i = 0; i < 8; i++) oled::service(); delay(900); }
  mpuBegin();
  Serial.printf("OLED %s, MPU6050 %s\n", oledOk ? "OK" : "YOK", mpuOk ? "OK" : "YOK");

  pinMode(ENC_A, INPUT_PULLUP); pinMode(ENC_B, INPUT_PULLUP); pinMode(ENC_SW, INPUT_PULLUP);
  encPrev = (digitalRead(ENC_A) << 1) | digitalRead(ENC_B);
  if (HAVE_ENCODER) { attachInterrupt(ENC_A, encISR, CHANGE); attachInterrupt(ENC_B, encISR, CHANGE); }

  if (HAVE_STRUM) Serial.printf("Dokunma: %s\n", touchBegin() ? "OK" : "HATA");
  if (HAVE_JOYSTICK) calibrateJoy();   // acilista joystick'e dokunma
  updatePots();

  i2s.setPins(PIN_BCK, PIN_LCK, PIN_DIN);
  if (!i2s.begin(I2S_MODE_STD, SR, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO)) { Serial.println("HATA: I2S"); while (true) delay(1000); }
  engine.begin(SR);
  engine.P = PRESETS[0].p;
  cmdQ = xQueueCreate(32, sizeof(Cmd));
  xTaskCreatePinnedToCore(audioTask, "audio", 8192, nullptr, configMAX_PRIORITIES - 1, nullptr, 0);
  Serial.println("HAZIR");
}

void loop() {
  uint32_t now = millis();
  updateKeys();
  static uint32_t tAn = 0, tTilt = 0, tDraw = 0, tLog = 0, tBat = 0;
  if (now - tAn >= 10) { tAn = now; updatePots(); updateJoy(); updateLadder(); if (HAVE_STRUM) updateTouch(); }
  updateEncoder();
  seqTick();
  resolve();
  if (now - tTilt >= 20) { tTilt = now; updateTilt(); }
  if (now - tBat >= 1000) { tBat = now; updateBattery(); }
  if (oledOk) {
    if (now - tDraw >= 40) { tDraw = now; drawScreen(); }
    oled::service();
  }
  if (now - tLog >= 3000) {
    tLog = now;
    Serial.printf("CPU %%%d | key %s | preset %s | hold %d seq %d (%d) | pil %d mV | egim %+.2f %+.2f\n", (int)(cpuLoad * 100), chords::NN[keyRoot],
                  PRESETS[presetIdx].name, holdOn, seqState, seqN, (int)batMv, accX, accY);
  }
  delay(1);
}
