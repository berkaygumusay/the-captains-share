# M0 Week 3 Articles: Independent Desk Audit

**4. tur kararı: REJECT.** Paketin kendi 19 dosyasında düzeltilmesi şart bir şey kalmadı. Bütün hesaplar tuttu, 3. turun dört ret nedeninden ikisi (R3-M1, R3-M2) kapandı. Öbür ikisi (R2-M3, R3-M3) sözleşmede doğru yazıldı, ama sözleşmenin değişmesini istediği komşu alanlar 3. turdan beri değişmedi. Sözleşme bir şey, komşu dosya başka şey söylüyor. Kalan iş yalnızca o dosyalardadır.

Başlıklar önceki turlardaki hâliyle İngilizce kaldı. Eski turların özeti en alttadır.

## Auditor and method

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım.
- **Tarih:** 2026-12-26, 4. tur.
- **Elapsed time:** yaklaşık 9 dakika. Ölçüm, 15.25'te kural dosyasını açmamla başlar ve son yazımla (15.34) biter. Omurganın, sözleşmenin ve eski raporun ilk okuması ölçülmedi.
- **Bu bir insan denemesi değildir (not a human playtest).** Yapay zekâ ajanının masa denetimidir. Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.

**Verifier and tests excluded.** `tools/verify_m0_week3.py` ve `tests/test_verify_m0_week3.py` dosyalarını açmadım, çalıştırmadım, çıktılarını okumadım. Git listesi bu iki dosyanın yalnızca adını ve satır sayısını gösterdi.

**Nasıl hesapladım.** Aşağıdaki sayıları başlangıç durumundan ve girdilerden çıkardım. Sonra kendi yazdığım geçici bir betikle ikinci kez sınadım: alan listeleri, matris, 13 oylama, ağırlıklar, olay sırası, on bir anlık görüntü, projeksiyonlar ve 42 beşlinin ulaşılabilirliği. Fark çıkmadı. R2-M3 için içerik denetçisini (`tools/verify_foundation.py`) geçici bir kopyada çalıştırdım.

**Sınırlar.** Beklenen sonuçlar girdilerle aynı dosyada duruyor, yani kör bir hesap değildir. Önceki turun raporunu da okudum. Projedeki öbür yapay zekâ ajanlarıyla aynı kör noktaları taşıyor olabilirim.

**Ölçüt.** 3. turdakiyle aynı. Bir bulgu üç durumda “şart” sayıldı: kural eldeki dosyalarla uygulanamıyorsa, oyuncuya yazılan etki doğru çıkmıyorsa ya da iki programcı aynı turdan iki farklı sonuç çıkarıyorsa.

## Input packet

Denetim şu baytlara bağlıdır. Her SHA-256 değerinin ilk 16 hanesi yazılıdır. Dosyalardan biri değişirse karar o dosya için geçmez.

| Dosya | SHA-256 öneki | 3. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `5688036d316cbfb1` | değişti |
| `docs/foundation/00-omurga.md` | `c3cebb0e884d7041` | aynı |
| `prototypes/articles/article-definitions.json` | `6df61d2494031012` | değişti |
| `prototypes/articles/article-rules.json` | `b680403f1ad683c6` | değişti |
| `prototypes/articles/conflict-matrix.json` | `914862cff03c0209` | aynı |
| `fixtures/001_founding_slate_then_welfare_amendment_passes.json` | `5d23ca6b7715e301` | aynı |
| `fixtures/002_amendment_strict_majority_passes.json` | `8bc947fddeaa4d2b` | aynı |
| `fixtures/003_tied_ballot_fails_and_starts_cooldown.json` | `efc207a02d5b8c5b` | aynı |
| `fixtures/004_ineligible_duplicate_ballot_rejected.json` | `e9e6de8324582240` | aynı |
| `fixtures/005_compatible_articles_coexist.json` | `95d9c06dbf994eeb` | aynı |
| `fixtures/006_conflicting_resulting_set_rejected_atomically.json` | `3e630f6350322a2b` | aynı |
| `fixtures/007_same_category_replacement_succeeds.json` | `3daec2ec571a94a2` | aynı |
| `fixtures/008_amendment_cooldown_boundary.json` | `82066e3b624db99e` | aynı |
| `fixtures/009_economy_terms_projection.json` | `e3384a785e19e131` | aynı |
| `fixtures/010_politics_terms_projection.json` | `189c89d37174212a` | aynı |
| `fixtures/011_visible_violation_emits_evidence.json` | `9bcead4eba7b8fc2` | aynı |
| `fixtures/012_locked_snapshot_survives_later_amendment.json` | `0a5374f4ccfad9c9` | değişti |
| `fixtures/013_two_thirds_boundary.json` | `ff0453f1650c2641` | yeni |
| `fixtures/014_crew_proposal_against_the_captain.json` | `0a18f42b5ab88c8c` | yeni |
| `fixtures/015_hard_guard_closes_the_action.json` | `bd44e01128884d20` | yeni |

Yalnızca karşılaştırmak için okunanlar. Ben çalışırken başka ajanlar `economy.json` ve `politics.json` dosyalarını düzenledi (3. turda `63f1d3bff8481706` ve `6e0732affb0c8d86` idi). Aşağıdaki önekler yeni hâlleridir; bu raporda adı geçen alanları yeni hâlde yeniden okudum, hiçbiri değişmemişti. Tablodaki öbür sekiz ilk satır 3. turla aynıdır.

