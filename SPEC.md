# Drum Lab: spec

Alper onayladı: 14 Aralık 2026. Okunabilir hali (yorumlar, sorular): https://claude.ai/artifact/TSQe42uuFZv2oSUtoAvDpe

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
python3 tests/run.py --approve-shots  # istenen bir görünüm değişikliğinden sonra yeni resimler onaylı olur
```

WebKit'te kare süreleri sadece bilgi olarak yazılır: buradaki WebKit yazılımla çizer, iPhone'dan çok yavaştır; iPhone'un kendi
kare süreleri ekran kayıtlarından ölçülür. Biri kırmızıysa yayın yok. Her yayında Alper'e sonucu tek satırla bildir. Testlerin ne ölçtüğü her test dosyasının başında yazılı.

## Motorun kuralları (değişmezleri koruyanlar)

- **Çalarken çizim yok.** Şarkı bölümleri boş anlarda, satır satır önceden çizilir (`bgStep`, `drawLineG` her satırdan sonra
  durur). Çalarken sadece sıradaki iki bölüm hazırlanır. Sıradaki bölümün ilk satırı (`peek`) çalarken o anda çizilmez.
- **Bölüm sahneye gelince satırları kare kare açılır** (`showLine`: ilk 3 satır hemen, gerisi `.later` ile birer karede).
- **Sesler 0,3 s önceden hazırlanır** (`LOOK`); bir donma bu kadar sürmedikçe ses geç kalmaz.
- **Bütün sesler tek bir yoldan geçer** (`bus()`); durdurmak ya da başka bölüme atlamak önceden hazırlanmış sesleri keser
  (`cutBus`). Müziğin doğal sonu kesmez.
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
