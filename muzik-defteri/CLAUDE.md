# Müzik defteri: çalışma notları

Drum Lab deposunun içinde ayrı bir uygulama: harmonik enstrüman çalmadan parça yazmak için beste defteri.
**Önce bu klasördeki SPEC.md'yi oku**: amaç, ilkeler, iki sürüm (Claude'daki sayfa + bu GitHub sürümü), yayın kuralı.

- Bu klasörün dışındaki hiçbir dosyaya (Drum Lab, davul-calisma) bu iş için dokunma.
- Kullanıcıya Türkçe ve kısa cevap ver (telefonda okuyor).
- Kırmızı kontrol varken yayın yok; her bulunan hata önce bir kontrole döner; zamanlama kontrolleri (D11) gevşetilmez.
- Yayın iki yere birlikte yapılır: bu depo (GitHub Pages) ve Claude'daki sayfa (slug d650f6f7-288f-4f8a-bfc2-86ca0befd964).
- Dosya ekleyip çıkarınca `node dev/sw-list.js`.
- API anahtarı hiçbir zaman depoya, teste ya da sohbete girmez; kullanıcıdan sohbette isteme. Anahtarı yalnız uygulamadaki alana kendisi yazar.
- En önemli iş söyleneni doğru algılamak (SPEC.md). `hum.js`e dokunan her işten sonra `dev/bench/` tezgâhı (README) yeniden koşar;
  ritmi tam doğru kayıt oranı düşerse yayın yok. Alper'in gönderdiği ses kayıtları depoya girmez (depo herkese açık).