| Dosya | SHA-256 öneki |
|---|---|
| `prototypes/foundation/economy.json` | `9631dd360c8608a4` |
| `prototypes/foundation/politics.json` | `140bbb67f568a223` |
| `prototypes/foundation/voyage.json` | `e4709378574c4b67` |
| `prototypes/foundation/pressure.json` | `1e47b2c358568114` |
| `prototypes/foundation/recovery.json` | `ff4e7663c9d5a1a9` |
| `prototypes/foundation/progression.json` | `0bbe55e113dd5bf7` |
| `prototypes/foundation/content/SCHEMA.md` | `d3fe24c75a2500cf` |
| `docs/foundation/07-teknik-temel.md` | `d2ba69e5b3a37ec3` |
| `docs/foundation/gelistirme-paketleri.csv` | `b107763a32f4f7f2` |
| `tools/verify_foundation.py` | `0403e41c29495da4` |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `0fb7a347694aa420` |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `0458921a202d5ab8` |
| `docs/foundation/09-uretim-ve-hazirlik.md` | `404ae25305d1a5e3` |
| `docs/foundation/arayuz-taslaklari.html` | `c3421c4c496168be` |

Ek olarak `crew-politics-contract.md`, `economy-ledger-contract.md`, `game-flow-spec.md`, içerik dosyalarının kasadan para alan seçenekleri ve `tools/foundation/run_sim.py` içindeki rüşvet satırlarına baktım.

## Result in brief

| Durum | Benim sonucum | Dosyanın sonucu | Uyuyor mu |
|---|---|---|---|
| 001 kuruluş | Oy yok, revizyon 1, 6 olay | aynı | evet |
| 001 yaralı Maddesi | 29–4 geçer, revizyon 2, sıra 10 | aynı | evet |
| 002 geçen değişiklik | 19–12 geçer, bekleme 9 | aynı | evet |
| 003 eşitlik | 16–16 kalır, revizyon 2, bekleme 15 | aynı | evet |
| 004 bozuk oy listesi | Saf ret | aynı | evet |
| 005 uyumlu Madde | 20–11 geçer, bekleme 6 | aynı | evet |
| 006 çatışma | Baştan ret, 23–8, geri çekme, limandan ayrılınca düşme | aynı | evet |
| 007 başka soy | 23–8 geçer, bekleme 9 | aynı | evet |
| 008 bekleme sınırı | 8'de ret, 9'da 19–12, yeni bekleme 12 | aynı | evet |
| 009 ekonomi | 37 pay, ihtiyat 1000; 5/15/30 | aynı | evet |
| 010 siyaset | Üç alan, 33 blok ayrı durur | aynı | evet |
| 011 saklama | 1 olgu, 1 olay, alındı Rooke ve oyuncuya | aynı | evet |
| 011 rüşvet | 1 olgu, 1 olay, alındı Mercer, Rooke ve oyuncuya | aynı | evet |
| 012 hesap | A 1000 ve 4 pay, B 2500 ve 3 pay | aynı | evet |
| 012 oylama | 16–16 kaptan kalır, sonra 21–11, sıra 20 | aynı | evet |
| 013 bir eksik | 21–12 kalır (63 < 66) | aynı | evet |
| 013 tam üçte iki | 22–11 geçer (66 = 66) | aynı | evet |
| 014 söz sayılıyor | 14–17 kalır, aynı limanda ikinci teklif reddedilir | aynı | evet |
| 014 söz sayılmıyor | 23–8 geçer | aynı | evet |
| 015 kimse razı değil | 3 iş kapalı, 3 iş açık | aynı | evet |
| 015 bir kişi razı | 2 iş açık | aynı | evet |
| 015 serdümen razı değil | Ceza kapalı, etiketsiz seçenek açık | aynı | evet |

Girdi sayısı da sözleşmenin 13. bölümüyle tuttu: 15 dosya, 22 durum, 62 girdi, 52 kabul, 10 ret.

## Case calculations

Oy puanı her yerde aynıdır: `eğilim(yeni) − eğilim(eski) + kaptanın etkisi`. 1 ve üstü evettir. Eğilim `article-definitions.json` `voter_leanings` alanından, güven ve tayfa dosyanın `ballot_basis` alanından gelir. Grup ağırlığı `⌈blok × tayfa / 48⌉` olur.

### 001: founding slate and optional welfare amendment

**Başlangıç.** Revizyon 0, Madde yok, bekleme süreleri boş, vardiya 0, olay sırası 0.

**Kuruluş.** `baseline_definition_ids` beş bölümü sırayla doldurur. Beşlinin 10 çifti de `compatible`. Oy yoktur. 5 `ArticleInstanceAdopted` ve 1 `ArticleSetFounded` yazılır: sıra 0 + 6 = 6, revizyon 1.

**Yaralı Maddesi.** Sıra 7'den başlar: kuruluş 6 + teklif 1. Tayfa 46, kaptan destekler.

| Oy veren | Ağırlık | Eğilim farkı | Güven → etki | Puan | Oy |
|---|---:|---:|---:|---:|---|
| Mercer | 3 | 2 − 1 = 1 | 2 → 1 | 2 | evet |
| Baptiste | 2 | 2 − 1 = 1 | 1 → 0 | 1 | evet |
| Cole | 2 | 1 − 1 = 0 | 2 → 1 | 1 | evet |
| Rooke | 2 | −1 − 1 = −2 | 1 → 0 | −2 | hayır |
| Shaw | 2 | 0 − 0 = 0 | −1 → 0 | 0 | hayır |
| Güverteciler | ⌈9,58⌉ = 10 | 2 − 1 = 1 | 2 → 1 | 2 | evet |
| Topçular | ⌈6,71⌉ = 7 | 2 − 1 = 1 | 0 → 0 | 1 | evet |
| Zanaatkârlar | ⌈4,79⌉ = 5 | 1 − 1 = 0 | 2 → 1 | 1 | evet |

Evet 3 + 2 + 2 + 10 + 7 + 5 = **29**, hayır **4**. 58 > 33, geçer. Revizyon 2, bekleme 0 + 3 = 3, sıra 7 + 3 = 10.

**Dosyanın sonucu:** 29–4, revizyon 2, bekleme 3, sıra 10. Aynı.

