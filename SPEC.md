# Drum Lab: spec

Alper onayladı: 14 Aralık 2026. Okunabilir hali (yorumlar, sorular): https://claude.ai/artifact/TSQe42uuFZv2oSUtoAvDpe

## Kural 1 (Alper, 16 Aralık 2026)

> "Uygulamanın en önemli konusu senkronize olayların çok tıkır tıkır çalışıyor olması lazım. Ve glitch'ler olmamalı. Yani çok
> akıyor olması lazım uygulamanın. Bunları olduğundan emin olmamız lazım. Çalıştığından gerçekten. Her zaman."

Yani: ses hiç kaybolmaz, hiç geç kalmaz, şarkıyla tıkır tıkır senkron, ekran hiç takılmaz. Her cihazda, her sayfada, her zaman.
Hiçbir özellik (3B davulcu, animasyon, yeni görünüm) bundan önce gelmez: bir özellik bunu bozuyorsa yayınlanmaz ya da kapatılır.
"Çalışıyor" demek testlerin bunu ölçmesi demek; ölçülmeyen şey için "çalışıyor" denmez. Telefonda görülen her takılma bir teste döner.

Drum Lab'in temeli zamanlama. Aşağıdaki değişmezler her yeni özellikten önce gelir. Bir özellik bunlardan birini bozuyorsa
özellik bekler. Bir değişmezi değiştirmek Alper'in kararıdır.

## Değişmezler

