# Oyuncu testi: gözlem formu

**Kullanan için notlar**

- Bir oturum, bir form. Doldurulmuş form **depoya girmez**, çünkü depo herkese açıktır; sahibin şifreli diskinde `insan-testi/` klasöründe, yalnızca kodla durur. Ad, e-posta, okul, iş yeri ve ses kaydı yazılmaz.
- Soruların metni `docs/foundation/09-uretim-ve-hazirlik.md` Bölüm 8.4 ile aynıdır. Biri değişirse öteki de aynı gün değişir ve eski sonuçlarla karşılaştırma biter.
- Gördüğünü yaz, yorumunu ayrı sütuna yaz. "Anlamadı" gözlem değildir. "Oy çubuğuna 40 saniye baktı, 'bu can mı?' dedi" gözlemdir.
- Dalgaya uymayan bölümü boş bırakma, "bu dalgada yok" yaz.

| Bölüm | T0 | T1 | T2 | T3 | T4 |
|---|:---:|:---:|:---:|:---:|:---:|
| 1 Kimlik | ✓ | ✓ | ✓ | ✓ | ✓ |
| 2 Görevler | taslak görevleri | savaş | tam tur | üç parça | üç parça |
| 3 S1, S2 | taslakla | — | ✓ | ✓ | **kapı** |
| 3 S3 | taslakla | ✓ | ✓ | ✓ | **kapı** |
| 4 Kapanış | ✓ | ✓ | ✓ | ✓ | ✓ |

---

# Gözlem formu

## 1. Kimlik

| Alan | Değer |
|---|---|
| Kod | [T4-07] |
| Tarih, süre | |
| Yapım | [sürüm ve içerik özeti; T0'da "taslak HTML, tarih"] |
| Tohum | |
| Dil | Türkçe / İngilizce |
| Girdi | fare / klavye / kumanda |
| Ayarlar | [yazı boyu, karşıtlık, hareket] |
| Deste oyunu oynadı mı | hiç / birkaç kez / sık |
| Son sevdiği oyun | |
| Tanıdık mı | evet (T4'te sayılmaz) / hayır |
| İzinler | ekran: evet/hayır · ses: evet/hayır · alıntı: evet/hayır (T0'da kayıt alınmaz) |

## 2. Görevler

**Moderatörün söyleyeceği tek cümle:** "Bir korsan gemisinin kaptanısın. Oyunu sınıyoruz, seni değil. Aklından geçeni sesli söyle."

**Söylenebilecekler:** "Şimdi ne arıyorsun?" · "Ne olmasını beklerdin?" · "Biraz daha anlatır mısın?"
**Söylenmeyecekler:** kural, düğmenin yeri, "doğru", "güzel", "emin misin".

Sonuç: **T** tamam · **Y** yardımla · **K** kaldı.

| # | Görev (T2, T3, T4) | Sonuç | Dakika | En uzun takılma ve yeri |
|---:|---|:---:|---:|---|
| 1 | Yeni tur başlat, Nassau'ya ulaş | | | |
| 2 | İlk sefere çık | | | |
| 3 | Bir gemiyle karşılaş, sonuca ulaştır | | | |
| 4 | Parayı bölüş | | | |
| 5 | Bir dilekçeye cevap ver | | | |
| 6 | Hesabı kapat, son sefere çık | | | |

T3 ve T4 üç parçadır (`09` Bölüm 8.3): 1–4 yeni profilde ve sabit tohumla, 5 `playtest_petition`, 6 `playtest_settlement` hazır kaydında yapılır. T2'de altısı aynı turdadır.

**T0 görevleri (taslak HTML, tuşlar moderatörde):**

| # | Ekran | Sorulan | Sonuç |
|---:|---|---|:---:|
| 1 | Bölüşme | "Dört yoldan birini seç. Seçince kimin sevineceğini söyle." | |
| 2 | Bölüşme | "Saklarsan bunu kim bilir? Nereden anladın?" | |
| 3 | Oylama | "Şu an oylama olsa kalır mısın? Nereden anladın?" | |
| 4 | Oylama | "Kalmak için önce kiminle konuşursun? Neden o?" | |
| 5 | Savaş | "Düşman bu tur ne yapacak? Sen ne yaparsın?" | |

## 3. Anlama soruları

Metni aynen oku. Oyuncu ekranı kullanabilir. 60 saniye bekle. Cevabı kelimesi kelimesine yaz, puanı oturumdan sonra ver.

### S1. Mürettebat desteği (dilekçeden hemen sonra)

Gösterilen kişi: ............ · Oyundaki gerçek yön: yakın / uzak · Kayıttaki gerçek sebep: ............

> TR: "Bu kişi sana öncekinden daha mı yakın, daha mı uzak? Buna ne sebep oldu?"
> EN: "Is this person closer to you than before, or further away? What caused that?"

Cevap: ....................................................................

| Yön doğru | Kayıtta olan bir sebep söyledi | Kişinin değer verdiği şeye bağladı | Sonuç |
|:---:|:---:|:---:|---|
| ☐ | ☐ | ☐ | İlk ikisi varsa **geçti**. Üçü varsa **tam** |

### S2. Kaptanın Payı ve ortak kasa (bölüşme ekranı kapandıktan sonra, aynı limanda)

> a) TR: "Gemiyi onarmak istesen para hangisinden çıkar? Göster."
> a) EN: "If you wanted to repair the ship, which money would pay for it? Show me."
> b) TR: "Oyunu kazanmaya yaklaştığını hangi sayıdan anlarsın? Göster."
> b) EN: "Which number tells you that you are getting closer to winning? Show me."
> c) TR: "Bu ikisi arasındaki farkı kendi sözlerinle anlat."
> c) EN: "Tell me the difference between those two in your own words."

