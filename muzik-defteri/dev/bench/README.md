# Mırıldanma deney tezgâhı

Söyleneni doğru algılama (spec: en önemli iş) burada ölçülür. Ses dosyaları depoda durmaz; `gen.py` üretir.

- `gen.py [tohum]`: bilinen ritim ve notalarla söylenmiş 187 kayıt üretir (MBROLA: gerçek ses kayıtlarından çift-ses birleştirme;
  `apt-get install mbrola mbrola-us1 mbrola-us2`). Heceler: da, ta, du, daba, la, na, nani, kapalı ağız (mm), tek nefes (aa).
  Koşullar: hoparlör (tık kayda sızar), kulaklık (sızmaz), eski akış (tık yalnız sayarken, tempo kayar).
  İnsan payı: nota başına 10-22 ms oynama, sabit erken/geç, akort kayması, alttan girme, vibrato, gürültü.
- `eval.js new|old --grid=auto|default --cond=hoparlor,kulaklik [--cal=0.012] [--site=<eski kod>] --json=dosya`: ölçer.
- `agg.js cond,style,mel dosya...`: özet. "tam" = ritmi bütünüyle doğru yazılan kayıt oranı.

Eşikler tohum 7 ile ayarlandı; rapor edilen sonuç ayarda kullanılmayan tohum 11'dir (`sonuc.json`).
Sentetik ses gerçek sesin yerini tutmaz: gerçek kayıt geldikçe (uygulamada "kaydı indir, Claude'a gönder") buraya eklenir.