### 002: passing amendment

**Başlangıç.** Revizyon 1, kurucu beşli, vardiya 6, sıra 7, tayfa 41. “Eşit eller” yerine “Derin sandık”. Kaptan destekler, bütün güvenler −1 ile 1 arasında, yani etki 0.

- Gruplar: ⌈8,54⌉ = 9, ⌈5,98⌉ = 6, ⌈4,27⌉ = 5. Toplam 11 + 20 = 31.
- Farklar: Mercer +1, Baptiste +1, Cole 0, Rooke 0, Shaw −1, güverteciler +1, topçular −1, zanaatkârlar +1.
- Evet 3 + 2 + 9 + 5 = **19**, hayır 2 + 2 + 2 + 6 = **12**. 38 > 31, geçer.
- Revizyon 2, bekleme 6 + 3 = 9, sıra 10.

**Dosyanın sonucu:** aynı.

### 003: tied vote

**Başlangıç.** Revizyon 1, kurucu beşli, vardiya 12, tayfa 43, sıra 8 (kuruluş 6, ihlal 1, teklif 1). “Cömert yaralı payı” önerilmiş, kaptan destekliyor. Son ihlali 6. vardiyada.

- **Söz sayılıyor mu:** 6 + 6 = 12. 12 < 12 yanlıştır, söz tam bu vardiyada yeniden sayılır.
- Gruplar: ⌈8,96⌉ = 9, ⌈6,27⌉ = 7, ⌈4,48⌉ = 5. Toplam 32.
- Mercer +1 + 0 = 1 evet. Baptiste +1 + 0 = 1 evet. Cole 0 + 1 = 1 evet. Rooke −2 + 0 = −2 hayır. Shaw 0 − 1 = −1 hayır.
- Güverteciler +1 + 0 = 1 evet. Topçular +1 − 1 = 0 hayır. Zanaatkârlar 0 + 0 = 0 hayır.
- Evet 3 + 2 + 2 + 9 = **16**, hayır 2 + 2 + 7 + 5 = **16**. 32 > 32 yanlıştır, teklif kalır.
- Beş Madde aynı, revizyon 2, bekleme 12 + 3 = 15, tek olay, sıra 9.

**Dosyanın sonucu:** aynı. Sınırı gerçekten sınar: söz sayılmasaydı Cole hayır, topçular evet derdi; sonuç 21–11 olur ve teklif geçerdi.

### 006: complete-set conflict

**Başlangıç.** Revizyon 1, kurucu beşli, vardiya 3, açık teklif yok, sıra 6, tayfa 41.

| Adım | Hesap | Sonuç |
|---|---|---|
| “Üçte iki sözü” önerilir | Üçte iki × Tehlikede söz kaptanın `incompatible` | `ARTICLE_SET_CONFLICT`. Durum aynı, açık teklif yok |
| “Önce danışılır” önerilir | Yeni beşlide çatışma yok | Kabul, sıra 7 |
| Oylanır | Evet 3 + 2 + 2 + 2 + 9 + 5 = 23, hayır 2 + 6 = 8. 46 > 31 | Geçer. Revizyon 2, bekleme 6, sıra 10 |
| 7. vardiya, yeni liman | Son oylanan liman farklı | Oy hakkı var |
| “Üçte iki sözü” yeniden önerilir | Üçte iki × Önce danışılır `compatible` | Kabul, sıra 11 |
| Kaptan geri çeker | Revizyon ve bekleme değişmez | `captain_withdrew`, sıra 12 |
| Aynı limanda yeniden önerilir | Oy hakkı harcanmadı | Kabul, sıra 13 |
| Gemi ayrılır, vardiya 8 | Açık teklif taşınmaz. Olay eski limanın vardiyasını (7) yazar | `port_departure`, sıra 14 |

**Dosyanın sonucu:** revizyon 2, sıra 14, `article_proposal: null`. Aynı.

### 008: cooldown boundary

**Başlangıç.** Revizyon 2, ganimet bölümü 9'a kadar kapalı, vardiya 8, sıra 8. Bu, 6. vardiyada kalan bir oyla uyumludur: 6 + 3 = 9 ve 6 + 1 + 1 = 8.

- **8. vardiya:** 8 < 9. `ARTICLE_ADOPTION_COOLDOWN`. Teklif oluşmaz, kimlik tükenmez.
- **9. vardiya:** 9 ≥ 9. Aynı kimlikle kabul edilir, sıra 9. Oy 002'deki 19–12'dir. Sıra 10, 11, 12.
- Revizyon 3, yeni bekleme 9 + 3 = 12.

**Dosyanın sonucu:** aynı.

### 009: economy projection

**Başlangıç.** Kurucu beşlinin görüntüsü 0. vardiyada alınmış. Hesap 4. vardiyada açılıyor. Dokuz hak sahibi var.

- `reserve_rule`: `percentage_floor`, 1000. `vote_override`: `null`. İki kimlik bağlamdan aynen gelir.
- `claimants`, harf sırasıyla: kaptan 4, zanaatkârlar 5, güverteciler 10, topçular 7, Baptiste 2, Cole 2, Mercer 3, Rooke 2, Shaw 2. Toplam **37**.
- Yaralı tutarları: tedavi 5, iş göremez 15, kalıcı kayıp 30.

**Dosyanın sonucu:** aynı. Dosyada para tutarı yok. Kendi örneğim: kasada 370 varsa ihtiyat 37, havuz 333, pay başı 9, kaptan 36 alır.

### 010: politics projection

**Başlangıç.** Kurucu beşlinin görüntüsü. Oy verenler ayrı bir listede.

- Üç alan: `id`, `electorate_rule` = `eligible_named_and_cohort_members`, `majority_rule` = `strict_challenger`. Son değer `challenge_majority_rule` alanından gelir.
- Liste: 3 + 2 + 2 + 2 + 2 + 10 + 7 + 5 = **33**. Kimse iki yerde sayılmıyor.

