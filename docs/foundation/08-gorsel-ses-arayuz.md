# Görsel, ses ve arayüz

**Tarih:** 2026-12-26
**Yetki:** `By delegated authority on 2026-12-26`. Bağlayıcı üst belge: `00-omurga.md`.
**Kimin için:** çizer, arayüz tasarımcısı, ses tasarımcısı, arayüzü kodlayan kişi.
**Yanındaki dosyalar:**

| Dosya | Ne işe yarar |
|---|---|
| `docs/foundation/arayuz-taslaklari.html` | 15 ekranın gezilebilen taslağı. Çift tıkla, tarayıcıda açılır. İnternet istemez. |
| `prototypes/foundation/ui-tokens.json` | Renk, yazı, boşluk, hareket değerleri ve hesaplanmış karşıtlık oranları. Kod renkleri buradan okur. |
| `docs/foundation/ilk-dilim-varlik-listesi.csv` | İlk oynanabilir dilimin 186 satırlık varlık listesi. |

Bu belge oyun kuralı koymaz. Taslaklardaki sayılar örnektir, ama 26 Aralık 2026'da veri dosyalarıyla tek tek eşlendi: fiyatlar, paylar, olgular, kart metinleri, olay ve sahne seçenekleri dosyalardaki hâliyle durur. Kural ve sayı için `prototypes/foundation/` geçerlidir. İki konuda sahip başka dosyadır, burada yalnızca **nasıl göründüğü** yazar:

- Hangi bilginin kesin, aralıklı, yönü belli veya gizli olduğu: `difficulty.json` içindeki `visibility`.
- Erişilebilirlik ayarlarının adı ve değerleri: `accessibility.json`.

**Kural sınıfı.** `[P]` değişmez, `[T]` denemeyle ayarlanır. İşareti olmayan her sayı `[T]` sayılır.

---

## 1. Yönün özü

**Ad:** Stormlit Atlantic (Fırtına Işığında Atlantik).

**Bir cümle:** Gök neredeyse hep kapalıdır; bulutta tek bir yarık vardır ve ışık yalnızca oradan gelir.

**Ruh.** Islak halat, tuzlu yün, sönmek üzere bir fener. Gemi küçük, deniz geniş, hava yüklü. Kimse poz vermez. İnsanlar iş yaparken durmuş gibidir. Güzellik zenginlikten değil, kötü havada bir an açılan ışıktan gelir.

**Akılda kalacak tek şey: ışık yarığı.**

- Dünyada: buluttaki yarık, kaptanın kalan serbestliğidir. Kraliyet Baskısı arttıkça daralır.
- Arayüzde: aynı ışık rengi yalnızca **şu an seçtiğin şeyi** ve ana düğmeyi gösterir. Başka hiçbir yerde kullanılmaz.

### 1.1 Sütunlar

| Sütun | Çizerken ne demek |
|---|---|
| Işık karardır | Göz önce ışığa gider. Işık, oyuncunun bakması gereken yere düşer. |
| İş gören insanlar | Kahraman pozu yok. El bir ipte, bir kâğıtta, bir topun üstündedir. |
| Az ama okunur | Bir karede bir odak. Silüet gri tonda da anlaşılır. |
| Kayıt kâğıttır | Bağlayıcı olan her şey (defter, Madde, dilekçe) kâğıt üstündedir. Süren her şey koyu yüzeydedir. |
| Şiddet sonuçtan anlatılır | Kopmuş arma, boş ayakkabı, sargı. Yara ve kan gösterisi yok. |

### 1.2 Karşı sütunlar

Bunlardan biri görülürse iş geri döner.

1. Karayip kartpostalı: turkuaz su, parlak güneş, altın sandık parıltısı.
2. Film korsanı: kancalı el, papağan, göz bandı, kafatası süsü.
3. Yanık kenarlı parşömen, kahverengi ahşap çerçeve, süslü altın köşe.
4. Neon parıltı, ışık halesi, mercek patlaması.
5. İnsanı mal gibi gösteren her kare.
6. Donanmayı üniformalı kötü adam ordusu yapan her kare.

### 1.3 Tarih hataları listesi

Çizer ve onaylayan kişi her karede bu listeyi okur.

| Yanlış | Doğru |
|---|---|
| Donanma subayında lacivert üniforma | Resmî subay üniforması 1748'de geldi. 1716–1718'de subay kendi iyi ceketini giyer. |
| Bayrakta kırmızı çapraz (Aziz Patrick haçı) | O çizgi 1801'de eklendi. 1707–1801 birlik bayrağında yoktur. |
| Küçük şalopada dümen simidi | Dümen yekesi (uzun kol) çizilir. |
| Kısa ve şişman karronad topu | Bu tarihte yok. Dört librelik ince uzun toplar çizilir. |
| Bermuda tipi üçgen ana yelken | Good Intent randa (gaff) yelkenlidir: dört köşeli ana yelken, geriye yatık tek direk. |
| Metal uçlu dolma kalem, zarf, kibrit | Tüy kalem, katlanıp mühürlenmiş kâğıt, çakmaktaşı. |
| Nassau'da taş kent | Ahşap baraka, yelken bezinden çadır, bakımsız kale. |

Dümen ve Nassau satırlarının kaynağı `tarih-denetimi.md` içindedir. Top tipi satırı genel bilgidir; M3'ten önce bir tarih okuru bakar. Üniforma, bayrak ve arma satırlarının kaynağı bölüm 17'dedir.

---

## 2. Işık ve hava

### 2.1 Işık kuralları

1. **Tek anahtar ışık vardır.** Açık denizde bulut yarığı, içeride fener. İkisi aynı karede varsa fener yakındakini, yarık uzağı aydınlatır.
2. Yarık her zaman ufka yakındır ve hafif eğiktir (soldan sağa 100 pikselde 9 piksel iner).
3. Yarık arayüzün boş bıraktığı yere konur. Panelin arkasına konmaz.
4. Yarığın altında suda ışık yolu vardır. Işık yolu yarıkla aynı dikey çizgidedir.
5. Yelken, yarığa bakan yanından aydınlanır. Öbür yanı en az iki ton koyudur.
6. Gölge siyah değil, `storm` rampasının en koyu iki tonudur.
7. Şimşek oyunda kullanılmaz. Parlama erişilebilirliği bozar ve ışık yarığının anlamını çalar.

### 2.2 Baskı aşamaları görüntüyü nasıl değiştirir

Değer `pressure.stage` durumundan okunur. Arayüz renkleri **değişmez**; değişen dünyadır.

| Aşama | Yarığın gök içindeki payı | Gök ve deniz | Limanda | Ufukta |
|---|---:|---|---|---|
| Fısıltı | %34 | Yarık geniş, kenarı yumuşak | Herkes işinde | Yelken yok |
| İlan | %25 | Bulut kalınlaşır | Kapıda bir kâğıt asılı (yazısı okunmaz) | Yelken yok |
| Devriye | %17 | Gök bir ton koyu, yağmur başlar | Terazi içeri alınmış, pencereler kapalı | 1 donanma yelkeni |
| Ödül | %10 | Alçak tavan, deniz bir ton koyu | İnsanlar ikişerli konuşur, sana bakar | 2 donanma yelkeni |
| Abluka | %4 | Işık ufukta ince bir çizgi | Rıhtım boş, uzakta iki fener | 3 donanma yelkeni |

Geçiş, liman varışında tek seferde olur; oyuncu bakarken renk kaymaz. Zafer ekranında yarık yeniden %34 açılır. Batma ekranında yarık kapanır. Düşürülme ekranında yarık açıktır, ama başkasının üstüne düşer.

### 2.3 Hava ve saat

| Durum | Görüntü | Kural bağı |
|---|---|---|
| Sakin | Kısa dalga, yelken gevşek | `calm` |
| Sağanak | Eğik yağmur, ufuk çizgisi kaybolur | `storm` |
| Sis | Orta uzaklık silinir, yalnızca silüet | `fog` |
| Sığlık | Su bir ton açılır, dipte koyu leke | `shoals` |
| Hava kararıyor | 8. turdan başlayarak `vfx_night_mask` üç adımda koyulaşır | Savaşın 8–10. turu |

Karanlık hiçbir zaman arayüz yazısının üstüne binmez.

---

## 3. Renk

### 3.1 Arayüz renkleri

Her anlam renginin **tek** anlamı vardır. `[P]`

| Ad | Kod | Değer | Rolü |
|---|---|---|---|
| Katran | `tar` | `#0C151B` | Dünya çerçevesi, en derin zemin |
| Mürekkep | `ink` | `#13222B` | Süren durumun paneli |
| Gece | `night` | `#1C323E` | Seçilmemiş seçenek |
| Fırtına | `storm` | `#2A4654` | Seçili seçenek, çubuk zemini |
| Sis hattı | `line` | `#5F8291` | Yazı olmayan çizgi |
| Sis | `fog` | `#A8BCC0` | İkincil yazı |
| Tuz | `salt` | `#EAF0EA` | Ana yazı |
| **Işık yarığı** | `light` | `#FFF0BE` | Odak, seçim, ana düğme. Başka hiçbir şey. |
| **Pirinç** | `brass` | `#E8B04A` | Yalnızca Kaptanın Payı ve saklı kese |
| **Bakır pası** | `verdigris` | `#74C4AB` | Yalnızca ortak kasa ve ihtiyat |
| **Köpük** | `foam` | `#9CD2E2` | Kazanç veya senin lehine; yanında hep + ya da söz |
| **Kökboya** | `madder` | `#F4968A` | Kayıp veya aleyhine; yanında hep − ya da söz |
| **Bakkam** | `logwood` | `#C0ABE2` | Yalnızca Kraliyet Baskısı |
| Tuzlu kâğıt | `paper` | `#D3DBD0` | Bağlayıcı kayıt |
| Eski kâğıt | `paper_dim` | `#BCC7BB` | Kâğıttaki seçenek |
| Kâğıt mürekkebi | `paper_ink` | `#14222B` | Kâğıtta ana yazı |

Kâğıt üstünde anlam renklerinin koyu eşleri kullanılır (`paper_brass`, `paper_verdigris` ve öbürleri). Adlar dönemin boya ve metalleridir: kökboya kırmızı, bakkam mor boya ağacıdır.

Kırmızı ve yeşil karşıt çift olarak kullanılmaz. Kazanç mavi, kayıp kırmızıdır.

**Hazır takımlar.** Beş anlam renginin üç takımı vardır: standart, kırmızı-yeşil güvenli, mavi-sarı güvenli. Yüksek karşıtlığın koyu ve açık zeminli iki biçimi vardır. Hepsinin değeri `ui-tokens.json` içindedir.

**Hesap sonucu.** Dosyada 212 çift hesaplanmıştır ve hepsi sınırını geçer:

| Takım | Çift | Sınır | En düşük yazı oranı |
|---|---:|---:|---:|
| Standart | 57 + 5 kart simgesi | 4,5 | 4,55 |
| Yüksek karşıtlık, koyu | 55 | 7 | 7,78 |
| Yüksek karşıtlık, açık | 55 | 7 | 8,24 |
| İki renk takımı | 40 | 4,5 | 4,55 |

Renk körlüğü de hesaplandı. Standart takımda mavi-sarı körlüğünde pirinç ile kökboya, kırmızı-yeşil körlüğünde bakkam ile köpük birbirine yaklaşır. Güvenli takımlarda en yakın iki renk arasındaki uzaklık 10'dan 26'ya çıkar. Yine de hiçbir değer yalnızca renkle ayrılmaz: pay mühür, kasa sandık, kayıp eksi işareti taşır. Bunlar hesaptır, insanla sınanmadı.

### 3.2 Dünya renkleri

Dünya katmanı yalnızca `ui-tokens.json` içindeki `world_ramps` listesini kullanır: 18 rampa, 83 renk. Liste dışı piksel, içe aktarma denetiminde hata verir.

| Rampa | Tonlar (koyudan açığa) | Nerede |
|---|---|---|
| `storm` | `#0F1822 #1B2B3A #2C4357 #476377 #7390A0 #A9BFC4` | Gök, uzak kara, duman |
| `light` | `#8A6A3A #C79A4B #F0CC7A #FFF1C2` | Yarık, ışık yolu, fener, pencere |
| `sea_bahama_banks` | `#0D2630 #164049 #265F64 #478480 #7FB0A0 #BFDCC6` | Bahama Sığlıkları |
| `sea_windward_passage` | `#0A1526 #12243F #1E3C5C #345C7C #5F87A0 #A3BECB` | Rüzgârüstü Geçidi |
| `sea_carolina_coast` | `#141A1B #25302E #3B4941 #5D6A57 #8A9078 #BBBA9B` | Karolina Kıyısı |
| `wood` | `#1A1412 #33231C #543829 #7C563A #A87E55 #D0AE82` | Tekne, güverte, baraka |
| `sail` | `#3B3D3F #6B6A64 #A69F8D #CFC6AE #EDE6D2` | Yelken, çadır, gömlek, sargı |
| `iron` | `#14181C #2A3138 #47525A #6F7B81` | Top, zincir, halat gölgesi |
| `sand`, `leaf` | dosyada | Kıyı ve bitki |
| Dört kumaş | `madder_cloth`, `indigo_cloth`, `ochre_cloth`, `verdigris_cloth` | Giysi, bayrak, tekne boyası |
| Dört ten | `skin_deep`, `skin_brown`, `skin_olive`, `skin_weathered` | Hepsi aynı ışık kuralıyla boyanır |

**Malzeme davranışı.**

- Ahşap: üç ton + kenarda tek piksel açık çizgi. Damar çizgisi her 7–16 pikselde bir.
- Yelken: ışıklı yandan gölgeye beş ton, dikiş izi her 9 pikselde bir.
- Demir: iki ton + tek parlak piksel. Ayna gibi parlamaz.
- Su: en çok dört ton aynı anda. Köpük yalnızca tekne kenarında ve sığlıkta.
- Ten: üç ton + ışık yanında tek açık ton. Koyu ten daha az ayrıntılı çizilmez; ışık yanında aynı sayıda ton alır.

---

## 4. Piksel kuralları

### 4.1 Tuval ve ekran

| Kural | Değer |
|---|---|
| Dünya güvenli alanı | 640×360 piksel. Önemli hiçbir şey bunun dışına çıkmaz. |
| Boyanan tuval | 864×408 piksel. Dışta kalan yer geniş ekranlarda görünür. |
| Büyütme | `S = max(1, floor(min(genişlik/640, yükseklik/360)))`, fiziksel pikselle hesaplanır. Yalnızca tam sayı. |
| Görünen dünya | En çok 864×408, ekran ortasında. Artan yer `tar` rengidir. |

| Pencere | S | Görünen dünya |
|---|---:|---|
| 1280×720 | 2 | 640×360 |
| 1280×800 (Steam Deck) | 2 | 640×400 |
| 1366×768 | 2 | 683×384 |
| 1920×1080 | 3 | 640×360 |
| 2560×1080 | 3 | 854×360 |
| 3440×1440 | 4 | 860×360 |
| 3840×2160 | 6 | 640×360 |

**Arayüz içindeki piksel resimler** (kart resmi, portre jetonu) de tam sayıyla büyür. Tuval genişliği `C`, pencere genişliği `W` ise `k = max(1, floor(4W / 3C))`. Pencere en çok `C × k` olur, artan yer çerçeveye kalır. Bu yüzden her resmin orta dörtte üçü güvenli alandır: 128×84 kart resminde 96×63, 64×64 jetonda 48×48.

### 4.2 Çizgi, küme, noktalama

1. **Dış çizgi:** tam siyah yok. Yakın nesnede malzemenin en koyu tonu, yalnızca gölge yanında. Uzak nesnede dış çizgi yok.
2. **Küme:** en küçük anlamlı küme 2 pikseldir. Tek piksel yalnızca ışık, perçin ve yağmur içindir.
3. **Merdiven:** eğride basamak uzunluğu düzenli artar (1-1-2-3). Karışık basamak düzeltilir.
4. **Noktalama (dithering):** 4×4 Bayer düzeni. Gök, deniz ve büyük ahşap yüzeyde serbest. Yüzde, elde, simgede ve silüet kenarında yasak.
5. **Kenar yumuşatma:** elle, en çok bir ara ton. Yarı saydam piksel yok; saydamlık ya vardır ya yoktur.
6. **Dönme ve küçültme:** motor piksel resmi döndürmez, küçültmez. Uzak gemi ayrıca çizilir.
7. **Yazı:** resmin içinde yazı yoktur. İlan, tabela ve defter satırı karalama olarak çizilir. Okunacak yazı arayüzdedir.

### 4.3 Ölçekler

| Ölçek | 1 metre | İnsan boyu | Good Intent | Nerede |
|---|---:|---:|---|---|
| S | 2,5 px | 4–5 px | 88×66 px | Takip mesafesi, liman açığı |
| M | 5 px | 9 px | tekne 100 px, yelkenle 150×125 px | Top mesafesi, borda borda, deniz vardiyası |
| L | 10 px | 18 px | yalnızca bir parça | Rıhtım insanları |
| Portre | — | büst 160×200 px | — | Konuşma |
| Jeton | — | 64×64 px | — | Liste ve oylama |

Gemi yakınlaşırken S'den M'ye tek karede geçer, arada büyümez.

---

## 5. Gemiler

### 5.1 Good Intent

- Tek direk, geriye yatık. Randa ana yelken, iki ön yelken.
- Her bordada **dört** hafif top, küpeştede altı döner top. Bu çizim kuralıdır, savaş hesabına girmez (`01-dunya-ve-hikaye.md` bölüm 6).
- Bordada ince, açık renk tek çizgi. Süs heykeli yok. Kıçta gemi adı var ama okunmaz.
- Tekrar eden eşyalar: çatlak çan, üç kilitli sandık, para sürtünmesinden parlamış ırgat başı, kamarada asılı lacivert ceket, ambardaki sekiz tıkaç.
- Lacivert ceket hiçbir karede giyilmez ve indirilmez. Tıkaçlar görünür ama kamera onları göstermez; anlamını Cole söyler.

### 5.2 Hasar

| Değer | Görüntü | Ne zaman |
|---|---|---|
| Gövde | `sound` → `worn` → `broken`: kopuk küpeşte, tahta yama, su çizgisi yükselir | %66 ve %33 altında |
| Arma | `full` → `torn` → `dismasted` | %66 altında ve 0'da |
| Tayfa | Güvertedeki figür sayısı 7, 5, 3 | %66 ve %33 altında |

Görüntü sayının yerine geçmez. Sayı her zaman ekrandadır.

### 5.3 Düşmanlar

Silüet önce sınıfı söyler: direk sayısı ve yelken biçimi yeter. 14 düşman **altı** gövde takımından kurulur. İlk sekiz düşmanın dağılımı bellidir:

| Gövde takımı | Varlık | İlk sekiz düşmandan hangileri |
|---|---|---|
| Şalopa | `ship_good_intent_*` + `ship_privateer_kit`, `ship_rival_kit` | Beratlı Şalopa, Rakip Korsan Şalopası |
| Kiralık şalopa | `ship_hired_sloop_*` | Kiralık Donanma Şalopası |
| Snov | `ship_snow_*` | Tüccar Snovu |
| Kıyı gemisi | `ship_coaster_hull` | Silahlı Kıyı Gemisi |
| Üç direkli tüccar | `ship_merchantman_*` + `ship_register_kit` | Silahlı Tüccar Gemisi, Kayıtlı İspanyol Tüccarı |
| Korvet | İlk dilimin varlık listesinde yok; M4'te çizilir | Donanma Korveti |

Fark; boya, yelken, bayrak ve güverte kalabalığından gelir. Sonra yazılacak altı düşman bu altı takımdan birini kullanır, yeni gövde açmaz. Donanma gemisi en düzenli olandır: ip gergin, yelken temiz. Tehdit düzenden gelir, korkunç süsten değil. Kotra ve kırmızı ceketli asker çizilmez: ikisi de bu yılların donanmasında yoktur.

### 5.4 İnsanlar limanda ve gemide

- Karışık ten, yaş ve cinsiyet. Kadınlar iş görür: terazici, tüccar, mavnacı.
- Köleleştirilmiş insanlar mal gibi, arka plan süsü gibi ya da kalabalık dokusu gibi çizilmez. Hikâye gerektiriyorsa yüzü, adı ve işi olan bir kişi çizilir. İskeledeki satış gösterilmez; bakışlardan ve metinden anlaşılır. Bağlayıcı kural: `01-dunya-ve-hikaye.md` bölüm 10.
- Yerli halktan bir kişi yalnızca adı olan bir karakterse çizilir. Yerli düşman çizilmez.

---

## 6. Portreler

### 6.1 Biçim

| Özellik | Değer |
|---|---|
| Büst | 160×200 px, saydam zemin, göz hizası üstten 72. piksel |
| Yer | Konuşmada solda, x 18–178, y 143–343 |
| Jeton | 64×64 px, büstten **yeniden çizilir**, küçültülmez |
| Işık | Sağ üstten. Sol yüz yarısı iki ton koyu. |
| Hareket | Yok. Göz kırpma, nefes, dudak oynaması yok. İfade tek karede değişir, 80 ms geçişle. |
| Bakış | Oyuncuya değil, hafif yana. Yalnızca suçlama ve oylama anında doğrudan bakar. |

