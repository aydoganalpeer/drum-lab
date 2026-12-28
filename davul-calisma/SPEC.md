# Davul çalışma: SPEC

Alper'in kendi pratik uygulaması (claude.ai artifact'i ve bu klasördeki telefon uygulaması). Bu dosya
uygulamanın değişmez kurallarını ve onları ölçen testleri tanımlar. Yeni bir özellik bu kuralları bozuyorsa yayınlanmaz.

İstek (Alper, 20 Aralık 2026): "Uygulama kasıyor, bunun olmaması lazım."

## Kural 1: akıcılık her şeyden önce

Çalarken görüntü takılmaz, ses kaybolmaz ya da gecikmez, ekranlar arası geçiş beklemez. Bu, her cihazda ve her
özellikten önce gelir. "Akıyor" demek için test sonucunun aşağıdaki sınırların içinde olması gerekir.

**Ölçüm ortamı:** `tests/test_perf.py`. Chromium'da işlemci 4 kat yavaşlatılır (eski bir telefona yakın). İki ekran
denenir: Mac 1440×800 (2x) ve telefon 390×844 (3x). Çalınan parça 66 ölçülük en uzun transkripsiyondur (`bs_blove`).

| # | Değişmez | Sınır (4x yavaş işlemci) | Şu an |
|---|---|---|---|
| 1 | Çalarken kare süresi (nota ve form) | p95 en çok 20 ms, en uzun 50 ms (üç kare; ölçüm payı 0,5 ms) | p95 16,8 ms, en uzun 16,8 ms (form 49,9-50,1 ms) |
| 2 | Çalarken ana iş parçacığında uzun görev | 50 ms'yi aşan yok | yok |
| 3 | Ses zamanlaması: her vuruş ve klik önceden planlanır | en az 4 ms önce; geç ya da atlanan vuruş 0 | en az 114 ms önce, geç 0 |
| 4 | Çalarken zoom ya da pencere/telefon döndürme | geç vuruş 0, en uzun görev 120 ms | geç 0, en uzun 76 ms |
| 5 | Nota açma (66 ölçü), seans blok geçişi | en uzun görev 120 ms | 56 ms, 55 ms |
| 6 | Açılış | en uzun görev 200 ms | 79 ms |
| 7 | Senkron: planlanan vuruş ile notadaki yeri | en çok 2 ms sapma | 0,05 ms |

İlk ölçümde (bu düzeltmeden önce) telefonda her kare 260 ms sürüyordu (saniyede 4 kare). Çalarken notalar geç kalıyordu.
Zoom yapınca ya da telefonu döndürünce 530 ms takılıyordu, uzun bir transkripsiyonu açmak 460 ms sürüyordu.

## Nasıl sağlanıyor (kod kuralları)

1. **Nota satır satır ayrı SVG.** Tek dev SVG yasak: herhangi bir değişiklikte tarayıcı bütün notayı yeniden
   katmanlıyordu (telefonda kare başına 240 ms). Satırlar `.sl` kutularında, ekran dışındakiler çizilmez
   (`content-visibility: auto`).
2. **Uzun nota parça parça çizilir.** `renderSoloNota` satırları 10-14 ms'lik adımlarla çizer. Önce görünen ya da
   o an çalınan satırı çizer. Yeni çizim başlarsa eskisi bırakılır (`oGen`).
3. **Kare döngüsünde sadece değişen yazılır.** `sRaf` konum yazısını, ölçü vurgusunu ve işaretli notayı yalnızca
   değiştiklerinde günceller. Her karede `querySelectorAll` ya da aynı `textContent` yazımı yok.
4. **Ağır işten önce ses önceden planlanır.** Zamanlayıcı her 25 ms'de 150 ms ileriye bakar (`SP.look`). Çalarken
   nota yeniden çizilecekse (zoom, döndürme, nota değişimi) önce 1,2 s ileriye planlanır (`sFeed`). Durdurunca
   önceden planlanmış vuruşlar 15 ms içinde susturulur (`sStop`).
5. **Gizli görünüm çizilmez.** Kapalı Nota sayfası ve kaldırılmış Egzersiz görünümü çizilmez. Nota sayfası
   açılınca çizilir.