**Dosyanın sonucu:** aynı.

### 011: one visible violation

**Saklama. Başlangıç:** 9. vardiya, sıra 6, listeler boş, “Ganimet saklanmaz” yürürlükte, beş karakter sağlıklı.

- Tanık, `["crew.rooke", "crew.mercer"]` sırasındaki ilk uygun kişidir: Rooke. Mercer tanık değildir.
- Alındı: Rooke, sonra oyuncu. `public` olduğu için ikisi de `player_visible: true`.
- 1 olgu (21 alan), 1 olay, sıra 7. Dert, borç, meydan okuma ve oy boş.

**Rüşvet. Başlangıç:** 9. vardiya, sıra 10 (kuruluş 6, teklif 1, geçen oy 3), “Sandıktan rüşvet çıkmaz” yürürlükte.

- Tanıklar: uygun olan herkes, yani Mercer ve Rooke. Şiddet 2, `witnesses_only`.
- Alındı: Mercer `false`, Rooke `false`, oyuncu `true`. Sıra 11.

**Dosyanın sonucu:** iki durumda da aynı.

### 012: old and new leases

**Hesap durumu.** Revizyon 1, kurucu beşli, vardiya 4, denizde, sıra 6.

| Adım | Vardiya | Hesap |
|---|---:|---|
| A hesabı açılır | 4 | Görüntü 001: ihtiyat 1000, kaptan 4, toplam 37 |
| “Derin sandık” oylanır | 6 | 19–12 geçer. Revizyon 2, bekleme 9, sıra 10 |
| A bölünür | 6 | Hâlâ 1000 ve 4 |
| B hesabı açılır | 8 | Görüntü 002: ihtiyat 2500, kaptan 3, toplam 36 |

**Oylama durumu.** Revizyon 2 (“Önce danışılır” yürürlükte), vardiya 10, tayfa 43, meydan okuma bekliyor. Sıra 11: kuruluş 6, geçen Madde 4, uyarı 1.

- Etkinleşme `strict_challenger` kuralını kilitler ve olay yazar, sıra 12. O sırada verilen teklif `ARTICLE_ADOPTION_BLOCKED` alır.
- Erteleme 13, sürdürme 14, kilit 15, sonuç 16. Rakip 2 + 2 + 7 + 5 = 16, kaptan 3 + 2 + 2 + 9 = 16. 32 > 32 yanlış, kaptan kalır.
- Sonra “Üçte iki sözü” oylanır. Mercer 0 + 2 = 2, güverteciler −1 + 2 = 1, Cole 1, Rooke 2, zanaatkârlar 1 evet. Shaw, Baptiste ve topçular −1 hayır.
- Evet 3 + 9 + 2 + 2 + 5 = **21**, hayır 2 + 2 + 7 = **11**. Eski eşikle 42 > 32, geçer. Yeni eşik kullanılsaydı 63 ≥ 64 yanlış olurdu. Dosya, eşiğin oydan önceki Maddeden geldiğini gerçekten sınar.
- Revizyon 3, bekleme 13, sıra 17 + 3 = 20. Kilit `article_snapshot.012.vote.002` kimliğinde kalır.

**Dosyanın sonucu:** iki durumda da aynı.

### 013: two thirds boundary

**Başlangıç.** Revizyon 3: kurucu beşlinin üstüne 4. vardiyada “Önce danışılır”, 8. vardiyada “Üçte iki sözü” gelmiş. Bekleme 7 ve 11 bunu doğrular. Vardiya 12, tayfa 48, ağırlıklar tam: toplam 33. Sıra 6 + 4 + 4 + 1 = 15. Kaptan “Derin sandık”ı destekler.

| Durum | Mercer | Rooke | Öbürleri | Evet | Eşik |
|---|---|---|---|---:|---|
| Bir eksik | 1 − 1 = 0 hayır | 0 + 1 = 1 evet | Baptiste, Cole, güverteciler, zanaatkârlar evet; Shaw, topçular hayır | 2 + 2 + 2 + 10 + 5 = **21** | 63 ≥ 66 yanlış, kalır |
| Tam üçte iki | 1 + 0 = 1 evet | 0 + 0 = 0 hayır | aynı | 3 + 2 + 2 + 10 + 5 = **22** | 66 ≥ 66 doğru, geçer |

İlkinde revizyon 4, bekleme 15, sıra 16. İkincisinde revizyon 4, bekleme 15, sıra 18.

**Dosyanın sonucu:** aynı. 21 evet olağan çoğunlukta geçerdi (42 > 33), yani dosya eşiği gerçekten ayırt eder.

### 014: crew proposal against the captain

**Başlangıç.** 4. uğrak, Adalet −2, tur içinde mürettebat teklifi yok, kurucu beşli, vardiya 12, tayfa 41.

- **Teklifi kim, neyi verir:** Kaptan konuşmadan geçecek üç değişiklik var: Derin sandık 19–12, Cömert yaralı payı 20–11, Önce danışılır 23–8. Mercer'ın farkları +1, +1, +2. İlk sıradaki kişi Mercer'dır, en büyük fark “Önce danışılır”dır.
- **Geri çekme:** Teklif kaptanın değil, `ARTICLE_POSITION_INVALID`.
- **Kaptan karşı çıkar, sözü sayılıyor:** Güvertecilerin güveni 2, etki −1, puan 1 − 1 = 0, hayır. Evet 3 + 2 + 2 + 2 + 5 = **14**, hayır 2 + 9 + 6 = **17**. 28 > 31 yanlış, kalır. Revizyon 2, bekleme 15, sıra 8.
- **Aynı limanda ikinci teklif:** `ARTICLE_ADOPTION_PORT_LIMIT`.
- **Kaptan 9. vardiyada Madde çiğnemiş:** 9 + 6 = 15, 12 < 15, söz sayılmaz. Güverteciler puanı 1, evet. **23–8** geçer. Sıra 7 + 1 + 3 = 11.