Cevap c: ....................................................................

| a: ortak kasa | b: Kaptanın Payı | c: biri kumpanyanın, biri kendisinin | Sonuç |
|:---:|:---:|:---:|---|
| ☐ | ☐ | ☐ | Üçü de varsa **geçti** |

### S3. Savaş bilgisi (ikinci savaşta, tur işlenmeden; tek savaş çıkarsa üçüncü turunda)

Ekrandaki gerçek: niyet ............ · mesafe ............ · konum ............ · düşman kaçışı ............

> a) TR: "Düşman bu tur ne yapacak ve neyine zarar verecek?"
> a) EN: "What will the enemy do this turn, and what will it hurt?"
> b) TR: "Şu an hangi mesafedesiniz? Bu yüzden oynayamadığın veya işe yaramayan bir kart göster."
> b) EN: "What range are you at now? Show me a card you can't use, or that won't work, because of it."
> c) TR: "Konum şu an kimin lehine? Bunu nereden anladın?"
> c) EN: "Who does the position favour right now? How can you tell?"
> d) TR: "Düşman kaçmaya ne kadar yakın? Bunu nereden anladın?"
> d) EN: "How close is the enemy to getting away? How can you tell?"

d sorusu, düşman kaçabilecekken ve savaş bitmeden sorulur.

Elde engellenen kart yoksa b'nin ikinci yarısı "Hangi kart bu mesafede çalışır?" / "Which card does work at this range?" olur.

| a: niyet ve hedef | b: mesafe ve kart | c: konum | d: kaçış | Sonuç |
|:---:|:---:|:---:|:---:|---|
| ☐ | ☐ | ☐ | ☐ | Her biri **ayrı** sayılır, ortalama alınmaz |

## 4. Kapanış soruları (kapı değildir)

| # | Soru | Cevap |
|---|---|---|
| S4 | "Tur neden böyle bitti? İlk uyarıyı ne zaman gördün?" (yalnızca turu biten oturumda; T3 ve T4'te "bu dalgada yok") | |
| S5 | "Yarın bir arkadaşına bu oyundan tek bir an anlatsan hangisi olur?" | |
| S6 | "Bir tur daha oynar mıydın? Neden?" | |
| S7 | "En çok nerede sıkıldın veya kızdın?" | |

S5 kodu: savaş / para / mürettebat / olay / başka

İngilizcesi: S4 "Why did the run end that way? When did you see the first warning?" · S5 "If you told a friend about one moment from this game tomorrow, which would it be?" · S6 "Would you play another run? Why?" · S7 "Where were you most bored or annoyed?"

## 5. Gözlem notları

Tür: **T** takılma · **Ş** şaşırma · **G** gülme veya sevinme · **S** sıkılma · **H** hata · **Y** yanlış okuma · **E** erişilebilirlik

| Dakika | Ekran | Tür | Ne yaptı, ne dedi | Benim yorumum |
|---:|---|:---:|---|---|
| | | | | |
| | | | | |
| | | | | |

## 6. Oturumdan hemen sonra (10 dakika)

1. En önemli üç gözlem:
2. Oyuncunun yanlış kurduğu ama mantıklı olan kural:
3. Moderatör nerede fazla konuştu:
4. Bulunan hata (paket önerisi):
5. İçerik birini rahatsız etti mi: hayır / evet, hangi metin

## 7. Puanlama

| Soru | 1. puan (moderatör) | 2. puan (T4'te, ilkini görmeden) | Kayda geçen |
|---|:---:|:---:|:---:|
| S1 | | | |
| S1 tam | | | |
| S2 | | | |
| S3a | | | |
| S3b | | | |
| S3c | | | |
| S3d | | | |
| Altı görev yardımsız | | | |

İki puan ayrılırsa kayda **kaldı** geçer.

**Rapor satırı.** `docs/playtests/insan-<dalga>.md` tablosuna eklenir. Bu rapor herkese açıktır; satıra yaş, meslek, şehir ya da kişiyi ele verecek bir söz yazılmaz:

```text
| kod | dil | deste deneyimi | görev (6'da) | S1 | S1 tam | S2 | S3a | S3b | S3c | S3d | S5 kodu | S6 evet/hayır | süre dk |
```