Silüet kuralı: beş kişi siyah boyandığında bile ayırt edilir. Onaydan önce bu denenir.

### 6.2 Kişiler ve ifadeler

Ayrıntıların sahibi `02-karakterler.md` ve `characters.json` dosyasıdır. Aşağısı çizerin kısa listesidir.

| Kişi | Silüet | Değişmez eşya | Beş ifade |
|---|---|---|---|
| Mercer | Uzun, ince, omuzları direk gibi düz | Porsun düdüğü, düğümlü çetele ipi | sayarken, bekleyen, hayal kırıklığı, utanç, nadir gülümseme |
| Shaw | Geniş, başı geride, sağ yanını döner | Kolsuz kırmızı yelek, yanağında barut beneği | sırıtan, duymayıp gülümseyen, öfke, top başında, yorgun |
| Baptiste | Dik, dar omuz, elleri önde | Sapsız, köprüsü tel onarımlı yuvarlak gözlük, meşin defter | dinleyen, kuru gülümseme, ameliyatta, soğuk öfke, kâğıdı uzatan |
| Cole | Kısa, eğik, iri elli | Tahta tokmak, kulak arkasında kalem | dinleyen, çocuksu sevinç, kaçamak, karaya bakan, yas |
| Rooke | İnce, yan duran | Kilitli evrak çantası, mürekkepli manşet | hesaplayan, ince alay, yakalanmış, heyecan, utanç |
| Harrow | Dik, geniş, elleri arkada | Bakımlı lacivert ceket, bir düğmesi eksik | sakin otorite, yakalanmış, gurur, yorgun kabul |
| Kaptan | Altı hazır gövde, ortak omuz çizgisi | Sade ceket, seyir defteri | tek ifade: dinleyen |

Kaptanın yüzü duygu göstermez, çünkü kaptanın ne hissettiğini oyuncu bilir. Cinsiyet, ten ve gövde seçimi hiçbir sayıyı değiştirmez.

**Ağır yaralı ve ölü.** Beş kişiden biri vurulunca (`politics.json` `named_crew_state`) jetonunda sargı çizgisi ve soluk ton olur (`wounded`), yanında kaç vardiya sonra döneceği yazar. Büstü değişmez, çünkü görevde olmayan kişi sahneye çıkmaz. Ölen kişi listelerden kalkar. Adı mürettebat panelinin altındaki "Kaybettiklerimiz" satırına, boş sandalye jetonuyla (`absent`) yazılır. Yeni çizim gerekmez.

---

## 7. Kartlar

### 7.1 Savaş kartının yapısı

Kart arayüz katmanındadır. Ölçü 142×226 u; Türkçe uzun adlar için iki satırlık yer vardır.

| Yer | İçerik | Kural |
|---|---|---|
| Üst kenar | Aile rengi, 6 u şerit ve aileye özgü kesik | Aile önce kesikten, sonra renkten anlaşılır |
| Sol üst | Komuta bedeli, tuz renginde daire | En büyük sayı budur |
| Sağ üst | Barut bedeli, simge + sayı | Bedel yoksa hiç çizilmez |
| Resim | 128×84 px piksel resim | Güvenli alan 96×63 |
| Ad | 15 u, en çok iki satır | |
| Metin | 13 u, en çok dört satır | Kesin sayı yazılır; "biraz", "güçlü" gibi söz yok |
| Alt sol | Aile adı | |
| Alt sağ | Sıradaysa sıra numarası | |

| Aile | Kart türü (`archetype`) | Üst kesik | Renk |
|---|---|---|---|
| Yelken | `maneuver`, `evasion` | Sağa yükselen tek eğik | `#8DB4D9` |
| Ateş | `gunnery` | Üç kısa diş | `#E58F5B` |
| Rampa | `boarding` | Ortada tek V | `#DB8093` |
| Gözdağı | `intimidation` | Bayrak kuyruğu | `#E4E2C8` |
| El | `support`, `defense` | Düz | `#A9C66B` |

**Durumlar.** Oynanabilir: düz. Sırada: 14 u yukarı çıkar ve numara alır. Kapalı: çapraz taralı zemin, metnin yerine **neden oynanamadığı** yazılır. Subay kartı: sağ altta kişinin jetonu. Yükseltilmiş: ad yanında çentik. Geçici hasar veya yorgunluk kartı: sol kenarı yırtık, "kalkma koşulu" satırı zorunlu.

**Resim bütçesi.** Bir resim en çok üç karta hizmet eder. Başlangıç destesindeki on ayrı kartın resmi birbirinden farklıdır. İlk dilim 36 kart için 19 resim kullanır. 1.0 hedefi 108 kart için en çok 57 resim.

### 7.2 Madde kartı

Tuzlu kâğıt üstünde. Üstte bölüm adı, altta Maddenin adı (Caslon), sonra tek cümlelik metin, en altta değişen sayılar. Teklif edilen Maddenin üst kenarında kalın kırmızı çizgi vardır. Çiğnenmiş Maddenin yanında tarih ve olay satırı çıkar; kâğıt yırtılmaz, damga basılmaz.

### 7.3 Olay kartı

Ayrı kart resmi yoktur. Olay, dünya sahnesi + eşya + yazı panelinden kurulur. 144 olay; 12 zemin sahnesi ve 48 eşya parçasıyla anlatılır. İki liste de `voyage.json` `event_art` içinde kapalıdır; her olay, mürettebat sahnesi ve toparlanma sahnesi kendi resmini `art` alanında adıyla yazar. Böylece olay eklemek çizer beklemez.

Varlık listesinde on iki sahnenin tek satırı `evt_scene_layouts`, kırk sekiz eşyanın satırları `evt_prop_*` adını taşır; satırların `states` alanı `voyage.json`'daki adları aynen kullanır.

| Kural | Değer `[T]` |
|---|---|
| Eşya kutusu | 64×64 px; sandal, top ve sis kümesi gibi geniş olanlar 96×48 ya da 96×64 px. Dayanak alt orta |
| Ölçek | Yakın plan. Geminin ölçeğine bağlı değildir, sahnenin içindeki eşyayla yarışmaz |
| Olayda yeri | y=236 çizgisinde üç yer: x=180, 80, 280. İlk yazılan eşya ortaya (x=180) konur |
| Mürettebat sahnesinde yeri | Yalnızca ilk eşya görünür: x=146, y=142 çizgisi, büstün üstündeki raf |
| Çizilmemiş eşya | M3 ve M4 yapımında sahne o eşyasız açılır, yer tutucu basılmaz. Sürüm yapımında 48'i de bulunur |

---

## 8. Simgeler

- Izgara 24×24 u, güvenli alan 20×20, çizgi 2 u, uçlar yuvarlak. Vektör.
- 16 u boyda okunmayan simge reddedilir.
- Simge tek başına anlam taşımaz; ilk görüldüğü yerde adı da yazar.
- Dolu simge yalnızca oy ve sikkede kullanılır. Öbürleri çizgidir.
- Savaş sonundaki üç emir, liman takımının `surgeon`, `repair` ve `powder` simgelerini kullanır.

| Takım | Adet | Simgeler |
|---|---:|---|
| Gemi | 6 | gövde, arma, tayfa, hazırlık, erzak, barut |
| Para | 6 | ortak kasa (sandık), Kaptanın Payı (mühür), saklı kese, borç, taşınan ganimet, yaralı alacağı |
| Baskı | 6 | taç ve beş aşama işareti |
| Sütunlar | 4 | terazi, yükselen sikke, alev, pusula |
| Kişiler | 10 | düdük, tokmak-harbi, sargı haçı, keser, tüy kalem; üç grup; kaptan; rakip |
| Bilgi türü | 5 | kesin, tahmini, yönü belli, gizli, değişti |
| Savaş | 35 | çekirdek 10, mesafe 3, niyet 10, durum 12 |
| Siyaset | 9 | söz, tutulan söz, bozulan söz, dert, dilekçe, meydan okuma, üç oy yönü |
| Maddeler | 5 | beş bölüm |
| Liman | 16 | hizmetler ve kaptan işleri |
| Sefer | 15 | beş vardiya sonucu, on rota etiketi |
| Sistem | 12 | ayar, yardım, ses, dil, uyarı, kilit, kapat, geri, sayfa, kayıt, tekrar |

Tuş resimleri ayrıdır: klavye 10, Xbox ve Steam Deck 12, PlayStation 12.

---

## 9. Hareket ve efekt bütçesi

**İlke:** hareket yalnızca neyin değiştiğini gösterir. Süs hareketi yoktur; tek istisna deniz, yağmur ve bulut kaymasıdır.

| Hareket | Süre |
|---|---:|
| Odak | 80 ms |
| Seçim | 120 ms |
| Panel açılması | 180 ms |
| Sayı değişimi | 300 ms |
| Kart sıraya girer | 220 ms |
| Savaşta bir olay | 350 ms, düşman eylemi 500 ms |
| Bir sikke öbeği | 350 ms |
| Oylamada bir kişi | 600 ms |
| Basılı tutma onayı | 700 ms |

| Bütçe | Sınır |
|---|---|
| Savaşta bir turun gösterimi | 1× hızda en çok 7 sn, 2× hızda 3,5 sn |
| Bölüşmenin gösterimi | En çok 4 sn |
| Oylamanın gösterimi | En çok 6 sn |
| Ekranda parçacık | En çok 120 |
| Sarsıntı | En çok 3 dünya pikseli, 200 ms, yalnızca gövdeye isabette |
| Parlama | Saniyede en çok 2, ekranın en çok %25'i |
| Sprite hızı | 8 kare/sn, deniz 6 kare/sn |

- Her onay tuşu süren adımı bitirir. Basılı tutmak bütün gösterimi bitirir. Sonuç aynıdır.
- **Az hareket** açıkken her şey yerinde değişir, 80 ms geçiş kalır. Sarsıntı, parlama, bulut kayması ve paralaks kapanır.
- Hiçbir karar süreyle sınırlı değildir. `[P]`

---

## 10. Dört hedef kare

Bunlar M3'ten önce son kalitede bitirilecek dört karedir. Koordinatlar 640×360 güvenli alandadır. Boyama 864×408 tuvalde yapılır. Arayüzün kapattığı yerler taslak HTML'den alınmıştır.

Her istem taslağının sonuna aynı kuyruk eklenir:

> `pixel art, limited palette, 4x4 ordered dithering in sky and sea only, no text, no lettering, no watermark, no border, grounded 1717 Atlantic setting, overcast, single light source`

Ortak istenmeyenler listesi:

> `tropical postcard, turquoise lagoon, treasure chest, glowing gold, skull decoration, eye patch, parrot, ship's wheel on small sloop, blue naval uniform, red diagonal saltire in flag, lens flare, neon, blood, modern sail, parchment frame`