**Dosyanın sonucu:** iki durumda da aynı.

### 015: closed action

**Başlangıç.** Birinci ve ikinci durumda “Önce danışılır” yürürlükte. Cole ölü, Rooke iş göremez, yani onların 3 ve 4 olan güveni sayılmaz. Sorulabilecek üç kişi: Mercer −1, Baptiste −1 (yaralı ama ayakta), Shaw −2.

| İstek | Tanınan iş | Benim sonucum |
|---|---|---|
| Tetikteki gemiye `engage` | `ordinary_attack` | Kapalı, `officer_refuses` |
| Kaçan gemiye `pursue` | `pursuit` | Kapalı, `officer_refuses` |
| Kaçan gemiye `signal` | `pursuit` | Kapalı, `officer_refuses` |
| Tetikteki gemiye `signal` | yok | Açık |
| Kaçan gemide `avoid` | yok | Açık |
| Avcıya `engage` | `ordinary_attack` | Açık, tehlike var |
| Shaw'un güveni 0 iken `signal` ve gemi değiştirme | `pursuit`, `flagship_change` | Açık, razı olan Shaw |

Üçüncü durumda “Ölçülü ceza” yürürlükte. Mercer −1, öbür dördü 5. Etiketli ceza kapalıdır (`quartermaster_refuses`), etiketsiz seçenek açıktır. Üç durumda da vardiya, sıra ve zar değişmez.

**Dosyanın sonucu:** aynı.

### Kısa bakılanlar: 004, 005, 007

- **004:** Mercer hem kişi hem güverteci üyesi, ölü Rooke oy veriyor. Girdi, oy verenler adımında düşer. Önce ve sonra aynı.
- **005:** Evet 3 + 2 + 9 + 6 = 20, hayır 2 + 2 + 2 + 5 = 11. 40 > 31, bekleme 6.
- **007:** 006'daki 23–8 ile aynı oylar. Değişen örneğin adı doğru yazılmış.

## Mismatch list

### Düzeltilmesi şart olanlar

İkisi de paketin dışındadır. Dosyaların sahipleri düzeltir.

**R2-M3 (açık). İçerik biçimi `article_action` alanını hâlâ reddediyor.**
- Yer: `prototypes/foundation/content/SCHEMA.md` bölüm 3.7 seçenek tablosu; `tools/verify_foundation.py` seçeneğin isteğe bağlı alanları (`needs_role`, `risk`, `ends_chain`). Karşısında sözleşme 8.1 (“kabul etmek zorundadır”) ve `article-rules.json` `content_option_tag`.
- Kanıt: geçici kopyada `event.lit_match` olayının bir seçeneğine alanı ekledim. Denetçi 0 hatadan 1 hataya çıktı: `CNT-JSON-003 … bilinmeyen alan: article_action`.
- Sonuç: “Ölçülü ceza” sunulmak için en az bir etiketli seçenek ister, içerik biçimi etiketi yasaklar. On iki Maddeden biri ölüdür. Yalnızca `SCHEMA.md` okuyan yazar bir idamı etiketsiz yazabilir.
- Çözüm: 3.7 tablosuna satır ekle: `article_action`, isteğe bağlı, tek değeri `irreversible_punishment_without_quartermaster_concurrence`, yalnızca `events` ve `crew_scenes` seçeneğinde; geri dönüşü olmayan her cezada zorunlu; aynı listede bu alanı taşımayan, koşulsuz ve hep görünen bir seçenek daha bulunur. `verify_foundation.py` alanı aynı sınırlarla kabul etsin.

**R3-M3 (sözleşme tarafı kapandı, komşu dosyalar açık). Rüşvet için iki belge iki ayrı şey söylüyor.**

Sözleşme 8.1 artık bütün kaynakları sayıyor ve “kasadan ödenince olgu yazılır” diyor. Veri dosyaları eski hâlinde:

| Dosya ve alan | Bugün ne yazıyor | Ne yazmalı |
|---|---|---|
| `voyage.json` `contact_flow.orders` `buy_off.hunter` | “The contact ends without a fact” | Kasadan ödenirse `fact.bribe_from_chest` yazılır, kaptan öderse olgu yok |
| `recovery.json` `recovery.arrested` `pay_the_magistrate` `effects` | Kasa −40 ve ayrı Adalet −1, olgu yok | Adalet −1 satırı silinir, yerine `fact.bribe_from_chest` gelir. Olgu aynı −1'i getirir |
| `politics.json` `fact.bribe_from_chest.visibility` | `public` | `witnesses_only` |
| `events_coast_crown.json` `pay_by_the_line`, `scenes_arcs.json` `pay_him` | Olgu `public` | `witnesses_only` |
| `07-teknik-temel.md` komut tablosu, `ChooseContactOrder` | Yalnızca `order` | `payer` (`company`, `captain`) eklenir, yalnızca `buy_off` için |

- Sonuç: hâkim kasadan satın alınınca bir programcı Adalet −1 ve ihlalsiz, öbürü ihlalle −2 ya da −3 bulur. Devriyede kimin ödediğini komut taşımaz, yani kural uygulanamaz. Oyuncunun okuduğu “Kasadan ödenen rüşvet 2 şiddetinde ihlaldir” cümlesi bu iki yerde yanlış çıkar.
- Görünürlük bu turda şarta yükseldi (eski R2-S1). Sözleşme artık “başka kimse bilmez” diyor, `politics.json` ise aynı rüşveti herkese duyuruyor.
- Simülasyon: `run_sim.py` devriyeyi hep kaptanın parasıyla satın alır. Okuduğum kadarıyla bu düzeltme o satırı etkilemez. Çalıştırıp doğrulamadım.