| # | Değişmez | Ölçüt | Test |
| --- | --- | --- | --- |
| 1 | Ses zamanında çalar | Uygulamanın davul sesi ve tıkı hiç geç kalmaz (geç ses 0) | `test_play`: en ağır şarkılar, 6 kat yavaş işlemci |
| 2 | Senkron | Nota ışığı ve davul sesi şarkının sesiyle ±20 ms; her harita sesten ölçülür, ölçü başına ortanca ≤10 ms, en kötü ≤30 ms | `test_sync` (sayım, sahte YouTube); harita ölçümü bilgisayardaki Claude uygulamasıyla |
| 3 | Kasma yok | Çalarken hiçbir kare 100 ms'den uzun değil (6 kat yavaş işlemcide), bölüm geçişleri dahil | `test_play` |
| 4 | Nota ile ses aynı | Çalınan vuruşlar exercises.json'da yazılanla bire bir | `test_play` ("Sadece davul") |
| 5 | Başlama ve devam | Sayım doğru, ilk vuruş zamanında; durdurup devam edince aynı yerden, sayımsız | `test_sync` |
| 6 | İçerik motoru bozmaz | Şarkı/egzersiz eklemek sadece veriye dokunur; bağlantılar, haritalar, nota yazımı tutarlı | `test_data` |
| 7 | Ses kaybolmaz | Planlanan her ses duyulur: yüklenemeyen ses dosyası yeniden denenir, çalma sesler hazır olmadan başlamaz; çalarken ses sistemi durursa (iPhone: arama, kilit, başka uygulama) kendiliğinden ya da ilk dokunuşta geri gelir; şarkıyla çalarken atlanan vuruş 0 | `test_glitch`, `test_audio` |
| 8 | Çizim sesi bozmaz | 3B davulcu ve bütün çizimler ne kadar yavaş olursa olsun ses zamanında: 3B açık, 4 kat yavaş işlemci, sayfa açılır açılmaz çalınca da geç ses 0; araya giren uzun donmalarda (300 ms'ye kadar) da geç ya da kayıp ses 0 | `test_glitch` |
| 9 | Teşhis | Her çalma kendi kaydını tutar (geç ses, kayıp ses, en uzun donma, ses kesintisi, yüklenemeyen ses); Alper telefonda görür ve ekran görüntüsüyle gönderir | `test_glitch` |

Ekranda istenmeden bir şey değişmez: `test_shots` 14 temel sayfayı onaylı resimlerle karşılaştırır.

**Bilinen sınır:** davulun şarkıyla hemen başladığı şarkılarda (Billie Jean, Clint Eastwood) sayım bizim saatimizle çalar;
sayımın son vuruşu ile şarkının ilk vuruşu arasını YouTube'un başlama gecikmesi belirler. Gecikme cihazda öğrenilir: 14 Aralık'tan
beri zamanlayıcının kendi kaymasından ayrı ölçülüyor ve iki denemede doğru değere iniyor (sahte oynatıcıda 180 ms'ye karşı
181-186 ms; test ±15 ms'ye bakar). İkinci denemede sayım hatası WebKit'te (iPhone motoru) −7…+13 ms; bu bilgisayardaki Chromium'da
+16…+60 ms çıkıyor (Chromium'un sanal ses saatinin etkisi olabilir). Test sayım hatası için şimdilik 70 ms'ye bakar; gerçek değer
iPhone kaydıyla doğrulanacak. Şarkı bir kez başladıktan sonra davul ve ışık video saatini izler (değişmez 2 orada geçerli).

**Cihaz gecikmesi:** haritalar sesten ölçülür; geriye kalan fark cihazın kendi gecikmesidir ve "Senkron ±" (`syncDev`) ile
ayarlanır. iPhone ve iPad'de varsayılan +0,05 s (14 Aralık: Alper'in iPhone'u, kablolu kulaklık, uygulamanın davulu şarkınınkinden
48-55 ms geç, 6 dakika sabit; Alper onayladı). Elle ayarlanmış değer korunur. Başka bir iPhone kaydıyla doğrulanacak.

## Testler

```
python3 tests/run.py                  # hepsi, Chromium ve WebKit (Safari, iPhone), yaklaşık 7 dakika: motor değişince şart
python3 tests/run.py --quick          # veri, resimler, şarkı etiketleri, günlük drill, Moeller figürü, oturuş dersi, iki çalma: sadece içerik (şarkı, metin) değiştiyse
# test_glitch (değişmez 7-9) tam çalıştırmada: 3B + yavaş işlemci, açılır açılmaz çalma, 280 ms ve 1,2 s donmalar, gelmeyen ses dosyası, duran ses sistemi
python3 tests/run.py --approve-shots  # istenen bir görünüm değişikliğinden sonra yeni resimler onaylı olur
```

WebKit'te kare süreleri sadece bilgi olarak yazılır: buradaki WebKit yazılımla çizer, iPhone'dan çok yavaştır; iPhone'un kendi
kare süreleri ekran kayıtlarından ölçülür. Biri kırmızıysa yayın yok. Her yayında Alper'e sonucu tek satırla bildir. Testlerin ne ölçtüğü her test dosyasının başında yazılı.

## Motorun kuralları (değişmezleri koruyanlar)

- **Çalarken çizim yok.** Şarkı bölümleri boş anlarda, satır satır önceden çizilir (`bgStep`, `drawLineG` her satırdan sonra
  durur). Çalarken sadece sıradaki iki bölüm hazırlanır. Sıradaki bölümün ilk satırı (`peek`) çalarken o anda çizilmez.
- **Bölüm sahneye gelince satırları kare kare açılır** (`showLine`: ilk 3 satır hemen, gerisi `.later` ile birer karede).
- **Sesler en az 0,5 s önceden hazırlanır** (`LOOK`; 3B davulcu çizilirken 0,6 s); son zamanlarda görülen en uzun takılmanın iki
  katına kadar (en çok 1 s) büyür. Her cihaz kendi takılmalarını hatırlar: son 10 çalmasındaki (sayfa öndeyken) en uzun takılmanın
  1,4 katıyla başlar, en çok 1 s (`lkFloor`; 19 Aralık: Alper'in Mac'inde sakin çalmada tek 444 ms takılma, taban 0,35 s iken geç ses). Çalan her zamanlayıcı kendi zamanlayıcısından, ekran karelerinden ve her ağır çizimden (3B) hemen önce beslenir
  (`feedAll`); şarkıyla çalarken de (sadece ekran karesine bağlı değil).
- **Ağır hazırlık çalarken yapılmaz:** 3B davulcunun modeli ve gölgelendiricileri sadece hiçbir şey çalmazken, küçük adımlarla
  kurulur; o zamana kadar figür 2B. Sesler sayfa açılınca yüklenir; gelmeyen dosya yeniden istenir.
- **Her çalma kaydını tutar** (`#teshis`): geç ses, kayıp ses, en uzun takılma, ses sisteminin durması, gelmeyen dosya, senkron
  ayarı, hız; en uzun karede ne çalıştığı (Chrome/Edge/Brave: fonksiyon, dosya, yer; ya da ekran çizimi) ve sayfanın arkada olup olmadığı. Takılma olan çalmadan sonra çaların altında kısa bir uyarı çıkar.
- **Bütün sesler tek bir yoldan geçer** (`bus()`); durdurmak ya da başka bölüme atlamak önceden hazırlanmış sesleri keser
  (`cutBus`). Müziğin doğal sonu kesmez.
- **Ses seviyeleri (19 Aralık):** yolun altında davul (`bus('d')`, alkış dahil) ve metronom (`bus('c')`, tık ve sesli sayım) için
  ayrı kanal; kaydırıcı değişince kanal hemen izler (hazırlanmış sesler dahil). Zamanlama değişmez: davul 0'dayken de vuruşlar
  planlanır. Müzik YouTube'un kendi sesi (`setVolume`); iPhone/iPad'de sayfa bunu ayarlayamaz: orada müzik kaydırıcısı davulu ve
  metronomu müziğin üstüne çıkarır (en çok ×2,5), 0'da müzik susar. Test: `test_volume`.
- **Ses hiç taşmaz:** limiter'dan sonra yumuşak kırpıcı (`outChain`); en yüksek ayarlarda bile tepe 0,95.
- **Şarkı gerçekten çalmadan davul yok (20 Aralık, reklamlar):** oynatıcı "çalıyor" demeli, bu video olmalı (reklam başka, daha
  kısa bir video) ve şarkının saati ilerlemeli (`track`, `Y.cont`); o zamana kadar hiçbir şey planlanmaz, ışık bekler. Davulla
  başlayan şarkıda (sayım bizim saatimizde) şarkı sayım bitmeden bir kez çalmış görülmeli ve istenince başlamalı; olmazsa her şey
  durur (`adHold`) ve şarkının kendisi çalınca sayımla baştan başlar (`afterAd`). Test: `test_ads`.
- **Şarkıyla Çal hiç kaybolmaz:** YouTube ya da sesler hazır değilse düğme "yükleniyor" gösterir, hazır olunca başlar (`songGo`).
- **Tekrar edilen aralığın sonundan sonrası planlanmaz** (`schedY` içinde `cap`).
- **Boş sayım etiketi yapılmaz** (ince ızgarada ölçü başına 96 boş etiket sayfayı yavaşlatıyordu).
- **Motor ayrı dosyaya ayrılmadı (14 Aralık kararı):** kod tek `{ }` bloğunda, 210 ortak ad paylaşıyor. Ayırmak ya hepsini global
  yapmak ya da modüle çevirmek demek; ayrıca telefonun önbelleğinde yeni sayfa ile eski motor dosyası buluşabilir (GitHub Pages
  10 dakika tutuyor, PWA). Motoru artık testler koruyor; risk faydadan büyük. Kod büyürse yeniden düşünülür.
- Testler için kancalar: `window.__dlHit(k, v, t)` her planlanan davul vuruşunda, `window.__dlAnim(vuruş, uçR, uçL)` Moeller figürünün
  her çizilen karesinde (spec 5), `window.__dlLes(adım, st, model, KIT)` oturuş dersinin her çiziminde (spec 6) çağrılır; `window.__dlStill` derslerin
  hareketli çizimlerini ilk karede tutar, `window.__dl2D` 3B davulcuyu kapatır (ekran görüntüsü testi); `window.__dlHum(vuruş, uyum)`
  3B davulcunun her karesinde bileğin hedefe ve bagetin ele uzaklığını verir. Uygulama kodu tek bir `{ }`
  bloğunun içinde; testler iç değişkenlere ulaşamaz, kancayı kullanır.

## Yeni özellik akışı

1. **İstek:** Alper ne, neden, kimin için (minik, çocuk, yetişkin) olduğunu söyler.
2. **Spec:** yarım sayfa: ne yapacak, ne yapmayacak, "tamam" ne demek, hangi değişmeze dokunuyor.
3. **Onay:** Alper okur, düzeltir ya da onaylar.
4. **Test önce:** "tamam" kriterleri otomatik teste döner.
5. **Kod:** motora dokunuyorsa başlamadan Alper'e söylenir.
6. **Yayın:** bütün testler yeşilse.
7. **Deneme:** Alper telefonda dener; düzeltmeler spec'e işlenir.

Küçük işler (yazı düzeltme, bir şarkının notası) spec istemez.

**Yeni şarkı kontrol listesi:** resmi albüm sesi; sesten ölçülmüş harita ve ölçüm kaydı (ortanca, en kötü, yöntem; ölçülemediyse
"ölçülmedi" diye yaz); notanın çalma sırası; bölüm adları; `levels6.py`; `easier.py` (gerekirse `HAND`); `tests/run.py --quick`.

## Alper ile çalışma

- Bir oturum, bir konu. Birden çok istek sıraya konur; her biri ayrı test ve yayın.
- Hata bildirimi: cihaz ve tarayıcı, kulaklık (Bluetooth mu), şarkı, bölüm, ölçü, ne oldu. Sesli ekran kaydı en iyisi.
- Büyük fikirde ilk cevap kod değil, spec.
- Bir istek bir değişmezi bozacaksa söylenir ve başka yol önerilir.
- İki haftada bir bakım turu: yeni özellik yok, sadece hız, test, temizlik.