İstemlerde yaşayan sanatçı adı, oyun adı ve film adı yazılmaz. `[P]`

### 10.1 Deniz vardiyası

| Konu | Karar |
|---|---|
| Amaç | "Karar beni bekliyor ve hava bozuk" duygusu. En sık görülen kare. |
| Kadraj | Ufuk y=158. Good Intent M ölçekte, su çizgisi y=214, ortası x=150. Açık sandal x=292, y=226. |
| Arayüz | Sağda x 356–624 seçenekler. Altta x 16–344, y 242–336 yazı. Bu alanlara ayrıntı konmaz. |
| Işık | Yarık x=192, y=104 çevresinde, geminin arkasında. Işık yolu gemi ile sandal arasından geçer. |
| Palet | `storm`, `sea_bahama_banks`, `sail`, `wood`, dar bir `light`. Giyside tek `indigo_cloth`. |
| Odak | Direğin yarığı kestiği nokta. İkinci bakış: küçük sandal. |
| Okunmalı | Tek direkli küçük gemi, sandaldaki dört kişi, birinin yatar hâli, ufukta Devriye aşamasının tek donanma yelkeni. |

İstem taslağı:

> `Wide view of a small single-masted gaff-rigged sloop with a raked mast under a heavy grey storm sky at dawn, seen from the side at middle distance on the left third. One narrow slanted gap of pale gold light in the cloud directly behind the mast. A thin light path on dark green-grey water. A tiny open boat with four people to the right of the sloop. Large quiet empty sea on the right side.`

Elle temizlik:

- [ ] Direk tek, randa yelken dört köşeli, top kapağı dört
- [ ] İpler elle yeniden çekildi, boşa giden ip yok
- [ ] Yelken ışığı yarık yönünden
- [ ] Sağ yarıda dikkat çeken leke yok
- [ ] Bütün pikseller palette; yarı saydam piksel yok
- [ ] Gri tonda bakıldı, gemi okunuyor

### 10.2 Liman

| Konu | Karar |
|---|---|
| Amaç | "Burada kural yok, iş var." Nassau, Devriye aşaması. |
| Kadraj | Ufuk y=150. Baraka sırası y 130–172, rıhtım y 172–205. Solda tepede bakımsız kale. Good Intent S ölçekte, x=520. |
| Arayüz | Solda x 16–204 iş listesi. Altta x 216–624, y 213–336 iki panel. |
| Işık | Yarık x=470, y=90. Barakalar arkadan aydınlanır, ön yüzler gölgede. Üç pencerede fener. |
| Palet | `wood`, `sail`, `sand`, `storm`. Giysi rengi en çok dört. |
| Odak | Terazi başındaki kalabalık, x=300. İkinci bakış: gemi. |
| Okunmalı | Baraka ve çadır karışımı, boş topların baktığı kale, çalışan insanlar, bayraksız tekneler. |

İstem taslağı:

> `Early 18th century makeshift harbour town on low sandy ground: plank shacks with gabled roofs, tents of old sailcloth, barrels and rope on a sand landing, a neglected small stone fort on a low ridge at left, many small sloops at anchor without flags. Working people carrying and weighing goods, women and men, mixed ages. Heavy storm sky, one gap of pale gold light behind the anchored masts at right.`

Elle temizlik:

- [ ] Baraka cepheleri düz tahta; yuvarlak kulübe yok
- [ ] Hiçbir bayrak yok
- [ ] İnsanların hepsinin yaptığı iş belli; kimse zincirli, kimse satılık değil
- [ ] Kale küçük ve bakımsız
- [ ] Tabela ve kâğıtta okunur harf yok
- [ ] Altta ve solda arayüz alanı sakin

### 10.3 Savaş

| Konu | Karar |
|---|---|
| Amaç | Mesafe ve niyet bir bakışta anlaşılır. |
| Kadraj | Ufuk y=150. Sen solda x=196, düşman sağda x=452, su çizgisi y≈214. Aralarında en az 90 piksel boş su. |
| Arayüz | Üstte üç panel, y 34–136. Altta kartlar ve emir sırası, y 216–336. Boş kalan şerit: x 140–490, y 110–216. |
| Işık | Yarık iki geminin arasında, x=326, y=126. İki yelken de iç yandan aydınlanır. |
| Palet | `sea_*` koyu yarısı, `sail`, `wood`, `storm`. Ateş anında `light`. |
| Odak | Namlu dumanının iki gemi arasındaki şeridi. |
| Okunmalı | Kim solda, kim sağda; bordalar; yırtık yelken; güvertedeki adam sayısı. |

İstem taslağı:

> `Side view of two early 18th century single-masted sloops facing each other across open water at gun range, left ship seen from its side with four small guns, right ship with the same rig and a red-striped hull. Low drifting gun smoke between them. Dark storm sky with one narrow gap of pale gold light on the horizon exactly between the ships. Calm composition with empty upper corners.`

Elle temizlik:

- [ ] İki gemi aynı ölçekte (5 px = 1 m) ve aynı su çizgisinde
- [ ] Duman hedefin en az yarısını açık bırakır
- [ ] Hasar parçaları ayrı katmanda
- [ ] Güvertede yüz ayrıntısı yok, 9 piksel figür
- [ ] Köşeler sakin
- [ ] Kan, düşen insan yok

### 10.4 Mürettebat konuşması

| Konu | Karar |
|---|---|
| Amaç | Karşında bir çalışan değil, hesap soran bir insan var. Baptiste. |
| Kadraj | Büst x 18–178, y 143–343. Fener x=112, y=70. Solda ahşap duvar, arkada tek pencere. |
| Arayüz | x 195–445 söz ve cevaplar, x 457–624 kişi dosyası. |
| Işık | Fener yukarıdan ve önden. Penceredeki yarık yalnızca gözlük camında küçük bir parıltı bırakır. |
| Palet | `wood` sıcak yarısı, `skin_deep`, `iron` (siyah yelek), `wood` (önlük), `sail` (gömlek), tek `light`. |
| Odak | Gözler. İkinci bakış: ellerin tuttuğu küçük defter. |
| Okunmalı | Orta yaşlı, şakakları kır, dik duran, eğitimli bir adam. Yorgun ama ezik değil. |

İstem taslağı:

> `Bust portrait of a dark-skinned surgeon in his forties, grey at the temples, upright and composed, round nose spectacles without side arms, the bridge mended with wire, well-cut black waistcoat under a plain brown apron, white shirt, holding a small leather notebook in clean hands. Lantern light from above, plank wall behind him, small stern window with a sliver of storm light. Calm, attentive, slightly tired expression. Eyes directed slightly to the side.`

Elle temizlik:

- [ ] Ten en az dört ton, ışık yanında ayrıntı kaybı yok
- [ ] Gözlük, el ve parmak sayısı elle yeniden çizildi
- [ ] Beş ifade aynı omuz ve boyun üstünde
- [ ] Yüzde noktalama yok
- [ ] Giyside kan yok; önlük temiz
- [ ] Siyah silüet öbür dört kişiden ayrılıyor
- [ ] `02-karakterler.md` ile eşya eşya karşılaştırıldı

---

## 11. Varlık hattı

### 11.1 Adımlar

| # | Adım | Çıktı | Kim onaylar |
|---:|---|---|---|
| 1 | Kısa tarif | `brief` satırı: ne, nerede, hangi durumlar | Sanat yönetmeni |
| 2 | Kaynak toplama | Kaynak listesi ve lisansı | Yapımcı |
| 3 | Gri ton küçük eskiz, en az üç | 160×90 px, renksiz | Sanat yönetmeni |
| 4 | Yapay zekâ taslağı (izinliyse) | Ham çıktı + istem + tohum | — |
| 5 | Elle yeniden çizim | Aseprite, Krita veya Inkscape kaynağı | — |
| 6 | Renk ve küme denetimi | Palet denetimi geçti | Betik |
| 7 | Durum ve hareket kareleri | Katmanlı kaynak | — |
| 8 | Gerçek ekranda deneme | 1280×800 ve 1920×1080 ekran görüntüsü | Arayüz sorumlusu |
| 9 | Tarih ve hassasiyet okuması | Liste işaretlendi | Anlatı sorumlusu |
| 10 | Dışa aktarma ve manifest | PNG veya SVG + manifest satırı + `storage` kararı (Bölüm 11.2) | Teknik sanat |

**Yapay zekâ kuralı.** Onaylı araçlar `DEC-ART-001` içindedir: Scenario Max ile FLUX.2 veya Retro Diffusion. Çıktı **taslaktır**; doğrudan oyuna girmez. Oyun çalışırken hiçbir görsel üretilmez. Ses ve müzikte üretken yapay zekâ kullanılmaz. Gerçek bir kişinin yüzü, yaşayan bir sanatçının adı ya da başka bir oyunun görüntüsü girdi olarak verilmez. `[P]`

**Elle iş ölçüsü.** Yüz, el, silüet, ip ve bayrak her zaman elle yeniden çizilir. Onay için kaynak dosyada en az bir elle çizilmiş katman bulunur ve `human_work_notes` alanı boş kalmaz.

### 11.2 Klasör ve ad

**Depo herkese açıktır ve öyle kalacaktır** (proje sahibinin kararı, 26 Aralık 2026). Depoya konan her dosya dünyaya dağıtılmış sayılır. Bu yüzden dosyalar iki yerde durur.

```text
DEPO (herkes görür)
art/records/<asset_id>.kaynak.md                  kaynak ve lisans kaydı
art/records/licences/<lisans>_<tarih>.txt         lisans metninin o günkü kopyası
game/assets/<tür>/<asset_id>__<durum>[_<kare>].<png|svg|ogg|wav|ttf>
game/assets/placeholder/<tür>.<png|ogg|wav>       yer tutucu
game/assets/manifest.json

ÖZEL KLASÖR (depo dışında; yolu TCS_PRIVATE_ASSETS değişkeninde)
source/<tür>/<asset_id>.<aseprite|kra|svg|wav>    katmanlı kaynak
ai_drafts/<asset_id>/<tarih>_<sıra>.png           oyuna girmez
licensed/<tür>/<asset_id>__<durum>[_<kare>].<ogg|wav|png|ttf>
```

| Dosya | Yeri | Depoda kalan |
|---|---|---|
| Katmanlı çizim kaynağı, yapay zekâ taslağı | Özel klasör, her zaman | Kaynak kaydı ve SHA-256 |
| Temizlenmiş çizim çıktısı | Lisansı ve sözleşmesi herkese açık dağıtıma izin veriyorsa depo; vermiyorsa özel klasör | Depodaysa dosyanın kendisi, değilse manifest satırı |
| Kütüphaneden alınan ses | Özel klasör, her zaman | Manifest satırı, lisans kaydı, SHA-256 |
| Bestecinin müziği | Özel klasör, her zaman | Aynı |
| Kendi ses kaydımızın çıktısı | Depo. Ham kayıt özel klasörde | Dosyanın kendisi |
| OFL lisanslı iki yazı tipi | Depo, lisans metniyle birlikte | Dosyanın kendisi |
| Ticari yazı tipi | 1.0'da yoktur. Girerse özel klasör | Manifest satırı, lisans kaydı, SHA-256 |