### Düzeltilmesi iyi olanlar

**Paketin içinde**

| Kod | Dosya ve alan | Bulgu | Önerim |
|---|---|---|---|
| R4-S1 | Sözleşme 13, girdi tablosu | `lapse_refused_proposal` “dosyadaki girdi” diye geçiyor, on beş dosyanın hiçbirinde yok. `ballot_refused` nedeni de sınanmıyor | Bir durum ekle: mürettebat teklifi, bozuk oy listesi, ret, düşme |
| R4-S2 | Sözleşme 6.2 “Sözün bedeli”; `article-rules.json` `position_effects` | Karşı çıkmanın −1 güveni sayımdan önce mi sonra mı işlenir, yazmıyor. Önce işlenirse gösterilen tahmin bozulabilir | “Bedel, oylar sayıldıktan sonra işlenir” |
| R4-S3 | Sözleşme 5.3 “Ne zaman bakılır” | `economy.json` `silence_rule` Rooke'un denetimini her sahneden sonra da yapar. Sözleşme yalnızca varış denetimini sayıyor. İkisi aynı anda çalışırsa Adalet −5 teklifin önünde ya da arkasında kalabilir | “Rooke'un sahne sonrası denetimi de bitmiş olur” |
| R4-S4 | Sözleşme 6.1 `/ 48`; `politics.json` `cohort_eligible_blocks`; `progression.json` `equipment.false_bulkhead` | Politika formülü `ship_limits.crew` der, Sahte Bölme en yüksek Tayfayı 46 yapar. Tayfa 41 iken topçular 48'e göre 6, 46'ya göre 7 oy eder | “Bölen her zaman 48'dir, donanım değiştirmez” |
| R4-S5 | Sözleşme 6.4 | Örnekte Mercer “Derin sandık”ı öneriyor. 5.3'e göre kurucu beşlide “Önce danışılır”ı seçer (fark 2) | “Önce danışılır zaten yürürlükte” ekle ya da öneren kaptan olsun |
| R4-S6 | Sözleşme 5.2; `article-rules.json` | “Limanda en çok bir oylama” `[T]` sayısıdır ama veride alanı yok | `maximum_ballots_per_port_call: 1` |

**Başka dosyalarda.** O dosyaların sahipleri düzeltir.

| Kod | Dosya ve alan | Bulgu | Önerim |
|---|---|---|---|
| R3-M2 kalanı | `voyage.json` `port.order`; `05` bölüm 9.1; `game-flow-spec.md` 7.1 | Kuralın anı sözleşmede artık kesin. Üç varış sırasında bu adım yok. Sözleşme 13, eksikken betiğin kaldığını yazıyor | Garantili sahne ile kaptan işleri arasına “Mürettebatın Madde teklifi” satırı |
| R4-S7 | `gelistirme-paketleri.csv` M2-17, M2-27; `07` uyum tablosu | “On iki dosya, on dört durum” yazıyor, artık 15 ve 22. Hiçbir iş paketi mürettebat teklifini, sözün düşmesini ve zabit onayını anmıyor | Sayıyı düzelt, üç kuralı M2-17'nin ölçütlerine ekle |
| R4-S8 | `09-uretim-ve-hazirlik.md` 3.4 | Yazılmış Madde 10, kalan 17 sayılmış. Bugün 12 tanım var, kalan 15 | 12 ve 15; gün 3,0–7,5 |
| R4-S9 | `politics.json` `grievance.broken_articles` `back_an_amendment` `kept_by_action` (bu tur sırasında eklendi) | “Değişikliğe destek” sözü `port_action.propose_article` ile tutulmuş sayılıyor. Teklif verip geri çeken kaptan sözünü tutmuş olur; mürettebatın teklifini destekleyen tutmamış olur | Söz, kaptanın `support` dediği bir teklif oylanınca tutulur |
| R3-S10 | `voyage.json` `always_legal_order`; `05` bölüm 10.1; `gelistirme-paketleri.csv` M2-32 (3) | “`engage` her zaman yasaldır” der. “Önce danışılır” yürürlükteyken doğru değildir. Kilit yoktur, `avoid` açıktır | “Kaçan ve tetikteki gemide `avoid`, avcıda `engage` her zaman açıktır” |
| R3-S11 | `arayuz-taslaklari.html` özet ekranı | “Başlangıç Maddesi: Derin sandık” açılıyor diyor; sözleşme 3'e göre baştan açıktır | Metni düzelt |
| R2-S7 | `politics.json` `fact.articles_upheld_at_cost` | Bu olguyu neyin yazdığı belli değil. `article_breached_grave` tarafını sözleşme 8.3 açıkladı | Tetikleyiciyi yaz ya da yalnızca içeriğin yazacağını belirt |
| R2-S11 | `07-teknik-temel.md` olay ve komut tabloları | “Tam liste”de `ArticleProposalWithdrawn` yok. `ProposeArticle` içinde `replaced_article_instance_id` yok | 07'yi sözleşmeye uydur |
| R2-S12 | `voyage.json` `port_action.propose_article.limit`; `05` 9.3 | `once_per_port_call`, geri çekilen tekliften sonra yenisini kapatır. Sözleşme 5.1 ve 006 tersini gösterir. Omurga bölüm 2'ye göre sözleşme geçerlidir | Sınırı oylamaya bağla |
| R2-S13 | `economy.json` `share_blocks.minimum_pool` | Sabit 37, ama toplam 36, 37 ya da 39 olabilir | O anki toplamı kullan |
| R2-S14 | `00-omurga.md` bölüm 10 ve 6.3 | Kimlik listesinde `article.*` yok. 6.3 ihlalin saklama anında doğduğunu düşündürür; sözleşme, `04` ve `economy.json` ortaya çıkınca der | İki kısa düzeltme |

