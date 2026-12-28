# LR-01: Breadboard İnşa Planı

**Strateji:** Parçaları tek tek test etmiyoruz. Doğrudan gerçek cihazı kuruyoruz, ama 4 aşamada büyüterek. Her aşama son cihazın pin haritasıyla birebir aynı, yani breadboard'da kurduğun her kablo son cihazda da aynı yere gidecek. Her aşamanın sonunda bir **GEÇTİ testi** var: geçmeden sonrakine geçme. Böylece bir şey bozulursa sorun sadece son eklediğin parçadadır.

| Aşama | Ne ekleniyor | Sonuç | Süre |
|---|---|---|---|
| 0 | Header lehimi + Arduino IDE | Kart bilgisayara bağlanıyor | 1 saat |
| 1 | ESP32 + DAC + 7 tuş | Tuşa bas, kulaklıkta akor | 1 saat |
| 2 | 4 pot + joystick | Ses rengi + akor çeşitleri | 30 dk |
| 3 | OLED, enkoder, 4 fonksiyon tuşu, strum, MPU6050 | Tam cihaz, kablolu | 1,5 saat |
| 4 | Ölçüm, kasa baskısı, güç devresi, kalıcı lehim | Bitmiş cihaz | ayrı plan |

**Tek kural:** Breadboard'dan kalıcı lehime ancak 3. aşama tamamen çalışınca geçiyoruz. (Modüllere pin header lehimlemek bu kurala dahil değil, o şimdi yapılacak.)

---

## AŞAMA 0: Hazırlık