- **Oyun özel klasör olmadan da derlenir ve açılır.** Eksik her dosyanın yerine türünün yer tutucusu geçer: görselde düz renk üstünde `asset_id`, seste sessizlik. Sürüm yapımı yer tutucuyla çıkmaz. Kurallar `07` TK-12'dedir.
- Özel klasör git'te olmadığı için yedeği ayrıca alınır: haftada bir, iki ayrı şifreli diske. Disklerden biri evin dışında durur.

- Ad küçük harf, alt çizgi, İngilizce. Örnek: `chr_baptiste_bust__cold_anger.png`, `ship_snow_rig__torn_03.png`.
- `_final`, `_new`, `_latest`, sürüm numarası ve kişi adı yasaktır.
- Piksel PNG: kayıpsız, en yakın komşu süzgeci, mipmap kapalı. Dayanak noktası gemide su çizgisinin ortası, figürde ayak altı, büstte alt orta.
- Ses: kaynak 48 kHz 24 bit WAV. Oyunda müzik ve ortam OGG, kısa sesler WAV.

### 11.3 Manifest alanları

| Alan | Anlamı |
|---|---|
| `asset_id`, `type`, `states`, `size_px` | Listedekiyle aynı |
| `status` | `brief`, `draft`, `cleanup`, `review`, `approved` |
| `owner`, `approver` | İki farklı kişi |
| `storage` | `public`: çıktı depodadır. `private`: çıktı özel klasördedir, depoda yalnızca bu satır durur |
| `source_path`, `export_paths`, `sha256` | Kaynak ve çıktı. Özel klasördeki dosyanın yolu o klasöre göre yazılır; özeti yine zorunludur |
| `license`, `contract_ref`, `license_record` | Lisans adı, sözleşme numarası, `art/records/` altındaki kayıt. Sözleşmenin kendisi depoya girmez |
| `public_redistribution` | `true` ya da `false`. `false` ise `storage` `private` olmak zorundadır |
| `ai_used` | `none`, `draft_only` |
| `ai_tool`, `ai_model_version`, `ai_prompt_file`, `ai_seed`, `ai_inputs` | `draft_only` ise zorunlu |
| `human_work_notes`, `human_minutes` | Elle ne yapıldı |
| `history_checked_by`, `sensitivity_tags` | `slavery`, `colonial_violence`, `coercion`, `medical` |
| `localization_impact` | İçinde yazı varsa `blocked` |
| `store_disclosure` | `none` veya `pre_generated_ai` |

`license` ya da `ai_used` boşsa sürüm yapımı durur. `storage` değeri `private` olan bir satırın dosyası depoda bulunursa CI kalır. Steam, oyuncunun gördüğü üretilmiş içeriğin mağaza formunda bildirilmesini ister; `store_disclosure` alanı o formu doldurmak içindir. Formun güncel metni gönderimden hemen önce yeniden okunur.

---

## 12. Arayüz dili

### 12.1 İki malzeme

- **Katran yüzey** (koyu): süren durum ve kararlar. Sağ üst köşesi 14 u kesik.
- **Tuzlu kâğıt** (açık): bağlayıcı kayıt. Hesap defteri, Maddeler, dilekçe, harita, tur özeti. Sağ alt köşesi 18 u kesik.

Oyuncu yüzeye bakınca "bunu hâlâ değiştirebilirim" ile "bu yazıldı" ayrımını görür. Gölge, yuvarlak köşe, ahşap çerçeve ve süs çizgisi yoktur.

### 12.2 Kesinlik dili

Her ekranda aynı beş işaret kullanılır. `[P]`

| Bilgi | Görünüş | Örnek |
|---|---|---|
| Kesin | Kalın sayı | **−4** |
| Tahmini | "yaklaşık" sözü ve altı kesik çizgili **aralık**; tek sayı değil | yaklaşık 280–420 |
| Yönü belli | Ok ve bir söz, sayı yok | Mercer ↑ yaklaşır |
| Gizli | Taralı kutuda "bilinmiyor" | bilinmiyor |
| Değişecek | Eski sayı, küçük üçgen, yeni sayı | 13 ▸ **9** |

Kurallar:

1. Tahmin hiçbir zaman tek sayı yazılmaz.
2. Oyuncunun var olduğunu bildiği gizli bilgi atlanmaz; satırı durur, değeri "bilinmiyor" olur. Oyuncuya **hiç ulaşmamış** bir söylenti veya sır ise sezdirilmez.
3. Olay, sahne ve dilekçede bir kişinin güveninin yalnızca yönü yazılır. Sayı seçimden sonra çıkar. Bölüşme ve oylamada güven etkisi sayıyla yazılır.
4. Rastgelelik varsa olası sonuç sayısı yazılır: "3'te 2 senin."
5. Karakter yorumu tırnak içinde ve Caslon ile, oyunun gerçeği düz yazı tipiyle verilir. İkisi aynı satıra girmez.
6. Kapalı seçenek, 7. maddedeki durumlar dışında, gizlenmez. Taralı durur ve tek cümleyle nedeni yazar. Ret kodlarının metni bu cümledir.
7. **İki istisna gizlidir.** Sağlanmayan koşulları arasında bir hikâye bayrağı (`flag.*`) ya da bir kişinin sağ ve görev başında olması (`alive.*`) bulunan seçenek hiç gösterilmez; rolündeki kişi (`needs_role`) yoksa da gösterilmez. Kapalı göstermek, oyuncunun yaşamadığı bir olayı ele verirdi. Yeri boş kalmaz, liste yukarı toplanır. Projeksiyon bu seçeneği arayüze zaten vermez (`07` TK-10).

### 12.3 Sabit düzen

| Yer | İçerik |
|---|---|
| Üst şerit, sol | Yer ve zaman |
| Üst şerit, orta | Gemi değerleri **veya** dört sütun. Ekran seçer; oyuncu H ile çevirir |
| Üst şerit, sağ | Ortak kasa, Kaptanın Payı (eşiğe göre çubuk), Baskı. Tur ekranlarının hepsinde durur; özet ve ayarlarda yoktur |
| Alt şerit | O ekranda çalışan tuşlar. Kullanılan aygıta göre resim değişir |
| Orta | Bir ana soru, bir ana düğme |

Gemi değerleri: köken, liman, harita, vardiya, ganimet, hesap kapatma. Sütunlar: bölüşme, sohbet, dilekçe, oylama, Maddeler. Savaşta orta bölmede hazırlık, barut ve ganimet bütünlüğü durur, çünkü öbür değerler yan panellerdedir.

### 12.4 Yazı

| Aile | Yer | Lisans |
|---|---|---|
| **Libre Caslon Text** | Başlık, söylenen söz, Madde metni, günlük | OFL |
| **Atkinson Hyperlegible Next** | Sayı, kural, düğme, etiket, ayar | OFL |

Caslon, döneme yakın bir İngiliz harf ailesinin soyundandır; kumpanyanın sesi odur. Atkinson okunurluk için tasarlanmıştır; oyunun gerçeği odur. "Sade yazı tipi" ayarı Caslon'u tamamen kaldırır.

- Birim `u`: 1280×720 pencerede 1 piksel. 1080p'de 1,5 piksel.
- En küçük yazı 13 u; 1080p'de 19,5 piksel eder. Açıklama metni 15 u (22,5 piksel), gövde 16 u (24 piksel). Başvurulan PC alt sınırı 18 pikseldir. Kılavuz boyu, aşağı uzanan harfin dibinden yukarı uzananın tepesine ölçer; bu ölçüm gerçek yazı tipiyle M3-06'da yapılır.
- Ölçek adımları: %100, 115, 135, 150, 175, 200. **%135 "uzaktan oynuyorum" seçeneğidir**; en küçük yazıyı 1080p'de 26 piksele çıkarır.
- Satır en çok 70 karakter. Sola dayalı. Tablo sayıları sağa dayalı ve eşit genişlikte.
- Tamamı büyük harf etiket yok. Türkçe `i/İ` ve `ı/I` dönüşümü yazılımla değil, metin dosyasında yapılır.
- Metin uzunluğu payı: her kutu, Türkçe ve İngilizce metnin uzun olanından %20 fazlasını kaldırır.

### 12.5 Büyük yazıda düzen

| Ölçek | Düzen |
|---|---|
| %100–135 | Yan yana sütunlar |
| %150–200 | Tek sütun ve sayfalar. LB/RB veya Tab sayfa değiştirir |

%200'de hiçbir bilgi kaybolmaz, hiçbir ekran iki yönde kaydırılmaz.

| Ekran | %150 üstünde sayfalar |
|---|---|
| Savaş | El, Durum, Niyet. Niyetin tek satırlık özeti her sayfada durur |
| Bölüşme | Tutum, Paylar, Defter |
| Oylama | Taraflar, Neden, Son söz |
| Liman | İşler, Ayrıntı, Kalkış |
| Harita | Rotalar, Ayrıntı, Harita |
| Dilekçe | Cevaplar, Kanıt, Bugünkü oy |
| Maddeler | Teklif, Yürürlükteki, Oy |

Örnek: taslaktaki "Büyük yazı" ekranı.

### 12.6 Girdi

| İş | Klavye | Kumanda |
|---|---|---|
| Gez | Oklar | Sol çubuk veya yön tuşları |
| Seç, onayla | Enter | A |
| Geri, kapat | Esc | B |
| Neden değişti? | W | Y |
| Ekranın hızlı işi (savaşta turu oyna) | R | X |
| Sayfa değiştir | Tab, Shift+Tab | LB, RB |
| Gemi veya sütunlar | H | Görünüm |
| Terim açıklaması | F1 | Sol tetik |
| Duraklat | Esc (en üst ekranda) | Menü |

- Bütün tuşlar değiştirilebilir. Fare her yerde çalışır, hiçbir yerde zorunlu değildir.
- **Odak kaybolmaz.** Ekran açılınca ilk anlamlı seçenekte durur. Pencere kapanınca eski yerine döner.
- **Odak = önizleme, onay = seçim, basılı tutma = geri dönülmez.** Basılı tutma iki biçimde gelir. **Doğrudan:** denize açılmak ve paraları dağıtmak. **Onay kutusunun içinde:** oylamayı başlatmak, bayrak indirmek, saklamak, Madde oylatmak, hesabı kapatmak, turu silmek. Kutu üç satırda ne olacağını sayar, ilk odak "Vazgeç"tedir ve hiçbir ayarla kapatılamaz. "İki kez bas" ayarı basılı tutmanın yerine geçer; hiçbir iş basılı tutmayı zorunlu kılmaz.
- Odaklanan her öğenin ekran okuyucuya okunacak bir cümlesi vardır: ad, değer, değişim, kapalıysa neden.