## Ambiguity list

### Madde oylaması hâlâ kilitlenebilir mi?

Hayır. Yollara tek tek baktım.

- **Çatışan teklif:** Baştan reddedilir, geride açık teklif kalmaz.
- **Kaptanın teklifi:** Destek, karşı çıkma ya da geri çekme her zaman vardır.
- **Mürettebatın teklifi:** Verilen iki cevap da oylamayı bitirir. Bozuk kayıt yüzünden oylanamazsa sistem teklifi kapatır (`ballot_refused`), aynı uğrakta yeniden bakılmaz. 3. turdaki istisna (R3-S7) böylece kapandı.
- **Gemi beklenmedik biçimde ayrılırsa:** `port_departure` teklifi kapatır.
- **Kural ağı:** 72 dizilişten 42'si geçerli. Her birinden diğer hepsine tek tek değişiklikle gidiliyor. “Ölçülü ceza” sunulmazken kalan 28 beşli için de aynı.
- **Zabit onayı:** `engage`, `pursue` ve kaçan gemiye `signal` kapanınca `avoid` açık kalır. Avcıda onay gerekmez.

Herkesin güveni 0 iken 42 beşlinin 3'ünde hiçbir teklif geçmez. Kaptan destekler ve güven 2–3 olursa bu 1'e, 4–5 olursa 0'a iner. Bu kilitlenme değil, siyasetin sonucudur.

### Sorulan dört soru

| Soru | Sonuç |
|---|---|
| Her tanım alanı sözleşmeyle aynı mı | Evet. 12 tanım, 13'er alan, birer kanca. `payload` alanları bölüm 2.1 ile, sırası dahil aynı. Metin sınırları iki dilde de tutuyor. Etki satırındaki sayılar değerlerle aynı. Bir etki cümlesi (“Sandıktan rüşvet çıkmaz”) komşu dosyalar düzelmeden iki yerde doğru çıkmaz (R3-M3) |
| Paylar ve roller omurgayla aynı mı | Evet. 10, 7, 5, 3, dört kez 2, kaptan 4; toplam 37. Kaptan oranı %10,8, en çok %15,4. `economy.json` ile aynı |
| Tek katalog mu | Evet. Tanım, tablo ve kural yalnızca üç dosyada. `docs/superpowers/plans/2026-07-16-m0-week-3-articles.md` tarihî plandır, veri değildir |
| Omurganın on kararı bozulmuş mu | Hayır. Madde oyu kaptanı indiremez, üçüncü kayıp yoktur |

### Önceki bulgular tek tek

| Kod | Durum | Kanıt |
|---|---|---|
| M1 iki katalog | Kapalı | `article-rules.json` yalnızca `catalog_files` taşır |
| M2 tanım biçimi | Kapalı | Sözleşme 3 ve 12 tanım aynı 13 alanı taşır; `violation_action` yalnızca `breachable` iki Maddede dolu |
| M3 görüntü biçimi | Kapalı | Sözleşme 9, `article_set_snapshot_schema.required` ve on bir görüntü aynı 10 alanda, aynı 13 terimde |
| M4 olgu alanları | Kapalı | `violation_fact_schema.required` ve 011'deki iki olgu aynı 21 alanda |
| M5 geçersiz başlangıç | Kapalı | 012 hesap durumu kurucu `captains_danger.v1` ile başlar |
| M6 ikinci teklif | Kapalı | 008'de iki girdi de `article_proposal.008`; ilki teklif oluşmadan reddedilir |
| M7 dosya adları | Kapalı | 001 ve 003 adları içerikle aynı |
| M8 kişi ve paylar | Kapalı | `share_policy.fixed_role_units`, `claimant_roles` ve bütün oy listeleri omurgayla aynı |
| A1 kilitlenme | Kapalı | Sözleşme 5.1, `withdrawal_reasons`, 006 |
| A2 üçte iki formülü | Kapalı | `majority_formulas.two_thirds_yes`; 013 artık 33'te 21 ve 22'yi sınıyor |
| A3 eşiğin kaynağı | Kapalı | `adoption_threshold_source`; 012 oylama durumu ayırt eder |
| A4 zaman | Kapalı | `enter_article_boundary` 006, 008 ve 012'de açık |
| A5 hata kodları | Kapalı | Sözleşme 11 ile `diagnostic_precedence` aynı sırada; sözleşmedeki her kod listede |
| A6 iki değer | Kapalı | `percentage_floor` 9.1'de, `strict_challenger` 6.3'te tanımlı |
| A7 yaralı hakkının yolu | Kapalı | Sözleşme 9.1, 009; iki Maddenin tutarları `economy.json` `injury_compensation` ile aynı |
| A8 sonraki değişiklik | Kapalı | Sözleşme 9.1 sınamanın `article_snapshot_id` değerine baktığını yazar; 012 kilidi 002'de kalır |
| A9–A12 | Kapalı | Biten teklif `null` olur; alındı kuralı yazıldı; on bir görüntü kimliği tek içerik taşır; beş karakter her oy listesinde var ya da gerekçesiyle dışarıda |
| R2-M1, R2-M2 | Kapalı | Sözleşme 8.3 ve 6.2; `witnesses`, `own_breach_silenced_while`; 003, 011, 014 |
| R2-M3 `article_action` | **Açık** | `SCHEMA.md` 3.7 ve `verify_foundation.py` değişmedi |
| R3-M1 sahte bayrak | Kapalı | Sözleşme 8.1 tablosu; `article_actions[1].detected_by`; 015 `signal_quarry` kapalı, `signal_wary` açık |
| R3-M2 teklifin anı | Kapalı | Sözleşme 5.3 “Ne zaman bakılır”; `crew_proposals.checked_at`. Komşu sıralardaki eksik satır iyi olur listesinde |
| R3-M3 rüşvet kaynakları | **Yarısı açık** | Sözleşme 8.1 ve `bribe_sources` yazıldı; beş komşu alan değişmedi |
| R3-S1 | Kapalı | 013 üçte iki; 014 karşı çıkma, mürettebat teklifi, liman sınırı, sayılmayan söz; 015 `ARTICLE_HARD_GUARD` |
| R3-S2, S3, S4 | Kapalı | Sözleşme 13 girdi tablosu; 8.1 “Oyuncu kişi seçmez”; `witness_unavailable_status` içinde `departed` |
| R3-S5, S6, S7 | Kapalı | Sözleşme 8.2 ve `article_actions[3].evidence`; üç ganimet `display.effect` alanı yalnızca payı yazar; `ballot_refused` |
| R3-S8, S9 | Kapalı | 012 uyarıyı sayar, `ChallengeActivated` yazar; `trust_step_sign`, sözleşme 3, 5 ve 11'deki dört cümle |
| R2-S1 | **Açık, şarta yükseldi** | R3-M3 içinde |
| R3-S10, S11; R2-S7, S11, S12, S13, S14 | **Açık** | Yukarıdaki tabloda |