### 0.1 Header lehimleri (şimdi yap)
Kutudan çıkan modüllerde pinler lehimsiz gelmiş olabilir. Hepsine düz erkek header lehimle, pinler **aşağı** baksın (breadboard'a girecek):
- ESP32-S3: zaten lehimli geldi ✓
- PCM5102A: kutudan çıkan 9'luk header'ı kesip 6'lık yap, **SCK BCK DIN LCK GND VIN** sırasına lehimle. 9'lu yan sıra (FLT, DEMP, XSMT, FMT, ROUT...) boş kalır: ses karttaki jaktan, ayarlar arka köprülerden.
- OLED, MPU6050 (KY-023 joystick ve KY-040 enkoder genelde lehimli gelir)

**PCM5102A arka yüz köprüleri (sessizliğin 1 numaralı sebebi):** Kartı çevir. `H1L H2L H3L H4L` yazan 4 küçük lehim adası var, her birinin ortası ile `L` veya `H` tarafı arasında köprü olmalı:
- **1 → L**, **2 → L**, **3 → H**, **4 → L**

Köprüler boşsa bir damla lehimle ortayı ilgili tarafa bağla. Ön yüzde `SCK` yanında da bir köprü varsa kapalı olsun (SCK'yi GND'ye bağlar). Köprü yoksa 1. aşamada SCK pinini kabloyla GND'ye bağlayacağız.

### 0.2 Breadboard düzeni
ESP32-S3 kartı geniş: tek bir breadboard'a takınca bir tarafta hiç boş delik kalmaz. Çözüm: **iki breadboard'u yan yana birleştir** (birinin kenarındaki +/- rayını söküp ikisini birbirine geçir), ESP32'yi tam aradaki birleşimin üstüne tak. Böylece her iki taraftaki pinlerin yanında boş delik kalır. Tek breadboard'un varsa ikincisi ~50 TL, alman çok işini kolaylaştırır.

Raylar (tüm aşamalar için):
- **Mavi (–) ray = GND** → ESP32'nin `GND` pinine
- **Kırmızı (+) ray = 3V3** → ESP32'nin `3V3` pinine (2. aşamadan itibaren gerekli)

Kablo renk önerisi: siyah = GND, kırmızı = 3V3, turuncu = 5V, diğer renkler sinyal.

### 0.3 Arduino IDE kurulumu (Mac)
1. **Arduino IDE 2** indir ve kur: arduino.cc/en/software
2. `Arduino IDE > Settings` → **Additional boards manager URLs** kutusuna yapıştır:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Soldaki **Boards Manager** (ikinci simge) → `esp32` ara → **"esp32 by Espressif Systems"** → Install. (Kod **4.0.0** sürümüyle derlenip test edildi.)
4. `File > Open` → `firmware/chord/chord.ino`, sonra dosyanın başındaki `LR01_SOLDERED` değerini `0` yap (breadboard pinleri)
5. **Tools** menüsü ayarları (N16R8 için önemli):

| Ayar | Değer |
|---|---|
| Board | **ESP32S3 Dev Module** |
| USB CDC On Boot | **Enabled** |
| CPU Frequency | 240MHz (WiFi) |
| Flash Size | **16MB (128Mb)** |
| Partition Scheme | **16M Flash (3MB APP/9.9MB FATFS)** |
| PSRAM | **OPI PSRAM** |
| Upload Mode | UART0 / Hardware CDC |
| USB Mode | Hardware CDC and JTAG |

6. Kartta iki USB-C var. **"USB"** yazanı kullan (diğeri "COM/UART"). Bağla, `Tools > Port` menüsünden `/dev/cu.usbmodem...` seç.
7. **Upload** (sağ ok). Yükleme bağlanamıyorsa: kartta **BOOT**'a basılı tut, **RST**'ye bas bırak, BOOT'u bırak, tekrar Upload. Yükleme bitince RST'ye bir kez bas.
8. **Serial Monitor** (sağ üst büyüteç) → hız **115200**.

**AŞAMA 0 GEÇTİ:** Yükleme "Done uploading" diyor, Serial Monitor'da `=== LR-01 / CHORD ===` yazıyor. (Henüz DAC bağlı olmasa da bu çalışır.)

---

## AŞAMA 1: Ses + 7 tuş

> Kabloları **USB çıkarılmışken** tak. Her aşamada aynı kural.

### Bağlantılar

**PCM5102A DAC** (karttaki yazılara göre bağla, sıra kartına göre değişebilir)

| DAC pini | Nereye |
|---|---|
| VIN | ESP32 **3V3** pini (bu kartta 5V pini USB'den beslenmiyor, "IN-OUT" köprüsü açık; 3V3 ile test edildi, çalışıyor) |
| GND | GND rayı |
| BCK | ESP32 **GPIO 41** |
| LCK (LRCK) | ESP32 **GPIO 42** |
| DIN | ESP32 **GPIO 47** |
| SCK | ön SCK köprüsünü lehimlediysen boş; lehimlemediysen GND rayı |
| 9'lu yan sıra (FLT, DEMP, XSMT, FMT, 3V3, GND, ROUT, GND, LROUT) | **boş bırak** (arka köprüler bu işi yapıyor) |

**7 akor tuşu** (12x12 tact switch, 4 bacaklı)
- Tuşu breadboard'un ortasındaki oluğun üstüne tak.
- Kural: **çapraz iki bacağı kullan** (biri sol üst, diğeri sağ alt). Çapraz bacaklar her zaman "basınca bağlanan" çifttir, yön karıştırma derdi yok.
- Bir çapraz bacak → GND rayı, diğeri → ESP32 pini. Direnç gerekmez (kod içerdeki pull-up'ı açıyor).

| Tuş | Akor (C majörde) | ESP32 pini |
|---|---|---|
| 1 | I (C) | GPIO 12 |
| 2 | ii (Dm) | GPIO 13 |
| 3 | iii (Em) | GPIO 14 |
| 4 | IV (F) | GPIO 15 |
| 5 | V (G) | GPIO 16 |
| 6 | vi (Am) | GPIO 17 |
| 7 | vii° (Bdim) | GPIO 18 |

Kulaklığı DAC'ın üstündeki 3,5 mm jaka tak. **Sesi düşük başlat** (kulaklığı kulağına takmadan önce dinle).

### AŞAMA 1 GEÇTİ testi
1. USB'yi tak: açılışta **2 saniye C akoru** duyulur. (Bu, DAC kablolamasının doğru olduğunu kanıtlar.)
2. Her tuşa sırayla bas: Serial Monitor'da `Tus 3 basildi` / `Akor: E (derece 3)` yazar, kulaklıkta akor çalar, bırakınca yavaşça söner.
3. İki tuşa birden bas: son basılan çalar; onu bırakınca ilkine döner.
4. Serial'deki `CPU (ses): %..` değerini not et (%80 altı olmalı).

| Belirti | Sebep / çözüm |
|---|---|
| Hiç ses yok, Serial çalışıyor | Arka köprüler (3 → H!), XSMT, SCK; BCK/LCK/DIN yer değiştirmiş mi |
| Çok yüksek cızırtı / patlama | LCK ile BCK ters; GND ortak değil |
| Sadece bir kulakta ses | Jak tam oturmamış |
| Bir tuş çalışmıyor | Çapraz bacak yerine aynı taraftaki bacaklar kullanılmış; pin numarası |
| Hışırtı + kesik kesik ses | CPU çok yüksek (%80 üstü) |
| Port görünmüyor | Diğer USB-C'yi dene; veri taşıyan kablo kullan |

---

## AŞAMA 2: Potlar + joystick

**Kod:** Bu aşamanın kodunu 1. aşama geçince yazacağım (sadece eklemeler; motor aynı kalıyor).

**4 pot** (10K, 3 bacak). Ön yüz sana bakarken: **sol bacak → GND**, **orta → sinyal**, **sağ → 3V3**.

| Pot | Görevi | Orta bacak → |
|---|---|---|
| TONE | parlaklık | GPIO 3 |
| LIFE | canlılık/süsleme | GPIO 7 |
| ROOM | reverb | GPIO 8 |
| VOL | ses seviyesi | GPIO 9 |

**Joystick KY-023**

| KY-023 pini | Nereye |
|---|---|
| GND | GND rayı |
| +5V | **3V3 rayı** (5V değil! ESP32 pinleri 3,3 V kaldırır) |
| VRx | GPIO 10 |
| VRy | GPIO 6 |
| SW | boş bırak |

**AŞAMA 2 GEÇTİ:** Serial'de her potun değeri uçtan uca düzgün değişir (0 ile 4095 arası, zıplama yok). Akor çalarken potlar sesi duyulur biçimde değiştirir. Joystick 8 yöne itilince akor rengi değişir (7, maj7, add9, sus...), bırakınca düz akora döner.

---

## AŞAMA 3: Ekran, enkoder, fonksiyon tuşları, strum, ivmeölçer

**OLED + MPU6050** aynı iki kabloyu paylaşır (I2C):

| Pin | OLED | MPU6050 |
|---|---|---|
| VCC | 3V3 | 3V3 |
| GND | GND | GND |
| SCL | GPIO 40 | GPIO 40 |
| SDA | GPIO 39 | GPIO 39 |
| AD0 | yok | GND |

**Enkoder KY-040:** `CLK → GPIO 21`, `DT → GPIO 38`, `+ → 3V3`, `GND → GND`, `SW` boş.

**4 fonksiyon tuşu tek pinde (direnç merdiveni, GPIO 11):** Her tuşun bir çapraz bacağı **3V3**'e, diğer bacağı kendi direnci üzerinden **GPIO 11**'e:

| Tuş | Direnç (3V3 tarafı tuş, diğer uç GPIO 11) |
|---|---|
| SEQ | 1K |
| HOLD | 2.2K |
| CHAR | 4.7K |
| ENK-BAS | 10K |

Not: KY-040 modülünde enkoderin basma anahtarı GND'ye bağlı, merdivene uymuyor. Breadboard'da enkoderin `SW` pinini boş bırak, onun yerine **4. bir tact tuşu** tak (yukarıdaki ENK-BAS). Son cihazda enkoder kontrol kartına sökülüp takılacağı için orada gerçek basma anahtarı bu yere gelecek.

Ayrıca **GPIO 11 → 10K → GND** (aşağı çekme direnci, bu olmadan tuşlar okunmaz).

**Strum şeridi (test için):** Bir karton üstüne 4 şerit **alüminyum folyo** (bakır bant gelince o) yapıştır, her birini birer kabloyla bağla: `GPIO 1, 2, 4, 5`. Parmakla dokunmak yeterli, GND gerekmez.

**AŞAMA 3 GEÇTİ:** Ekranda akor adı görünür (ekran SH1106 çıkarsa kod ikisini de destekleyecek). Enkoder çevrilince ton değişir. 4 fonksiyon tuşu Serial'de ayrı ayrı tanınır. Folyo şeritlerde parmak kaydırınca arp/strum notaları çalar. Cihazı eğince vibrato (sağ/sol) ve parlaklık (ileri/geri) değişir.

---