---

## 13. Ekran ekran

Her ekranın **tek** ana sorusu vardır. Taslakta bir ekran açıkken N tuşu bu bilgiyi gösterir.

| Ekran | Oyuncunun sorusu | Kesin | Tahmini | Gizli | Ana eylem |
|---|---|---|---|---|---|
| Ana menü | Kaldığım yere mi döneyim? | Son turun yeri, vardiyası, bekleyen karar | — | — | Devam et |
| Yeni tur | Kim olarak başlıyorum? | Geçmiş, hırs, eşik, zorluk farkları | — | — | Tura başla |
| Köken* | Hangi borçla kaptan oluyorum? | Sütun ve para etkisi | Güvenin yönü | Sonraki köken kararı | Bir seçenek seç |
| Kurucu Maddeler | Hangi kuralla başlıyoruz? | Beş Maddenin metni ve sayısı | — | — | İmzala |
| Satış | Neyi satıyorum, bugün bölüşecek miyiz? | Limanın talebi, vadesi gelen borç ve tazminat, bölüşmeye kaç sekizlik kaldığı | Satılmamış yükün değeri | — | Bölüşmeye geç; hesap bölünemiyorsa satışı bitir |
| Liman* | Kalkmadan önce neyi düzeltmeliyim? | Fiyat, sınır, sonuç, iş hakkı, tutuklanma yüzdesi, kalkış koşulu | Yükün satış aralığı | Görüşmede ne isteneceği | Rota seç |
| Harita* | Bu sefer neyi göze alıyorum? | Süre, erzak, karşılaşma yüzdesi, yol etiketleri, gidişin bedeli | Kazanç aralığı | Vardiyaların sırası | Denize açıl |
| Vardiya olayı* | Kimi veya neyi feda ederim? | Kaynak, para, Baskı, sütun; kim gördü | Güvenin yönü | Devamı ("Bunun devamı olabilir") | Bir seçenek seç |
| Sakin vardiya | Bu boşluğu neye harcıyorum? | Her emrin bedeli ve sonucu | — | — | Bir emir ver veya vardiyayı bitir |
| Gözlem | Bundan ne öğrendim? | Tek bir doğru bilgi | — | — | Devam |
| Temas | Bu gemiye bulaşayım mı? | Bayrak, boy, değer sınıfı | Gövde ve tayfa aralığı | Yük, Direnç (tanıma 1'de) | Emir ver |
| Savaş* | Bu tur neyi kazanıp neyi göze alıyorum? | Kural kitabı bölüm 12'nin tamamı; beş kişiden birinin vurulacağı kayıp sınırı ve yaklaşınca o kişinin adı | Limandaki satış değeri | Sonraki niyetler, destenin sırası | Turu oyna |
| Savaş sonu | Önce neye el atalım? | Kayıp, yaralı, harcanan, siyasi olgular; vurulan kişinin adı ve kaç vardiya yatacağı; üç emrin her birinin etkisi | — | — | Bir emir ver; emir gerekmiyorsa ganimete geç |
| Ganimet* | Bu gemiyle ne yapacağız? | Masraf, gemiyi götürecek adam, Baskı ve sütun etkisi, kapalı kararın nedeni | Yükün ve geminin satış aralığı | Kesin fiyat | Dört karardan birini ver |
| Kart teklifi | Desteme bunu katmalı mıyım? | Kart, deste sayısı, 26 sınırı | — | — | Al veya geç |
| Bölüşme* | Herkesin önünde kendime ne ayırıyorum? | Her sayı, kesenin sınırı | — | — | Paraları dağıt |
| Rooke'un bedeli | Bu sayfa kapalı kalsın diye ne veririm? | Bedel, süre, iki cepte ne olduğu, susma koşulu, ödenince ve ödenmeyince ne olacağı | — | — | Öde ya da reddet |
| Mürettebat paneli | Kim nerede duruyor? | Güven, sütun, sunulmuş dert, söz, süre, ağır yaralının döneceği vardiya | Grubun kayma yönü; "aklında bir şey var" | — | Birini aç |
| Sohbet* | Bu kişiye ne borçlanıyorum? | Kaynak etkisi, sözün içeriği ve süresi | Güvenin yönü | — | Cevap ver |
| Dilekçe* | Karşılamazsam kim karşıma geçer? | Kanıt, süre, imza, bugünkü oy | Oy aralığı, güvenin yönü | — | Cevap ver |
| Meydan okuma uyarısı | Oylamaya kadar neyi düzeltebilirim? | Kalan vardiya, oy dağılımı, sebep dert | Oy aralığı | — | Devam |
| Oylama* | Kimi ikna edersem kalırım? | Ağırlık, puan, her satır, çoğunluk | — | Kararsızın son adımı | Oylamayı başlat |
| Maddeler* | Hangi kuralla yaşıyoruz? | Eski ve yeni metin, sayı, evet ve hayır | — | — | Oylat |
| Toparlanma | Hangi bedelle kurtuluyorum? | En az iki çıkış ve bedeli | Süre aralığı | — | Bir çıkış seç |
| Hesap kapatma* | Şimdi mi, bir sefer daha mı? | Kapanış hesabı, fazladan seferin bedeli, dört çıkış | Beklenen ek pay | Son seferin ayartması | Hesabı kapat |
| Özet* | Bu tur neden böyle bitti? | Her şey | — | — | Yeni tura başla |
| Ayarlar* | Oyunu bana nasıl uydururum? | Anında örnek | — | — | Değiştir |
| Duraklat | Ne yapıyordum? | Bekleyen karar, son üç olay | — | — | Devam et |

`*` işaretli ekranların taslağı HTML dosyasındadır. Öbürleri aynı parçalardan kurulur:

- **Temas:** savaş ekranının yan panelleri ve vardiya ekranının seçenekleri.
- **Toparlanma:** vardiya ekranının aynısı.
- **Mürettebat paneli:** kişi dosyasının beşli listesi.
- **Satış:** liman ekranının sol listesi ve bölüşme ekranının defteri. Limana varınca liman işlerinden önce açılır (`07` TK-03, `PortAccountPending`).
- **Savaş sonu:** ganimet ekranının kâğıdı ve vardiya ekranının seçenekleri, arkada cerrah köşesinin savaş sonrası hâli. Emirlerin adı, cümlesi ve sayısı `voyage.json` `aftermath_orders` içindedir. Bir şey değiştirmeyecek emir kapalı durur ve nedeni yazar. Kısa kovalamacadan sonra, bir de gemi sağlam ve ağır yaralı yokken, emir sorulmaz.
- **Rooke'un bedeli:** sohbet ekranının aynısı. Rooke'un `calculating` büstü, tek cümlesi ve iki düğme (`system_texts.json` `division.concealed` ve `concealed_answers`). “Öde” düğmesi bedelin hangi cepten çıkacağını sorar: Kaptanın Payı ya da saklanan kese. Yetmeyen cep kapalı durur. Reddedersen süre işler; o sürede aynı düğme kaptanın kendi hesabında da durur.

**Beş kişiden biri vurulunca** yeni ekran açılmaz. Kural `politics.json` `named_crew_state`, cümleler `system_texts.json` `combat` ve `named_crew` içindedir.

| Nerede | Ne görünür |
|---|---|
| Savaş | Sınır, Tayfa değerinin açıklamasında hep yazar. Kayıp yaklaşınca niyet panelinin altında tek satır çıkar ve kişinin adını söyler |
| Savaş sonu | Emirden önce tek satır: kim, kaç vardiya. Ölümde önce kişinin kendi kayıp metni, ardından `named_crew.dead` |
| Bölüşme | Ağır yaralının öbeği durur, jetonu sargılıdır. Ölenin öbeği bir sonraki hesapta kalkar |
| Oylama, Madde oyu | "Oy kullanamıyor" satırı, nedeniyle |
| Döndüğü vardiyanın başı | `named_crew.recovered` |

**Üç bitiş.** Özet ekranı aynıdır, dünya değişir. Zafer: yarık açık, gemi limanda. Battı: su altından bakış, çan bir kez çalar, metin "Battı" yazar. İndirildi: ana güverte, ışık yeni kaptanın üstünde. Kaybeden oyuncuya alay eden metin yazılmaz.

**Boş, bekleyen ve hatalı durumlar.**

| Durum | Ne yazar |
|---|---|
| Bölüşecek para yok | "Bölüşmek için en az {threshold} sekizlik gerekir. Para ortak kasada kalır." Sayı o günkü toplam paydır |
| Söz yok | "Açık söz yok." |
| Kayıt bozuk | "Son kayıt okunamadı. Bir önceki kayıt açıldı: Sefer 3, vardiya 1." |
| Yetersiz kaynak | "Barut yetmiyor: 2 gerekiyor, 1 var." |

Hata metni ne olduğunu ve ne yapılacağını söyler. Özür dilemez.

---

## 14. Bölüşme ekranı

Oyunun kimliği iki ekrandır; birincisi budur. Sahne ırgat başıdır: yuvarlak, paradan parlamış tahta. Herkes çevresindedir.

### 14.1 Yerleşim

| Bölüm | İçerik |
|---|---|
| Sol, kâğıt | **Hesap defteri.** Yukarıdan aşağı tek yol: satış, kesinti, borç, tazminat, kalan, ihtiyat, donatım, bölüşülecek, pay başına değer, artan. Sıra defterin kendi sırasıdır (`04` Bölüm 2.1) |
| Orta, ırgat başı | **Dokuz öbek.** Üç grup, beş kişi, sen. Üstünde güven değişimi, altında tutar, pay sayısı, ad |
| Orta alt | Tek cümle, Kaptanın Payı ve ortak kasanın eski ve yeni değeri |
| Alt | **Dört tutum** ve seçilen tutumun alt seçeneği |
| Sağ alt | Paraları dağıt, basılı tutarak. "Sakla" seçiliyse önce onay kutusu |

Sikke resminin değeri `ceil(dört tutumdaki en büyük öbek / 22)` sekizliktir, ekran açılınca bir kez hesaplanır ve köşede yazar. Tutum değişince ölçek değişmez; öbekler karşılaştırılabilir kalır ve ekrana sığar.

### 14.2 Davranış

1. Ekran "Harfiyen böl" önizlemesiyle açılır, ama hiçbir şey onaylanmış değildir.
2. Odak bir tutuma gelince masa hemen değişir: sikke öbekleri, defter satırları, güven işaretleri, iki kasa. Farklar + ve − ile yazılır.
3. "Payından vazgeç" alt seçeneği yarısıdır. Krizde (açık bir dert 3 ya da daha ağırsa veya rakip uyarısını verdiyse) "tamamı" da çıkar. Para mürettebata gider, ortak kasaya değil. "Birini ödüllendir" kişiyi sorar ve **rakibini adıyla** yazar.
4. **Sakla** düğmesi, seçilmeden önce tutarı ve sınırı yazar: "33 sekizlik. Bir kese en çok 35 alır." Tutar ikisinden küçük olandır: satışın yüzde 12'si ya da kesenin aldığı (`economy.json` `purse_holds_at_most`). Seçilince defter eksik tutarla yeniden yazılır, saklanan sikkeler senin öbeğinde kesik çizgiyle durur ve kâğıdın altında "Deftere girmeyen" satırı çıkar. Rooke'un göreceği **kesin** yazılır. Susma koşulu ve Rooke'un şu anki güveni yan yana durur.
5. Donatım payı defterdeki dört düğmeyle ayarlanır. %110 üstünde "para kasada tutuldu" uyarısı ve Adalet kaybı görünür.
6. Onaydan sonra gösterim: defter satırları sırayla kapanır, öbekler soldan sağa konur, **senin payın en son** konur. Bu canlandırma en çok 4 saniye sürer ve bir tuşla atlanır. Sonra en çok üç kişinin tek satırlık tepkisi (`system_texts.json` `division`) masanın üstünde belirir. Tepkiler **kendiliğinden kaybolmaz**; oyuncu "Devam" diyene kadar kalır.
7. Kaptanın Payı hiçbir zaman ortak kasayla toplanmaz. İkisi farklı simge, farklı renk, farklı sikke resmidir.

### 14.3 Özel durumlar

| Durum | Ekran |
|---|---|
| Bölüşülecek tutar o günkü toplam paydan az (herkes gemideyken ve kaptan 4 pay alırken 37) | Öbekler boş, tek açıklama satırı, düğme "Defteri kapat" olur |
| Ödenmemiş vadeli borç veya tazminat var | Bölüşme açılmaz; o satır işaretlenir ve ödeme düğmesi çıkar |
| Kaptanın payı 8'den az | "Birini ödüllendir" kapalı: "Vereceğin kadar payın yok." |
| Satış 100'den az veya Rooke yok | "Sakla" kapalı, nedeni yazılı |
| Açık dertlerin en ağırı 3'ün altında ve uyarı verilmemiş | "Payının tamamı" alt seçeneği **hiç görünmez**, yalnızca "yarısı" kalır |
| Beş kişiden biri öldü | Açık hesapta öbeği durur. Bir sonraki hesapta kalkar, pay toplamı ve defterdeki pay sayısı değişir |
| Beş kişiden biri ağır yaralı | Payını alır; öbeği durur, jetonu sargılıdır, tepki satırı söylemez |
| Son hesap | "Sakla" sunulmaz |

---

## 15. Oylama ekranı

Kimliğin ikinci ekranı. Sahne güvertenin kuş bakışıdır. Oy, kâğıtla değil **yer değiştirerek** verilir: herkes bir yana geçer.

### 15.1 Yerleşim

| Bölüm | İçerik |
|---|---|
| Üst | Oy çubuğu. Her oy bir kutu. Senin kutuların düz, kararsız taralı, rakibinki altı koyu. Çoğunluk çizgisi tuz renginde, koyu kenarlı |
| Orta | Üç şerit: rakibin yanında, ortada, senin yanında. Her şeridin solunda toplam |
| Şeritte | Jeton, ad, oy ağırlığı, puan. Kararsızda üç daire: kaç sonuç sana yarar |
| Sağ | Odaktaki kişinin **"Neden burada duruyor?"** dökümü |
| Alt | Son sözler, kullanılan hak, sonuç aralığı, Oylamayı başlat |

### 15.2 Davranış

1. Ekran, sonucu değiştirebilecek **en ağır kararsız** kişide açılır. Kararsız yoksa en ağır oyda açılır.
2. Dökümdeki satırların toplamı puana **her zaman** eşittir. Eşit değilse bu bir hatadır, test yakalar.
3. Kesin oy belirsiz gösterilmez. Belirsiz oy kesin gösterilmez. Puan 0 ise "3'te 2 senin", −1 ise "3'te 1 senin".
4. Son söz seçilince ilgili jetonlar şerit değiştirir ve çubuk yeniden dizilir. Onaylanana kadar geri alınır. Bedeli (pay, söz, sonradan ortaya çıkma) aynı düğmede yazar.
5. Bir şeritte dörtten çok kişi varsa jetonlar dar biçime geçer. Sekiz kişi tek şeride sığar.
6. Oy kullanamayan kişi (ölü ya da ağır yaralı) şeritlerde yoktur; şeritlerin altında "Oy kullanamıyor" satırında nedeniyle durur.
7. **Açılış.** Kesin oylar yerinde durur. Kararsızlar sabit kimlik sırasıyla tek tek yürür: önce −1, 0 veya +1 görünür, sonra adım sesi, sonra taraf. Kişi başı 600 ms.
8. **Sonuç.** Kaldıysan "Hâlâ kaptansın" ve "dertler yerinde duruyor" yazar. İndirildiysen yeni kaptanın adı yazar ve tur özetine geçilir. Kararsızların attığı adım her iki sonuçta da listelenir.
9. Oylama bir sayı gösterisi değildir. Müzik oylamada susar, yalnızca güverte ve adım duyulur.

### 15.3 Oylamadan önce

Oyuncu bu ekrana hazırlıksız düşmez. Önce üç yerde aynı oy çubuğunu görür: mürettebat panelinde, dilekçede ("Bugün oylama olsa") ve meydan okuma uyarısında. Çubuk her yerde aynı biçim, aynı sıra, aynı renktedir.

### 15.4 Dilekçe

İmzalar bir çemberin çevresine atılır. Bu, denizcilerin belgelenmiş bir dilekçe biçimidir. Kimse listenin başında değildir. Kalın imza grubu veya ana karakteri, ince imza tek kişiyi gösterir. Denizciler bunu 1627'de, bir korsan kumpanyası da 1720'lerin başında kullandı (`tarih-denetimi.md` bölüm 2.5). Yani 1717'de bilinen bir biçimdir.

---

## 16. "Neden değişti?"

Ekrandaki **her sayı** bu soruyu cevaplar. `[P]`

- W veya Y, odaktaki sayının geçmişini sağdan açar. Odakta sayı yoksa ekranın en önemli sayısı açılır.
- Pencerede: şimdiki değer, sonra en yeniden eskiye değişimler. Her satır: **değişim, olay, yer ve zaman, nasıl bilindiği** ("herkes gördü", "Rooke'un defteri", "Shaw bildirdi", "kural").
- En az son beş değişim gösterilir. "Bütün kayıt" tur günlüğünü açar.
- Satırların toplamı başlangıç değerinden şimdikine ulaşır.
- Güven satırından sebep olan sütuna, sütun satırından sebep olan olaya geçilir. Zincir: olay → sütun → kişi → grup → oy.
- Mürettebatın bildiği ama oyuncunun görmediği bir olgunun **içeriği** burada sızmaz. Güven sayısı yine de değiştiyse satır yalnızca miktarı ve "Nedeni sana ulaşmadı" sözünü gösterir; böylece toplam tutar.
- Karakter yorumu bu pencereye girmez. Yorum yanlış olabilir, kayıt olamaz.
- Metin hazır kalıptan kurulur, `replay explain` ile aynı olay kaydını okur.

---

## 17. Ses

### 17.1 Palet

**Bir cümle:** Küçük bir gemi, kuru bir çalgı takımı ve bolca sessizlik.

- **Çalgılar:** keman, bas viyol, tahta flüt, çerçeve davul, ağız tamburası, halat ve tahta vuruşu. En çok beş çalgı aynı anda.
- **Yok:** orkestra bakırlıları, film korosu, elektronik bas, hazır denizci şarkısı ezgisi. Bilinen yelken şarkılarının çoğu daha geç dönemdendir.
- **Geminin sesi:** çatlak çan (kısa ve yassı), Dul'un tulumbası, esneyen kaburga. Tulumba, Gövde düştükçe hızlanır.
- **Para sesi:** kumpanyanın sikkesi donuk, senin sikken parlak çınlar. Saklanan kese hiç çınlamaz.
- Konuşma seslendirmesi yok. Kişi başına dört sözsüz ses: onay, ret, tartma, zorlanma.

### 17.2 Müzik işaretleri

| Kimlik | Yer | Katman | Davranış |
|---|---|---|---|
| `mus_title` | Ana menü | tek parça | 2,5 dk, sonra sessizlik ve deniz |
| `mus_sea` | Vardiya, harita, liman | `calm`, `watchful`, `hunted` | Baskı aşaması 1–2, 3, 4–5 |
| `mus_combat` | Savaş | `low`, `high` | Gövden yarıya inince veya düşman yanaşınca `high` |
| `mus_division` | Bölüşme | `bed`, `stinger` | Tek davul, her öbekte bir vuruş. Saklarsan davul susar |
| `mus_politics` | Dilekçe, uyarı | `bed`, `tension`, `release` | Oylama başlayınca **susar** |
| `mus_ends` | Üç bitiş | `won`, `sunk`, `deposed` | Her biri 40–60 sn |

Toplam hedef 1.0 için 30–45 dakika müzik. İlk dilimde 14 dosya, öncelikli 8. Bir müzik en çok iki tur döner, sonra 60–120 saniye yalnızca ortam sesi kalır.

### 17.3 Karıştırma

| Sıra | Ses | Çalınca ne kısılır |
|---:|---|---|
| 1 | Karar anı: çan, oylama adımı, batma, onay | Müzik −9 dB, ortam −6 dB |
| 2 | Kendi gemine isabet, rampa | Müzik −6 dB |
| 3 | Düşman ateşi, kalabalık tepkisi | Müzik −4 dB |
| 4 | Arayüz | Kısma yok |
| 5 | Karakter sesi | Müzik −3 dB |
| 6 | Ortam ve müzik | — |

- Yollar: Ana, Müzik, Deniz (ortam), Efekt, Arayüz, Ses. Altısının da ayrı ayarı var.
- Aynı anda en çok 24 ses. Aynı ses en çok 3 kopya. Top ateşinde kopyalar 40–90 ms arayla başlar.
- Hedef: bütünleşik −24 LUFS (±2), en çok −1 dBTP, 30 dakikalık oynanışta ölçülür. Bu sayı konsol önerisinden alındı; bağlayıcı bir PC ölçütü bulunmadı.
- Pencere odağı kaybolunca ses 200 ms'de kısılır, ayar kapatabilir. Mono seçeneği vardır.

### 17.4 Kritik sesler ve yazıları

Aşağıdaki seslerin her biri aynı anda **görünür**. "Önemli" ayarı bunları, "Hepsi" ayarı öbür sesleri de yazar.

| Ses | Türkçe yazı | English caption | Görsel karşılığı |
|---|---|---|---|
| `sfx_ship_bell__watch` | [Çan. Vardiya başladı] | [Bell. A new Watch begins] | Üst şeritte vardiya sayısı yanar |
| `sfx_ship_bell__alarm` | [Çan hızlı çalıyor] | [The bell rings fast] | Temas paneli açılır |
| `sfx_gun_far` | [Sancakta top sesi, uzak] | [Gunfire to starboard, far off] | Ufukta parıltı ve yön oku |
| `sfx_gun_fire` | [Borda ateşi] | [Broadside] | Namlu dumanı |
| `sfx_shot_hull` | [Gövdeye isabet] | [Hit on the hull] | Gövde çubuğu değişir |
| `sfx_shot_rig` | [Armaya isabet] | [Hit in the rigging] | Arma çubuğu değişir |
| `sfx_boarders` | [Rampacılar güvertede] | [Boarders on deck] | Mesafe "Borda borda" olur |
| `sfx_pump__fast` | [Tulumba hızlandı] | [The pump quickens] | Gövde simgesi yanıp sönmez, çerçeve alır |
| `sfx_feet_cross` | [Baptiste senin yanına geçti] | [Baptiste crosses to your side] | Jeton şerit değiştirir |
| `sfx_feet_group` | [Güverteciler Shaw'un yanına geçti] | [The deckhands cross to Shaw] | Jeton şerit değiştirir |
| `sfx_crowd_reaction__grumble` | [Güvertede homurtu] | [Muttering on deck] | Tepki satırı |
| `sfx_water_rising` | [Su doluyor] | [Water coming in] | Batma ekranı |

Yazı alt şeridin üstünde, koyu zeminde durur. Kendiliğinden kaybolmaz: yenisi gelince yukarı kayar, oyuncu tuşa basınca kapanır, günlükte kalır. Yön her zaman sözle yazılır.

---

## 18. Taslak dosyası nasıl okunur

`arayuz-taslaklari.html` gri kutu değil, paletli taslaktır. Resimler tarayıcıda çizilen yer tutuculardır: ışık, ölçek ve boşluk doğrudur, çizim kalitesi hedef **değildir**.

| Tuş | Ne yapar |
|---|---|
| Q, E veya alttaki çubuk | Önceki, sonraki ekran |
| Oklar, Enter | Gez, seç |
| W | Neden değişti? |
| N | Ekran notu: soru, kesin, tahmini, gizli, ana eylem |
| H | Üst şeridi çevir |
| G | Klavye veya kumanda resimleri |
| Esc | Pencereyi kapat |

Çalışan parçalar: savaşta kart sırası ve tur sonu, bölüşmede dört tutum ve donatım (adresin sonuna `#bolusme?crisis=true` yazılırsa krizdeki "tamamı" seçeneği), oylamada son sözler ve sonuç, haritada rotalar, ayarlarda karşıtlık, renk takımı, yazı tipi ve arka plan karartma. Dosya, yazı tipleri kurulu değilse bilgisayardaki benzer tipleri kullanır; satır kırılmaları gerçek tiplerde biraz değişir.

**Yapılan denetim.** İlk sürümde 15 ekran, 21 durumda ve iki yazı tipiyle betikle tarandı: karşıtlık yetti, bütün düğmelere yalnızca oklarla ulaşıldı. Sayılar veriyle eşlendikten sonra taşma ve üst üste binme 15 ekranda yeniden tarandı; bölüşme 16, harita 9, oylama 5, savaş 5 durumda denendi. Taşan veya binen metin kalmadı. Bölüşmede dağıtılan para ile artan her tutumda havuza, oylamada her kişinin satırları puanına eşit çıktı. Verdana gibi çok geniş bir tiple bölüşme ve savaş panelinde birkaç piksellik taşma oluşur; bu yerler gerçek yazı tipiyle M3-06'da yeniden ölçülür. **İnsanla kullanım testi yapılmadı.**

---

## 19. İlk oynanabilir dilimin varlık toplamı

Kapsam: Bahama Sığlıkları, Nassau ve Harbour Adası, 36 kart, üç zorunlu düşman gövdesi, beş ana karakter, Harrow, iki kaptan gövdesi.

| Tür | Satır | Çıktı (kare veya dosya) | Öncelik 1 satırı |
|---|---:|---:|---:|
| Deniz, gök, hava | 12 | 55 | 11 |
| Gemi | 18 | 110 | 12 |
| Liman | 9 | 45 | 8 |
| İç mekân ve üstten sahne | 7 | 12 | 7 |
| Olay sahnesi ve eşyası | 18 | 63 | 9 |
| Karakter | 17 | 57 | 14 |
| Kart resmi ve çerçeve | 22 | 31 | 22 |
| Simge ve tuş resmi | 19 | 163 | 16 |
| Arayüz, yazı tipi, harita | 9 | 23 | 7 |
| Efekt | 10 | 78 | 7 |
| **Görsel toplam** | **141** | **637** | **113** |
| Ses ve müzik | 45 | 120 | 32 |
| **Genel toplam** | **186** | **757** | **145** |

CSV'de `states` alanı noktalı virgülle ayrılır; `durum*kare` biçimi hareket karesi sayısıdır. `size_px` içinde `u` ile biten ölçü arayüz birimidir. `source_method`: `ai_draft_cleanup`, `hand_pixel`, `hand_vector`, `engine_drawn`, `recorded_foley`, `licensed_library`, `composed`.

**Üretim sırası.** (1) dört hedef kare, (2) beş jeton ve simgeler, (3) Good Intent ve üç düşman, (4) beş büst, (5) kart resimleri, (6) ikinci liman ve öncelik 2.

**Kısma sırası.** Öncelik 2 satırlar; sonra ikinci limanın özel arka planı; sonra kart resmi 19'dan 12'ye. Beş ana karakterin beş ifadesi, bölüşme sahnesi ve oylama sahnesi kısılmaz.

---

## 20. Kabul ölçütleri

| Kod | Ölçüt | Nasıl bakılır | Durum |
|---|---|---|---|
| V1 | Metin çiftleri 4,5:1, yüksek karşıtlıkta 7:1 | `ui-tokens.json` hesabı ve taslakta betik | Geçti |
| V2 | Taslakta taşma, binme, ulaşılamayan düğme yok | Betikle tarama | Geçti (hedef yazı tipleriyle M3-06'da yinelenir) |
| V3 | Dünya görselinde palet dışı piksel yok | İçe aktarma denetimi | M3-22'de kurulur |
| V4 | Dört hedef kare gri tonda okunur, tarih listesi temiz | İki kişi, ayrı ayrı | Kareler çizilince |
| V5 | 1280×800'de en küçük harf yüksekliği 9 pikselin üstünde | Ekran görüntüsünde ölçüm | M3-06 |
| V6 | %200 yazıda bilgi kaybı ve iki yönlü kaydırma yok | Her ekranın görüntüsü | M3-06 |
| V7 | Oyun yalnızca kumandayla ve yalnızca klavyeyle biter | Baştan sona oynanış | M3-28 |
| V8 | Yeni oyuncuların en az %70'i ortak kasa ile Kaptanın Payını ayırır | İnsan testi | M3-28 |
| V9 | Yeni oyuncuların en az %80'i mürettebat desteğinin neden değiştiğini anlatır | İnsan testi | M3-28 |
| V10 | Sessiz oynayan kişi hiçbir kritik bilgiyi kaçırmaz | Ses kapalı test | M3-28 |

V8 ve V9 tutmazsa önce bu belgenin 14, 15 ve 16. bölümleri düzeltilir; sayı düşürülmez.

---

## 21. Kaynaklar

| Konu | Kaynak | Ne için kullanıldı |
|---|---|---|
| Yazı boyu, satır, ölçek | [XAG 101](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101), sayfanın kendisi 26 Aralık 2026'da okundu | 1080p'de PC için 18 px, konsol için 26 px alt sınırı; %200 ölçek; satırda en çok 80 karakter. Sayfa arşive alınmış; güncel hâli [docs.xbox.com](https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-101-text-display) adresindedir ve orası **okunmadı** |
| Karşıtlık | [XAG 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102), sayfanın kendisi 26 Aralık 2026'da okundu | Olağan yazı 4,5:1; büyük ve etkin olmayan yazı 3:1; yüksek karşıtlık 7:1. Aynı arşiv notu geçerlidir |
| Steam Deck | [Uyumluluk ölçütleri](https://partner.steamgames.com/doc/steamdeck/compat) | 1280×800'de 9 px alt sınır, 12 px öneri, tuş resmi kuralı |
| Tam sayı büyütme | [Godot çoklu çözünürlük](https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html) | 640×360 taban, tam sayı ölçek |
| Yazı tipleri | [Atkinson Hyperlegible Next](https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegiblenext), [Libre Caslon Text](https://github.com/google/fonts/tree/main/ofl/librecaslontext) | OFL lisansı, `latin-ext` kapsamı. Türkçe harfler dosya indirilince ayrıca sınanır |
| Üniforma | [Royal Museums Greenwich](https://www.rmg.co.uk/stories/maritime-history/curatorial/dressed-kill-fashion-royal-navy) | İlk subay üniforması 1748 |
| Bayrak | [RMG kızıl sancak](https://www.rmg.co.uk/collections/objects/rmgc-object-777) | 1707 birlik kantonu, 1801 değişikliği |
| Arma | [Bermuda ve Jamaika şalopası](https://en.wikipedia.org/wiki/Bermuda_sloop) | Randa arma, ölçü aralığı. İkincil kaynak |
| Yuvarlak dilekçe | [USNI Naval History](https://www.usni.org/magazines/naval-history/2000/december/salty-talk) | Çember imza biçimi. 1627 ve 1720'ler örnekleri için `tarih-denetimi.md` bölüm 2.5 |
| Ses düzeyi | [GANG IESD referans düzeyleri](https://www.audiogang.org/wp-content/uploads/2015/04/IESD-Mix-Ref-Levels-v03.02.pdf) | −24 LUFS, −1 dBTP. PC için bağlayıcı değil |
| Yapay zekâ bildirimi | [PC Gamer, Steam form değişikliği](https://www.pcgamer.com/software/ai/steam-updates-ai-disclosure-form-to-specify-that-its-focused-on-ai-generated-content-that-is-consumed-by-players-not-efficiency-tools-used-behind-the-scenes/) | Oyuncunun gördüğü içerik bildirilir. İkincil kaynak; form gönderimden önce okunur |