6. **Senkron motoruna dokunan her iş:** bütün testler, `test_perf` dahil.
7. **CD'li chart'lar (25 Aralık 2026).** Çalışmada `cd` varsa (ölçü başı çapaları + "With drums" / "No drums" parçaları) kaydın
   zamanlaması yalnızca o CD parçası cihazda yüklüyken kullanılır (`alSrc`). Parça yoksa chart kendi sabit temposunda çalar.
   Çapalar kayıttan ölçülür, dinlemeden: kaba ızgara (`scripts/cd_fit.py`), sonra her vuruş kayıttaki zil atağına oturtulur
   (`scripts/cd_refine.py`; fill, solo ve break'lerde grup vuruşları ya da elle sabitleme). CD sesi sitede ve pakette yoktur:
   Alper kendi cihazından yükler.
   **CD müziği (25 Aralık, öğleden sonra).** Kullanıcı kendi CD zip'ini cihazında bir kez seçer (`cdLoad` → `cdImport`): uygulama zip'in
   dizinini okur, çalışmaların istediği parçaları (`cd.d.f`, `cd.n.f` = set/cd/parça) çıkarır ve IndexedDB'de `cdz:`+f altında saklar;
   hiçbir şey yüklenmez (upload yok). Seçim üç durumlu: **With drums / No drums / Off** (`sst.tk[id]` = d, n, x). Off'ta kayıt yoktur,
   chart sabit tempoda çalar. Elle seçilen tek dosya (`trk:`+tid) CD deposundan önce gelir; kaldırılınca yuva CD parçasına döner.
   "App drums" kaydırıcısı nota sesidir (`sst.vN`, `SP.gN`); Sound'daki kaydırıcıyla birlikte hareket eder, müziğe dokunmaz.
8. **3/4 (25 Aralık 2026).** `/` ölçüleri o anki ölçü birimini izler (`{3/4} /14` = 14 ölçü 3/4). Time katmanı (`os:'sw'`) 3/4'te
   caz vals çalar: ride 1, 2, 2-a, 3 ve hi-hat 2'de (ride kalıbı CD'den ölçüldü). 4/4 davranışı aynı.

## Testler

| Test | Ne ölçer |
|---|---|
| `test_perf.py` | Kural 1 tablosu (açılış, nota açma, çalma, çalarken zoom ve döndürme, seans, form) |
| `test_sync.py` | Kayıtla hizalı çalma, döngü, hız |
| `test_items.py` | Her parçanın çizimi, vuruş zamanları (sapma 2 ms altında) |
| `test_marks.py`, `test_midtom.py`, `test_meter.py` | Özel işaretler, tomlar, ölçü değişimi |
| `test_drill.py`, `test_ost.py`, `test_kit.py` | Drill, ostinato, davul sesleri |
| `test_calis.py` | Çalış seansı, odak modu, ilerleme, günlük |
| `test_zoom.py`, `test_loop.py` | Nota boyutu, döngü dokunuşları |
| `test_q6.py`, `test_rm.py`, `test_gh.py` | Form yolları, yol haritası, telefon uygulaması (paket, çevrimdışı) |
| `test_cd.py` | CD'li chart: parça yuvaları ve Off, parça yokken sabit tempo, parça yüklüyken ızgara = çapalar, kayıtla çalarken doğru ölçü, Shift / Reset |
| `test_cdzip.py` | CD zip'i bir kez seçilince her chart'ın iki parçası cihazda (bayt bayt aynı), sıkıştırmasız zip ve başka adlar, bozuk / ilgisiz zip, App drums kaydırıcısı, elle seçilen dosyanın önceliği, Library'den kaldırma |
| `test_stems.py` | Bütün sayfalarda kirişli her notanın sapı kirişe değer (ride, trampet ve bas davul aynı kirişteyken de) |
| `test_lang.py` | Arayüzde ve içerikte Türkçe kalmadığı (uygulama İngilizce) |

Bilinen boşluk: iPhone'daki Safari (WebKit) bu ortamda test edilemiyor. iPhone'da görülen her takılma
ölçülüp bir teste dönüştürülür.

## Yeni özellik akışı

1. Özelliğin Kural 1 tablosunu etkileyip etkilemediğini bu dosyaya yaz.
2. Özellik için test ekle; görsel bir değişiklikse telefon ve Mac boyutunda ekran görüntüsüyle bak.
3. Bütün testler yeşil (kırmızı varsa yayın yok).
4. Yayın: artifact (`index_pub.html`), GitHub (`build_gh.py`, rebase, push), içerik paketi değiştiyse Alper'e gönder.

## İçerik kuralları

- Başkalarının transkripsiyonları ve kitap içerikleri GitHub'a girmez; sadece Alper'e gönderilen pakettedir
  (`davul-calisma-icerik.json`). Kitap etütleri (Melodic Systems etütleri, koordinasyon sayfaları, Wilcoxon) artifact'e de girmez.
- Nota okunurken ride ile hi-hat karıştırılmaz: kaynakta ride olan yer ride yazılır.
- Mesaj ya da e-posta gönderilmeden önce Alper'e sorulur.
