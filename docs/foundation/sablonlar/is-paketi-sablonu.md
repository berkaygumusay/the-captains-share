# İş paketi şablonu

**Ne işe yarar:** Bir ajanın veya bir kişinin tek bir paketi, soru sormadan başlayıp bitirebilmesi için aldığı metin.
**Kural:** Bir paket, bir oturum, bir PR. Başlık, bağımlılık ve ölçütler `docs/foundation/gelistirme-paketleri.csv` dosyasından **aynen** kopyalanır; burada değiştirilmez. Ölçüt yanlışsa önce CSV düzeltilir.

Aşağıdaki çizgiden sonrası kopyalanır ve köşeli parantezler doldurulur. Doldurulmamış parantez kalan paket verilmez.

---

## [M1-00] [Paketin adı]

**Boy:** [S, M veya L] · **Aşama:** [M1] · **Bağımlılık:** [kimlikler; hepsi `main`'de mi: evet]

### Amaç

[Bir veya iki cümle. Bittiğinde ne mümkün olacak?]

### Önce oku

1. `docs/foundation/00-omurga.md`, Bölüm 1 ve 2. Bağlayıcıdır.
2. [CSV'deki `source_docs` alanı, bölüm numarasıyla]
3. [Örnek alınacak var olan dosya, varsa]

### Yalnızca bu dosyalara yaz

- [yol]
- [yol]

Başka bir dosyada hata görürsen düzeltme; teslim notunda "Başka yerde gördüğüm" başlığına yaz.

### Kabul ölçütleri

[CSV'deki `acceptance_criteria` alanı, numarasıyla ve aynen]

Her ölçütün yanında onu gösteren komut bulunur:

| # | Komut veya bakılacak yer | Beklenen |
|---:|---|---|
| 1 | [komut] | [çıktı veya çıkış kodu] |
| 2 | | |

### İzinler

| Konu | İzin |
|---|---|
| Kurulum | [yok / şu paket, şu sürüm, sahibin onayı var] |
| Ağ | [yok / yalnızca şu resmî sayfalar, okumak için] |
| Git | Kendi dalında commit. `main`'e birleştirmeyi sahip yapar |
| Hesap, form, ödeme, dışarıya mesaj | Her zaman yok |

### Çalışma kuralları

1. Önce kalan testi yaz, sonra kodu.
2. `[P]` kuralı ve on kilitli karar değişmez. Kod bir kuralla çelişirse dur ve yaz.
3. Sayı koda yazılmaz, veri dosyasından okunur.
4. Yeni oyuncu metninin iki dili de vardır.
5. Geçici dosya depoya girmez. Depo herkese açıktır: lisanslı ses, ticari yazı tipi, katmanlı çizim kaynağı, sözleşme, fiyat teklifi ve kişisel veri de girmez (`08` Bölüm 11.2).
6. Çalıştırmadığın bir şeye "çalışıyor" deme.

### Dur ve sor

Şunlardan biri olursa işi bırakıp sahibe yaz:

- İki belge birbiriyle çelişiyor.
- Ölçüt ancak listedeki dosyaların dışına yazarak sağlanıyor.
- Aynı hata üç denemede çözülmedi.
- İş, boyunun üst sınırını aşıyor. O zaman kalan kısım için yeni paket öner.
- Para, hesap, silme veya yayın gerekiyor.

### Teslim notu (PR açıklaması)

```text
Ne değişti:            en çok beş satır, günlük dille
Ölçütler:              1 geçti (komut + çıktının son satırı) / 2 geçti / 3 KALDI, nedeni
Sahibin deneyeceği şey: tek komut veya tek ekran
Kayıt ve tekrar etkisi: yok / RulesVersion arttı / göç yazıldı
Erişilebilirlik etkisi: yok / ...
Metni kim yazdı, kim düzeltti: (metin varsa) taslak: ajan, düzelten: ...
Emin olmadıklarım:
Başka yerde gördüğüm:
Süre:                  sahibin harcadığı saat (inceleme sonunda sahip yazar)
```

### İnceleyen için

İşi yapan konuşmayı okuma. Bu metni, farkı ve depoyu oku.

- [ ] Ölçütleri kendim çalıştırdım; teslim notundaki çıktıya güvenmedim
- [ ] Liste dışında dosya değişmemiş
- [ ] Test, kod bozulunca gerçekten kalıyor
- [ ] Yarım kalan veya sessizce atlanan bir şey yok
- [ ] Sonuç: **geçti** / **geri döndü**, nedeni tek tek

---

# Doldurulmuş örnek

## [M1-05] M0 kanıtının dondurulması

**Boy:** S · **Aşama:** M1 · **Bağımlılık:** none

### Amaç

Eski kural örneklerinin bir daha fark edilmeden değişmemesi. Sonraki bütün paketler bunlarla karşılaştırılacak.

### Önce oku

1. `docs/foundation/00-omurga.md`, Bölüm 1 ve 2.
2. `docs/foundation/07-teknik-temel.md`, TK-15.
3. `docs/production/m0-week-2-scorecard.md` (yazılacak puan tablosunun biçimi).

### Yalnızca bu dosyalara yaz

- `tests/golden/m0/manifest.json`
- `tests/golden/m0/articles/` (üç Madde dosyasının o günkü kopyası)
- `tools/reference/freeze_m0.py`
- `.gitattributes`
- `tools/verify_m0_week3.py` ve `tests/test_verify_m0_week3.py` (yalnızca örneklerin hangi Madde dosyalarıyla oynatıldığı)
- `docs/production/m0-week-3-scorecard.md` (yoksa)

### Kabul ölçütleri

| # | Ölçüt | Komut | Beklenen |
|---:|---|---|---|
| 1 | Manifest `prototypes/combat`, `prototypes/economy`, `prototypes/politics` ve `prototypes/articles/fixtures` altındaki her JSON dosyasının ve `tests/golden/m0/articles` altındaki üç kopyanın SHA-256 özetini içerir; `prototypes/articles` altındaki üç Madde tanım dosyası yaşayan içeriktir, manifestte yoktur | `python3 tools/reference/freeze_m0.py --check` | 0 |
| 2 | `--check` değişmemiş depoda 0, tek bayt değişince 1 döner | Bir dosyaya boşluk ekle, çalıştır, geri al | 1, sonra 0 |
| 3 | Eski doğrulayıcılar 0 döner | `python3 tools/verify_m0_week2.py` ve `python3 tools/verify_m0_week3.py` | 0 ve 0 |
| 4 | Testler geçer | `python3 -m unittest discover -s tests` | OK |
| 5 | `git -c core.autocrlf=true` ile alınan kopyada `--check` yine 0 döner | Depoyu geçici bir klasöre böyle klonla, çalıştır | 0 |
| 6 | `tools/verify_m0_week3.py` örnekleri kopyayla oynatır | `article-definitions.json` içinde bir eğilimi 1 oynat, `python3 tools/verify_m0_week3.py` çalıştır, geri al | Hiçbir örnek hata vermez |

### İzinler

Kurulum yok. Ağ yok. Kendi dalında commit.

### Bu pakete özgü uyarı

Bir örnek hatalı görünürse **düzeltme**. Dondurma işi, içeriği yargılamaz. Teslim notuna yaz.