## What would clear this rejection

1. `SCHEMA.md` 3.7 ve `verify_foundation.py` `article_action` alanını kabul eder (R2-M3).
2. `voyage.json`, `recovery.json`, `politics.json`, iki içerik seçeneği ve `07` komut tablosu sözleşme 8.1'deki rüşvet kuralına uyar (R3-M3).

Paketin 19 dosyası değişmeden kalırsa beşinci tur yalnızca bu alanlara bakabilir. Yeni önekler yazılmalıdır.

## Verdict

**REJECT.**

Aritmetik, oy sayımı, üç eşik, süre sınırları, projeksiyonlar, tanık kuralı, engeller ve kilitli görüntüler doğru. Sözleşme, üç veri dosyası ve on beş kanıt dosyası kendi içinde çelişmiyor; şart olan iki düzeltme onların dışındadır. Yine de onay vermiyorum: kod yazacak kişi rüşvet ve ceza kuralını iki dosyada iki ayrı biçimde bulur. Bu karar yapay zekâ ajanının masa denetimidir. İnsan denemesi yerine geçmez; eğlenceyi ve dengeyi göstermez.

## Earlier round (history)

Üç eski tur da aynı gün, paketin önceki sürümleri üzerinde yapıldı ve **REJECT** ile bitti. Hiçbirinde hesap hatası bulunmadı.

**3. tur.** Önekler: sözleşme `de7115b86c1db4f7`, tanımlar `15469354b21f7121`, kurallar `c01a735406e40943`, tablo `914862cff03c0209`.

| Kod | Ne reddedildi | Neden |
|---|---|---|
| R2-M3 | “Ölçülü ceza” | İçerik biçimi `article_action` alanını reddediyordu |
| R3-M1 | “Önce danışılır” engeli | Kaçan gemiye sahte bayrak göstermek kovalamacayı onaysız başlatıyordu |
| R3-M2 | Mürettebat teklifinin anı | Liman varışının hangi adımında arandığı yazmıyordu; Adalet −2 iken sonuç değişiyordu |
| R3-M3 | “Sandıktan rüşvet çıkmaz” | Devriye ve hâkim kasadan satın alınınca ihlal yazılmıyordu |

**2. tur.** Önekler: sözleşme `3a9c34709d56087a`, tanımlar `8f7d8df845676c2b`, kurallar `b0231f85fcae2a3a`, tablo `914862cff03c0209`.

| Kod | Ne reddedildi | Neden |
|---|---|---|
| R2-M1 | İhlalin tanığı ve alındı alanlar | Tanığın kim olduğunu hiçbir dosya söylemiyordu; 011'de tanık olmayan Mercer alındı alıyordu |
| R2-M2 | Kaptanın sözünün düştüğü süre | “Sonraki 6 vardiya” 15 ya da 16 diye okunabiliyordu |
| R2-M3 | “Ölçülü ceza” | Kullandığı `article_action` alanı içerik biçiminde yoktu |

**1. tur.** Önekler: sözleşme `eb49b2aaf7302f4f`, omurga `34ed06d88da96bad`, kurallar `63622c32f37bc8f8`, tanımlar `573ba19369a59a9f`, tablo `b185408ea96d8a95`.

| Kod | Ne reddedildi | Neden |
|---|---|---|
| M1 | İki Madde kataloğu, iki çatışma tablosu | Hiçbir kimlik ortak değildi ve sonuçlar değişiyordu |
| M2 | Tanımların biçimi | Alan adları sözleşmeden farklıydı, on tanımın sekizinde `enforcement` yoktu |
| M3 | Görüntülerin biçimi | Sözleşme üç alan istiyordu, dosyalarda on vardı |
| M4 | İhlal olgusunun alan adları | `fact_instance_id` ve `definition_id` yoktu |
| M5 | 012'nin başlangıcı | Kuruluşun oluşturamayacağı bir beşliydi |
| M6 | 008'in ikinci teklifi | İlki sonuçlanmadan geçiyordu |
| M7 | 001 ve 003'ün adları | Yanlış kuralı söylüyordu |
| M8 | Kişiler, paylar, gruplar | Mercer kaptandı, serdümen 4 paydı, `cohort.specialists` vardı |
| A1 | Çatışan teklif | Oylamayı turun sonuna kadar kilitleyebiliyordu |
| A2–A12 | On bir belirsizlik | Üçte iki formülü, eşiğin kaynağı, zamanın ilerleyişi, hata kodları, iki tanımsız değer, yaralı hakkının yolu, 012'nin zayıf sınaması, biten teklifin kaydı, kanıtın dağılımı, tekrarlanan kimlikler, Cole ile Rooke'un yokluğu |
