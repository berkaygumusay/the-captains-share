# Görsel, ses ve arayüz

**Tarih:** 2026-12-26
**Yetki:** `By delegated authority on 2026-12-26`. Bağlayıcı üst belge: `00-omurga.md`.
**Kimin için:** çizer, arayüz tasarımcısı, ses tasarımcısı, arayüzü kodlayan kişi.
**Yanındaki dosyalar:**

| Dosya | Ne işe yarar |
|---|---|
| `docs/foundation/arayuz-taslaklari.html` | 23 ekranın gezilebilen taslağı. Çift tıkla, tarayıcıda açılır. İnternet istemez. |
| `prototypes/foundation/ui-tokens.json` | Renk, yazı, boşluk, hareket değerleri ve hesaplanmış karşıtlık oranları. Kod renkleri buradan okur. |
| `docs/foundation/ilk-dilim-varlik-listesi.csv` | İlk oynanabilir dilimin 190 satırlık varlık listesi. |

Bu belge oyun kuralı koymaz. Taslaklardaki sayılar örnektir, ama 26 Aralık 2026'da veri dosyalarıyla tek tek eşlendi: fiyatlar, paylar, olgular, kartların kısa metni (`face`), olay ve sahne seçenekleri dosyalardaki hâliyle durur. Kural ve sayı için `prototypes/foundation/` geçerlidir. İki konuda sahip başka dosyadır, burada yalnızca **nasıl göründüğü** yazar:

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
| Fransız tüccarında düz beyaz bayrak | Beyaz, Fransız donanmasının rengidir. Tüccar, mavi üstüne beyaz haç çeker. |
| Küçük şalopada dümen simidi | Dümen yekesi (uzun kol) çizilir. |
| Kısa ve şişman karronad topu | Bu tarihte yok. Dört librelik ince uzun toplar çizilir. |
| Bermuda tipi üçgen ana yelken | Good Intent randa (gaff) yelkenlidir: dört köşeli ana yelken, geriye yatık tek direk. |
| Metal uçlu dolma kalem, zarf, kibrit | Tüy kalem, katlanıp mühürlenmiş kâğıt, çakmaktaşı. |
| Nassau'da taş kent | Ahşap baraka, yelken bezinden çadır, bakımsız kale. |

Dümen ve Nassau satırlarının kaynağı `tarih-denetimi.md` içindedir. Top tipi satırı genel bilgidir; M3'ten önce bir tarih okuru bakar. Fransız bayrağının kaynağı da `tarih-denetimi.md` içindedir. Üniforma, İngiliz bayrağı ve arma satırlarının kaynağı bölüm 21'dedir.

---

## 2. Işık ve hava

### 2.1 Işık kuralları

1. **Tek anahtar ışık vardır.** Açık denizde bulut yarığı, içeride fener. İkisi aynı karede varsa fener yakındakini, yarık uzağı aydınlatır.
2. Yarık her zaman ufka yakındır ve hafif eğiktir (soldan sağa 100 pikselde 9 piksel iner).
3. Açık havada yarık arayüzün boş bıraktığı yere konur, panelin arkasına konmaz. Odada pencere panelin arkasında kalabilir; orada ışığı fener taşır.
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

Harbour Adası'nda Devriye aşaması tersinedir: pencereler açık, kapılar kapalıdır. Her limanın sözü `ports.json` `stage_reaction` içindedir; resim ona uyar. Yağmur, rotada `calm` etiketi varken çizilmez. Geçiş, liman varışında tek seferde olur; oyuncu bakarken renk kaymaz. Zafer ekranında yarık yeniden %34 açılır. Batma ekranında yarık kapanır. Düşürülme ekranında yarık açıktır, ama başkasının üstüne düşer.

### 2.3 Hava ve saat

| Durum | Görüntü | Kural bağı |
|---|---|---|
| Sakin | Kısa dalga, yağmur yok | `calm` |
| Sağanak | Eğik ve sık yağmur, ufuk çizgisi kaybolur, yelken camadanlı (`reefed`) | `storm` |
| Sis | Orta uzaklık silinir: bulut bandı, uzak yelken ve ada çizilmez, ufuk pusu `rain` hâlindedir | `fog` |
| Sığlık | Su bir ton açılır, dipte koyu leke | `shoals` |
| Hava kararıyor | `vfx_night_mask`: motor, dünya katmanını 8. turda 0,82, 9. turda 0,68, 10. turda ve sonrasında 0,55 ile çarpar; çarpan `storm` rampasına çalar | Savaşın 8. turundan sonuna kadar |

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

- **Yüksek karşıtlık açıkken renk takımı çalışmaz.** Ayarlar ekranında renk takımı kapalı durur ve nedeni yazar: "Yüksek karşıtlık açıkken kendi renkleri kullanılır." Kapatınca seçili takım geri gelir.
- **Kart aileleri** yüksek karşıtlıkta kendi listesini kullanır: `card_family_high_contrast_dark` ve `card_family_high_contrast_light`.
- **Rakibin oy kutusu** her biçimde `madder_fill` dolgu ve `madder_deep` ayaktır. Yüksek karşıtlıkta dolu kutunun üstüne yazı konmaz, sayı çubuğun yanında durur. Açık biçimde senin kutunla rakibinki parlaklıkça yakındır (1,4:1); ikisini renk değil sıra, taraf toplamı ve çoğunluk çizgisi ayırır.

**Hesap sonucu.** Dosyada 235 çift hesaplanmıştır ve hepsi sınırını geçer. Yazının sınırı 4,5, yüksek karşıtlıkta 7'dir. Kart simgesinin sınırı 3, yüksek karşıtlıkta 7'dir. Çizgi, odak halkası ve dolu kutunun sınırı hep 3'tür.

| Takım | Çift | En düşük yazı | En düşük kart simgesi | En düşük çizgi, dolgu |
|---|---:|---:|---:|---:|
| Standart | 63 | 4,52 | 6,60 | 3,10 |
| Yüksek karşıtlık, koyu | 66 | 7,78 | 7,38 | 4,01 |
| Yüksek karşıtlık, açık | 66 | 8,24 | 8,03 | 7,40 |
| İki renk takımı | 40 | 4,55 | standartla aynı | standartla aynı |

Renk körlüğü de hesaplandı. Standart takımda mavi-sarı körlüğünde pirinç ile kökboya, kırmızı-yeşil körlüğünde bakkam ile köpük birbirine yaklaşır. Güvenli takımlarda en yakın iki renk arasındaki uzaklık 10'dan 26'ya çıkar. Yine de hiçbir değer yalnızca renkle ayrılmaz: pay mühür, kasa sandık, kayıp eksi işareti taşır. Bunlar hesaptır, insanla sınanmadı.

### 3.2 Dünya renkleri

Dünya katmanı yalnızca `ui-tokens.json` içindeki `world_ramps` listesini kullanır: 18 rampa, 83 renk. Büst, jeton, eşya ve kart resmi de aynı listeyi kullanır. Liste dışı pikseli `tools/check_art.py` bulur (paket M1-26); içe aktarma denetimi aynı betiği çağırır.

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
| Boyanan ve çizilen tuval | 864×408 piksel, her pencerede. Güvenli alan ortasındadır; dışta kalan yer 16:9 olmayan ekranda görünür. |
| Büyütme | `S = max(1, floor(min(genişlik/640, yükseklik/360)))`, fiziksel pikselle hesaplanır. Yalnızca tam sayı. |
| Görünen dünya | Pencerenin ortasında, en yakın komşu süzgeciyle. Pencereden taşan kenar kırpılır, artan yer `tar` rengidir. |

| Pencere | S | Görünen dünya | Büst (k) |
|---|---:|---|---|
| 1280×720 | 2 | 640×360 | 320×400 (2) |
| 1280×800 (Steam Deck) | 2 | 640×400 | 320×400 (2) |
| 1366×768 | 2 | 683×384 | 320×400 (2) |
| 1440×900 | 2 | 720×408 | 320×400 (2) |
| 1600×900 | 2 | 800×408 | 320×400 (2) |
| 1680×1050 | 2 | 840×408 | 320×400 (2) |
| 1920×1080 | 3 | 640×360 | 480×600 (3) |
| 2560×1080 | 3 | 854×360 | 480×600 (3) |
| 2560×1440 | 4 | 640×360 | 640×800 (4) |
| 3024×1964 | 4 | 756×408 | 640×800 (4) |
| 3440×1440 | 4 | 860×360 | 640×800 (4) |
| 3840×2160 | 6 | 640×360 | 960×1200 (6) |

**Arayüz sahnesi** 1280×720 u'dur ve o da pencerenin ortasındadır. Üst ve alt şeridin zemini pencerenin kenarına kadar uzar; dünyanın üstünde ve altında kalan boşluğu bu şeritler örter (1680×1050'de altta 20 piksellik koyu bir çizgi kalır). Dünya tam katlarla, arayüz kesintisiz büyüdüğü için dünya arayüzden hiçbir zaman büyük olmaz. Bu yüzden Bölüm 10'da "açık kalır" denen yer her pencerede en az o kadar açıktır. İki istisna vardır, çünkü orada panelin kenarı ekranın ortasını aşar. Sohbette söz panelinin solunda, yukarıdaki tablonun her penceresinde açık kalan yer x=155'e kadardır. Köken ekranında yazı panelinin üstünde açık kalan yer y=143'e kadardır; orada duran eşyanın en alttaki birkaç pikseli panelin arkasında kalabilir.

**Büst dünya katmanında değil, arayüz katmanındadır.** Yuvası x 36–356 u'dur, alt kenarı alt şeridin üstüdür (y=686 u). `k = max(1, floor(min(320u / 160, 400u / 200)))` tam katıyla büyür ve alt orta dayanağıyla yuvanın altına oturur. Burada `u`, yazı ölçeği %100 iken bir birimin kaç piksel ettiğidir; büst yazı ölçeğiyle büyümez. Söz paneli x=390 u'da başlar, büst ona hiçbir pencerede değmez. Köken ekranında yuva x 140–460 u, alt kenarı y=388 u'dur; yazı paneli büstün altını örter. Değerler `ui-tokens.json` `layout_u.portrait_slot` içindedir.

**Arayüz içindeki öbür piksel resimler** (kart resmi, portre jetonu) de tam sayıyla büyür. Tuval genişliği `C`, pencere genişliği `W` ise `k = max(1, floor(4W / 3C))`. Pencere en çok `C × k` olur, artan yer çerçeveye kalır. Bu yüzden her resmin orta dörtte üçü güvenli alandır: 128×84 kart resminde 96×63, 64×64 jetonda 48×48.

### 4.2 Çizgi, küme, noktalama

1. **Dış çizgi:** tam siyah yok. Yakın nesnede malzemenin en koyu tonu, yalnızca gölge yanında. Uzak nesnede dış çizgi yok.
2. **Küme:** en küçük anlamlı küme 2 pikseldir. Tek piksel yalnızca ışık, perçin ve yağmur içindir.
3. **Merdiven:** eğride basamak uzunluğu düzenli artar (1-1-2-3). Karışık basamak düzeltilir.
4. **Noktalama (dithering):** 4×4 Bayer düzeni. Gök, deniz ve büyük ahşap yüzeyde serbest. Yüzde, elde, simgede ve silüet kenarında yasak.
5. **Kenar yumuşatma:** elle, en çok bir ara ton. Yarı saydam piksel yok; saydamlık ya vardır ya yoktur. Karartma ve ışık çarpanını motor uygular; çizim dosyasında yarı saydam piksel olmaz. Fener halesi 4×4 Bayer halkasıdır, figürün önüne değil arkasına çizilir.
6. **Dönme, küçültme ve yön:** motor piksel resmi döndürmez, küçültmez. Uzak gemi ayrıca çizilir. Bütün gemi resimleri (gövde, arma, takım, bayrak, güverte figürü, uzak gemi) pruvası sağa bakacak ve ışığı sağdan alacak biçimde çizilir. Motor yalnızca gemi takımını, bayrağı, figürleri ve dumanıyla birlikte tek parça olarak yatay aynalar: temasta ve savaşta karşı gemi, ganimette alınan gemi, limanda Good Intent. Başka hiçbir resim aynalanmaz.
7. **Yazı:** resmin içinde yazı yoktur. İlan, tabela ve defter satırı karalama olarak çizilir. Okunacak yazı arayüzdedir.

### 4.3 Ölçekler

| Ölçek | 1 metre | İnsan boyu | Good Intent | Nerede |
|---|---:|---:|---|---|
| S | 2,5 px | 4–5 px | 88×66 px | Takip mesafesi, liman açığı |
| M | 5 px | 9 px | tekne 100 px, yelkenle 150×125 px | Ateş mesafesi, borda, deniz vardiyası |
| L | 10 px | 18 px | yalnızca bir parça | Rıhtım insanları |
| Portre | — | büst 160×200 px | — | Konuşma |
| Jeton | — | 64×64 px | — | Liste ve oylama |

Gemi yakınlaşırken S'den M'ye tek karede geçer, arada büyümez. Teslim anında da görüntü M ölçeğine geçer; S ölçekte teslim olmuş gemi çizilmez.

---

## 5. Gemiler

### 5.1 Good Intent

- Tek direk, geriye yatık. Randa ana yelken, iki ön yelken.
- Her bordada **dört** hafif top, küpeştede altı döner top. Bu çizim kuralıdır, savaş hesabına girmez (`01-dunya-ve-hikaye.md` bölüm 6).
- Bordada ince, açık renk tek çizgi. Süs heykeli yok. Kıçta gemi adı var ama okunmaz.
- Tekrar eden eşyalar: çatlak çan, üç kilitli sandık, para sürtünmesinden parlamış ırgat başı, kamarada asılı lacivert ceket, ambardaki sekiz tıkaç.
- Lacivert ceketi yalnızca Harrow giyer ve yalnızca köken sahnelerinde. Düştüğü andan sonra kamarada asılıdır; kimse giymez, indirmez. Köken sahnelerinde askı boştur.
- Good Intent limanda ve denizde bayrak çekmez. Savaş başlayınca `red_ensign_1707` çeker; teslimde inen bayrak odur. `card.raise_black_flag` oynanınca yerine `black`, `card.false_colours` oynanınca `french_merchant_blue` geçer ve savaşın sonuna kadar durur.
- Tıkaçlar görünür ama kamera onları göstermez; anlamını Cole söyler.

### 5.2 Hasar

| Değer | Görüntü | Ne zaman |
|---|---|---|
| Gövde | `sound` → `worn` → `broken`: kopuk küpeşte, tahta yama, su çizgisi yükselir | %66 ve altında, %33 ve altında |
| Arma | `full` → `torn` → `dismasted` | %66 ve altında, 0'da |
| Tayfa | Güvertedeki figür sayısı 7, 5, 3 | %66 ve altında, %33 ve altında |

Yüzde, o anki değerin en yüksek değere oranıdır. Kural iki gemi için de aynıdır.

- `struck`: teslim olmuş gemi, yelkenler indirilmiş, bayrak yok. Good Intent bayrağı indirdiğinde de bu çizim kullanılır. `ship_flag` takımındaki `struck`, inmekte olan bayrağın tek karesidir.
- `reefed`: Sağanak etiketinde (`storm`) tam yelkenin yerine geçer. Yırtık ya da kırık arma onun önüne geçer. Yalnızca Good Intent'te çizilir.

**Güvertedeki figürler** (`ship_deck_hands`) savaşta o an çözülen kartı gösterir: top kartında `load`, `maneuver` etiketli kartta `haul`, `assault` etiketli kartta `board`, `defense` etiketli kartta `brace`, başka her anda `stand`. Tayfa kaybeden taraftan bir figür o tur çömelir (`down`), sonra sayı 7, 5, 3 kuralına uyar. Düşen insan çizilmez. Etiketlerin sahibi `combat/cards.json` dosyasıdır; düşmanın figürleri `load`, `board` ve `stand` kullanır.

Görüntü sayının yerine geçmez. Sayı her zaman ekrandadır.

### 5.3 Düşmanlar

Silüet önce sınıfı söyler: direk sayısı ve yelken biçimi yeter. 14 düşman **altı** gövde takımından kurulur. İlk sekiz düşmanın dağılımı bellidir:

| Gövde takımı | Varlık | İlk sekiz düşmandan hangileri |
|---|---|---|
| Şalopa | `ship_good_intent_*` + `ship_privateer_kit`, `ship_rival_kit`; uzakta `ship_privateer_far`, `ship_rival_far` | Beratlı Şalopa, Rakip Korsan Şalopası |
| Kiralık şalopa | `ship_hired_sloop_*` | Kiralık Donanma Şalopası |
| Snov | `ship_snow_*` | Tüccar Snovu |
| Kıyı gemisi | `ship_coaster_*` | Silahlı Kıyı Gemisi |
| Üç direkli tüccar | `ship_merchantman_*` + `ship_register_kit` | Silahlı Tüccar Gemisi, Kayıtlı İspanyol Tüccarı |
| Korvet | İlk dilimin varlık listesinde yok; M4'te çizilir. O güne kadar Bölüm 19'daki geçici eşleme geçerlidir | Donanma Korveti |

Bayrağı temas söyler: veride `contacts[].flag_art` alanı, değerleri `voyage.json` `event_art.flags` listesindedir. Yazılmış on temasın bayrağı:

| `ship_flag` durumu | Temaslar |
|---|---|
| `red_ensign_1707` | `snow_patience`, `chapel_roof`, `painted_guns` |
| `red_ensign_1707` ve `navy_pennant` | `gun_every_quarter` |
| `red_ensign_reversed` | `hen_coops` |
| `french_merchant_blue` | `blue_hands` |
| `spanish_burgundy` | `gilded_stern` |
| `navy_pennant` | `officer_with_a_paper`, `washing_on_the_stay` |
| bayrak çizilmez | `dry_casks` |

Aynı gövdeyi kullanan gemilerin farkı boyadan, küpeşteden, bayraktan ve güverte kalabalığından gelir. Gövde takımı (`_kit`) yalnızca gövdenin üstüne çizilir, yelkeni değiştirmez. Sonra yazılacak altı düşman bu altı takımdan birini kullanır, yeni gövde açmaz. Donanma gemisi en düzenli olandır: ip gergin, yelken temiz. Tehdit düzenden gelir, korkunç süsten değil. Kotra ve kırmızı ceketli asker çizilmez: ikisi de bu yılların donanmasında yoktur.

### 5.4 İnsanlar limanda ve gemide

- Karışık ten, yaş ve cinsiyet. Kadınlar iş görür: terazici, tüccar, mavnacı.
- **Figürler bir kez çizilir.** `ship_deck_hands` ve `port_people` kumaşı `madder_cloth`, teni `skin_weathered` rampasıyla çizilir. Motor iki rampayı figürün sırasına göre başka rampayla değiştirir, ek dosya olmaz. Sıra 0'dan başlar: kumaş `sıra mod 4` ile `madder_cloth`, `indigo_cloth`, `ochre_cloth`, `verdigris_cloth`; ten `(sıra + sıra ÷ 4) mod 4` ile `skin_weathered`, `skin_brown`, `skin_deep`, `skin_olive`. Bölme aşağı yuvarlanır. `[T]`
- Köleleştirilmiş insanlar mal gibi, arka plan süsü gibi ya da kalabalık dokusu gibi çizilmez. Hikâye gerektiriyorsa yüzü, adı ve işi olan bir kişi çizilir. İskeledeki satış gösterilmez; bakışlardan ve metinden anlaşılır. Bağlayıcı kural: `01-dunya-ve-hikaye.md` bölüm 10.
- Yerli halktan bir kişi yalnızca adı olan bir karakterse çizilir. Yerli düşman çizilmez.

---

## 6. Portreler

### 6.1 Biçim

| Özellik | Değer |
|---|---|
| Büst | 160×200 px, saydam zemin, göz hizası üstten 72. piksel |
| Yer | Arayüz katmanında, konuşmada solda. Yuva x 36–356 u, alt kenar y=686 u (Bölüm 4.1). 1280×720'de bu, dünya pikseliyle x 18–178, y 143–343 eder |
| Jeton | 64×64 px, büstten **yeniden çizilir**, küçültülmez |
| Işık | Sağ üstten ve biraz önden, her odada aynı. Sol yüz yarısı iki ton koyu. Bu yüzden fener ve pencere hep büstün sağındadır |
| Hareket | Yok. Göz kırpma, nefes, dudak oynaması yok. İfade tek karede değişir, 80 ms geçişle. |
| Bakış | Oyuncuya değil, hafif yana. Yalnızca suçlama ve oylama anında doğrudan bakar. |

Silüet kuralı: beş kişi siyah boyandığında bile ayırt edilir. Onaydan önce bu denenir.

**İfadeyi satırın `expression` alanı seçer**; seçenek cevabında (`reply`) son satırınki kalır. Alan yoksa `characters.json` içindeki listenin ilki çizilir. Köken kararında ifadeyi kararın `bust` alanı söyler; `bust` boşsa yuva boş kalır. Harrow'un geri döndüğü iki olay da `bust` taşır (`ashore`): Harrow kendisi karşındadır, bu yüzden olay köken ekranının yerleşimiyle açılır. Başka olayda büst yoktur. Varlık listesindeki `states` ile `visual.expressions` kimlikleri aynıdır.

**Vurgu rengi**, büstte en çok bir giysi parçasında ve jetonun kenarında kullanılır; arayüz yazısında kullanılmaz. Değerin sahibi `characters.json` `visual.accent_colour` alanıdır ve her zaman `world_ramps` içinden bir renktir.

### 6.2 Kişiler ve ifadeler

Ayrıntıların sahibi `02-karakterler.md` ve `characters.json` dosyasıdır. Aşağısı çizerin kısa listesidir.

| Kişi | Silüet | Değişmez eşya | Ten rampası | Saç | İfadeler |
|---|---|---|---|---|---|
| Mercer | Uzun, ince, omuzları direk gibi düz | Porsun düdüğü, düğümlü çetele ipi | `skin_weathered` | gri, kısa kesilmiş | sayarken, bekleyen, hayal kırıklığı, utanç, nadir gülümseme |
| Shaw | Geniş, başı geride, sağ yanını döner | Kolsuz kırmızı yelek, yanağında barut beneği | `skin_weathered` | koyu kestane, ensede bağlı | sırıtan, duymayıp gülümseyen, öfke, top başında, yorgun |
| Baptiste | Dik, dar omuz, elleri önde | Sapsız, köprüsü tel onarımlı yuvarlak gözlük, meşin defter | `skin_deep` | siyah, kısa; şakakları kır | dinleyen, kuru gülümseme, ameliyatta, soğuk öfke, kâğıdı uzatan |
| Cole | Kısa, eğik, iri elli | Tahta tokmak, kulak arkasında kalem | `skin_brown` | seyrek, kırlaşmış | dinleyen, çocuksu sevinç, kaçamak, karaya bakan, yas |
| Rooke | İnce, yan duran | Kilitli evrak çantası, mürekkepli manşet | `skin_weathered` | düz kahverengi, ensede bağlı | hesaplayan, ince alay, yakalanmış, heyecan, utanç |
| Harrow | Dik, geniş, elleri arkada | Kökende bakımlı lacivert ceket, bir düğmesi eksik. Dönüşünde düz gri ceket | `skin_weathered` | kır, düzgün taranmış | sakin otorite, yakalanmış, gurur, yorgun kabul; dönüşünde karada, rahat (`ashore`) |
| Kaptan | Altı hazır gövde, ortak omuz çizgisi. Tarifleri ve kimlikleri (`body_a`–`body_f`) `02-karakterler.md` bölüm 9'dadır; komut da bu kimlikleri taşır | Sade ceket, seyir defteri | gövdeye göre, aynı bölümde | gövdeye göre, aynı bölümde | tek ifade: dinleyen |

**Ten ve saç sahibin onayını bekler** (`approval: owner`, `02-karakterler.md` bölüm 1), altı kaptan gövdesi gibi. Onaydan önce bu altı kişinin büstü ve jetonu çizilmez.

Kaptanın yüzü duygu göstermez, çünkü kaptanın ne hissettiğini oyuncu bilir. Gövde seçimi hiçbir sayıyı değiştirmez. Ten ayrı bir seçim değildir; her gövdenin teni sabittir. Zamir de gövdeden ayrı seçilir.

**Limandaki üç kişi** (öncelik 2): Nell Garrick, Samuel Quao ve Temperance Coombe. Görünüşlerinin tarifi `ports.json` içinde, kişinin `visual` alanındadır. Satış ekranı açılırken limanın kişilerinden biri ayrıntı panelinin üstünde kendi cümlesini söyler; kimin sırası olduğunu `SCHEMA.md` bölüm 16 yazar. Satış atlanırsa söz de okunmaz. Büst burada `max(1, floor(k / 2))` katıyla durur. Nell `doubtful` ve Bayan Coombe `closed` ifadesine Devriye aşamasında geçer. Quao Devriye aşamasına kadar `amused`, sonra `neutral` görünür. Çizimi olmayan kişinin cümlesi büstsüz durur.

**Ağır yaralı ve ölü.** Beş kişiden biri vurulunca (`politics.json` `named_crew_state`) jetonunda sargı çizgisi ve soluk ton olur (`wounded`), yanında kaç vardiya sonra döneceği yazar. Büstü değişmez, çünkü görevde olmayan kişi sahneye çıkmaz. Ölen kişi listelerden kalkar. Adı mürettebat panelinin altındaki "Kaybettiklerimiz" satırına, boş sandalye jetonuyla (`absent`) yazılır. Yeni çizim gerekmez.

---

## 7. Kartlar

### 7.1 Savaş kartının yapısı

Kart arayüz katmanındadır. Ölçü 142×226 u, yazı sütunu 122 u; Türkçe uzun adlar için iki satırlık yer vardır.

| Yer | İçerik | Kural |
|---|---|---|
| Üst kenar | Aile rengi, 6 u şerit ve aileye özgü kesik | Aile önce kesikten, sonra renkten anlaşılır |
| Sol üst | Komuta bedeli, tuz renginde daire | En büyük sayı budur |
| Sağ üst | Barut bedeli, simge + sayı | Bedel yoksa hiç çizilmez |
| Resim | 128×84 px piksel resim | Güvenli alan 96×63. Güvenli alanın sağ alttaki 16×16 pikseline önemli şey konmaz, amblem örter |
| Resmin sağ alt köşesi | Aile amblemi, 20×20 u katran kare içinde 16 u çizgi simge, aile renginde | `crd_frame` çiziminin parçasıdır |
| Ad | 15 u, en çok iki satır | |
| Metin | Kartın `face` alanı: 13 u, en çok dört satır, her dilde en çok 70 karakter | Yalnızca etki ve "Tutmazsa" bölümü. Kesin sayı yazılır; "biraz", "güçlü" gibi söz yok |
| Alt sol | Yasal mesafe: üç `ico_range` simgesi (takip, ateş, borda). Yasal olmayan soluk ve üstü çizgilidir | Her kartta üçü de durur |
| Alt sol, simgelerin yanı | Şart çipleri: "Konum +2", "düşman arması ≤ yarı". Bir kez kullanılanda `ico_combat_core` `exhaust` | En çok iki çip. Sağlanan şart düz, sağlanmayan taralı |
| Alt sağ | Sıradaysa sıra numarası | |

Aile adı kartta yazmaz; üst kesikten ve amblemden okunur, ekran okuyucu adını söyler. **Odaktaki kartın tam metni** (`text`) emir sırası panelinin üstünde açılır: şart, etki, tutmazsa ne olacağı, kartın nereye gideceği. Odak karttan çıkınca ve tur oynarken kapanır, çünkü düşman gemisinin kıç yarısını örter. `face` metninin sahibi `combat/cards.json` dosyasıdır; kısaltmayı arayüz yapmaz.

| Aile | Kart türü (`archetype`) | Üst kesik | Amblem | Renk |
|---|---|---|---|---|
| Yelken | `maneuver`, `evasion` | Sağa yükselen tek eğik | üçgen yelken | `#8DB4D9` |
| Ateş | `gunnery` | Üç kısa diş | gülle ve üç kıvılcım | `#E58F5B` |
| Rampa | `boarding` | Ortada tek V | çapraz iki pala | `#DB8093` |
| Gözdağı | `intimidation` | Bayrak kuyruğu | çatal uçlu flama | `#E4E2C8` |
| El | `support`, `defense` | Düz | açık el | `#A9C66B` |

Kesik, şeridin altına 8 u iner ve aile rengiyle doludur. Üç diş 12'şer u, V 24 u, bayrak kuyruğu 36 u geniştir; üçü de kartın ortasındadır. Bayrak kuyruğunun alt kenarı iki sivri uçla biter. Tek eğik kartın bütün genişliğinde soldan sağa 8 u yükselir. `[T]`

**Durumlar.** Oynanabilir: düz. Sırada: 14 u yukarı çıkar ve numara alır. Kapalı: çapraz taralı zemin, metnin yerine **neden oynanamadığı** yazılır. Subay kartı: sağ altta kişinin jetonu. Yükseltilmiş: ad yanında çentik. Geçici hasar veya yorgunluk kartı: sol kenarı yırtık, "kalkma koşulu" satırı zorunlu.

**Resim bütçesi.** Bir resim en çok üç karta hizmet eder. Başlangıç destesindeki on ayrı kartın resmi birbirinden farklıdır. İlk dilim 36 kart için 19 resim kullanır. 1.0 hedefi 108 kart için en çok 57 resim.

### 7.2 Madde kartı

Tuzlu kâğıt üstünde. Üstte bölüm adı, altta Maddenin adı (Caslon), sonra tek cümlelik metin, en altta değişen sayılar. Teklif edilen Maddenin üst kenarında kalın kırmızı çizgi vardır. Çiğnenmiş Maddenin yanında tarih ve olay satırı çıkar; kâğıt yırtılmaz, damga basılmaz.

### 7.3 Olay kartı

Ayrı kart resmi yoktur. Olay, dünya sahnesi + eşya + yazı panelinden kurulur. 144 olay; 12 zemin sahnesi ve 48 eşya parçasıyla anlatılır. İki liste de `voyage.json` `event_art` içinde kapalıdır; her olay, mürettebat sahnesi ve toparlanma sahnesi kendi resmini `art` alanında adıyla yazar. Böylece olay eklemek çizer beklemez.

Köken kararları ve seçim de `art` taşır; yanlarındaki büstü `bust` alanı söyler. Varlık listesinde on iki sahnenin tek satırı `evt_scene_layouts`, kırk sekiz eşyanın satırları `evt_prop_*` adını taşır; satırların `states` alanı `voyage.json`'daki adları aynen kullanır.

| Kural | Değer `[T]` |
|---|---|
| Eşya kutusu | 64×64 px; sandal, top ve sis kümesi gibi geniş olanlar 96×48 ya da 96×64 px. Dayanak alt orta |
| Ölçek | Yakın plan. Geminin ölçeğine bağlı değildir, sahnenin içindeki eşyayla yarışmaz |
| Olayda yeri | y=236 çizgisinde üç yer: x=180, 80, 280. İlk yazılan eşya ortaya (x=180) konur ve en önde çizilir |
| Gemili sahnede yeri | `open_sea`, `storm_sea`, `shoal_water`, `wreck_ground`: eşya yerleri x=300, 40, 236. Gemi x=86–214 arasındadır. `boat`, `bird` ve `fog_bank` dışında bir eşya varsa eşyanın altına, tuvalin bütün genişliğinde bir güverte kenarı çizilir: `port_kit_quay` `planks` karosunun üst 8 pikseli, y=236–244. Böylece eşya suyun üstünde durmaz, yeni çizim de gerekmez |
| Mürettebat sahnesinde yeri | Yalnızca ilk eşya görünür: x=104, y=142 çizgisi, büstün üstündeki raf. `main_deck`, `quay`, `harbour`, `chart_table`, `capstan_head` ve dört deniz sahnesinde mürettebat sahnesinin eşyası çizilmez, çünkü orada raf yoktur |
| Köken ekranında yeri | Yazı panelinin üst kenarı: y=150 çizgisinde x=280, 352, 424 |
| Çizilmemiş eşya | M3 ve M4 yapımında sahne o eşyasız açılır, yer tutucu basılmaz. Sürüm yapımında 48'i de bulunur |

**On iki sahnenin katmanları.** Aşağıdaki dört tablo arkadan öne dizilidir. `voyage.json` `event_art.scenes` içindeki `layers` listesi bunların kopyasıdır, kod onu okur; ikisi ayrılırsa `verify_foundation.py` hata verir. Sütun adları veride de aynıdır. Eşya yerleri `event_art.prop_places` içindedir. Koordinat, 640×360 güvenli alanın sol üst köşesinden dünya pikselidir; 864×408 tuvalin köşesi bu yüzden (−112, −24) olur. `[T]`

- `anchor`: `top_left`, `center`, `top_center`, `bottom_center` ya da `waterline` (gemide su çizgisinin ortası).
- `x` bir liste ise parça her yerde bir kez çizilir. `repeat`: `x` parçayı tuvalin sağ kenarına, `xy` ayrıca alt kenarına kadar yan yana dizer.
- `when` koşulu tutmayan katman çizilmez. `state`, varlığın durumudur; `by_` ile başlıyorsa altındaki tablodan seçilir.
- Öncelik 2 bir katmanın çizimi henüz yoksa sahne onsuz çizilir, yer tutucu basılmaz.

*Deniz: `open_sea`, `storm_sea`, `shoal_water`, `wreck_ground`*

| Sıra | Sahne | `asset` | `state` | `anchor` | `x` | `y` | `repeat` | `when` |
|---:|---|---|---|---|---:|---:|---|---|
| 1 | hepsi | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| 2 | hepsi | `env_light_break` | `by_stage` | `center` | 192 | 104 | — | — |
| 3 | hepsi | `env_cloud_band` | `far` | `top_left` | −112 | −20 | `x` | — |
| 4 | hepsi | `env_cloud_band` | `near` | `top_left` | −112 | −24 | `x` | — |
| 5 | hepsi | `env_horizon_haze` | `by_haze` | `top_left` | −112 | 152 | — | — |
| 6 | `wreck_ground` | `env_cay_silhouette` | `bare` | `bottom_center` | 48 | 160 | — | — |
| 7 | `shoal_water` | `env_cay_silhouette` | `mangrove` | `bottom_center` | 300 | 160 | — | — |
| 8 | `open_sea`, `storm_sea` | `env_cay_silhouette` | `palms` | `bottom_center` | 300 | 160 | — | `route.tag` = `coastal` |
| 9 | `open_sea`, `storm_sea` | `env_far_sail` | `merchant` | `bottom_center` | 288 | 158 | — | `route.tag` = `merchant_lane` |
| 10 | `open_sea`, `storm_sea` | `env_far_sail` | `navy` | `bottom_center` | 262 | 158 | — | `pressure.stage` ≥ 3 |
| 11 | `open_sea`, `storm_sea` | `env_far_sail` | `navy` | `bottom_center` | 40 | 158 | — | `pressure.stage` ≥ 4 |
| 12 | `open_sea`, `storm_sea` | `env_far_sail` | `navy` | `bottom_center` | 316 | 158 | — | `pressure.stage` ≥ 5 |
| 13 | hepsi | `env_sea_<bölge>` | `far` | `top_left` | −112 | 158 | `x` | — |
| 14 | hepsi | `env_sea_<bölge>` | `middle` | `top_left` | −112 | 192 | `x` | — |
| 15 | hepsi | `env_sea_<bölge>` | `near` | `top_left` | −112 | 256 | `xy` | — |
| 16 | hepsi | `env_sea_glint` | `narrow` | `top_center` | 192 | 160 | — | — |
| 17 | hepsi | `env_sea_glint` | `by_glint` | `top_center` | 192 | 192 | — | — |
| 18 | hepsi | `env_sea_glint` | `by_glint` | `top_center` | 192 | 224 | — | — |
| 19 | `wreck_ground` | `env_wreck` | `awash` | `bottom_center` | 284 | 192 | — | — |
| 20 | `wreck_ground` | `env_shoal` | `reef` | `bottom_center` | 280 | 240 | — | — |
| 21 | `shoal_water` | `env_shoal` | `sand` | `bottom_center` | 280 | 240 | — | — |
| 22 | hepsi | `ship_good_intent_hull` | `by_hull` | `waterline` | 150 | 214 | — | — |
| 23 | hepsi | `ship_good_intent_rig` | `by_rigging` | `waterline` | 150 | 214 | — | — |
| 24 | `storm_sea` | `ship_deck_hands` | `haul` | `bottom_center` | 146, 120, 172, 107, 185, 133, 159 | 199 | — | — |
| 25 | `storm_sea` | `vfx_wake` | `fast` | `bottom_center` | 150 | 222 | — | — |
| 26 | `open_sea`, `shoal_water`, `wreck_ground` | `ship_deck_hands` | `stand` | `bottom_center` | 146, 120, 172, 107, 185, 133, 159 | 199 | — | — |
| 27 | `open_sea`, `shoal_water`, `wreck_ground` | `vfx_wake` | `slow` | `bottom_center` | 150 | 222 | — | — |
| 28 | hepsi | `env_rain` | `by_rain` | `top_left` | −112 | −24 | `xy` | — |

`ship_deck_hands` için listenin ilk 7, 5 ya da 3 yeri kullanılır (Bölüm 5.2, Tayfa). Rotada `fog` varsa `env_cloud_band`, `env_cay_silhouette` ve `env_far_sail` çizilmez.

*Liman açığı: `harbour`*

| Sıra | `asset` | `state` | `anchor` | `x` | `y` | `repeat` | `when` |
|---:|---|---|---|---:|---:|---|---|
| 1 | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| 2 | `env_light_break` | `by_stage` | `center` | 192 | 88 | — | — |
| 3 | `port_<liman>_back` | `by_port_stage` | `top_left` | −112 | −28 | — | — |
| 4 | `env_sea_<bölge>` | `middle` | `top_left` | −112 | 172 | `x` | — |
| 5 | `env_sea_<bölge>` | `near` | `top_left` | −112 | 236 | `xy` | — |
| 6 | `env_open_boat` | `rowed` | `bottom_center` | 262 | 200 | — | `pressure.stage` ≤ 3 |
| 7 | `env_rain` | `by_rain` | `top_left` | −112 | −24 | `xy` | — |

*Rıhtım: `quay`*

| Sıra | `asset` | `state` | `anchor` | `x` | `y` | `repeat` | `when` |
|---:|---|---|---|---:|---:|---|---|
| 1 | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| 2 | `env_light_break` | `by_stage` | `center` | 112 | 88 | — | — |
| 3 | `port_<liman>_back` | `by_port_stage` | `top_left` | −112 | −28 | — | — |
| 4 | `env_open_boat` | `empty` | `bottom_center` | 316 | 176 | — | — |
| 5 | `port_kit_quay` | `sand` | `top_left` | −112 | 212 | `xy` | — |
| 6 | `port_kit_quay` | `by_landing` | `top_left` | −112 | 172 | `x` | — |
| 7 | `port_kit_quay` | `steps` | `top_left` | 292 | 172 | — | — |
| 8 | `port_kit_goods` | `notice` | `bottom_center` | 16 | 190 | — | `pressure.stage` ≥ 2 |
| 9 | `port_kit_goods` | `barrel` | `bottom_center` | 34 | 206 | — | — |
| 10 | `port_kit_goods` | `scale` | `bottom_center` | 130 | 204 | — | `pressure.stage` ≤ 2 |
| 11 | `port_kit_goods` | `hogshead` | `bottom_center` | 130 | 204 | — | `pressure.stage` ≥ 3 |
| 12 | `port_kit_goods` | `sack` | `bottom_center` | 222 | 206 | — | `pressure.stage` ≤ 4 |
| 13 | `port_kit_goods` | `rope` | `bottom_center` | 336 | 208 | — | — |
| 14 | `port_people` | `seller` | `bottom_center` | 118 | 200 | — | `pressure.stage` ≤ 2 |
| 15 | `port_people` | `carrier` | `bottom_center` | 240 | 198 | — | `pressure.stage` ≤ 3 |
| 16 | `port_people` | `talker` | `bottom_center` | 320, 332 | 202 | — | `pressure.stage` ≤ 4 |
| 17 | `port_people` | `watcher` | `bottom_center` | 46 | 200 | — | `pressure.stage` 3 ya da 4 |
| 18 | `port_people` | `child_walking` | `bottom_center` | 214 | 210 | — | `pressure.stage` ≤ 2 |
| 19 | `port_people` | `sitter` | `bottom_center` | 346 | 206 | — | `pressure.stage` ≤ 3 |
| 20 | `env_rain` | `by_rain` | `top_left` | −112 | −24 | `xy` | — |

*Güverte, odalar ve masalar*

| Sahne | Sıra | `asset` | `state` | `anchor` | `x` | `y` | `repeat` | `when` |
|---|---:|---|---|---|---:|---:|---|---|
| `main_deck` | 1 | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| `main_deck` | 2 | `env_light_break` | `by_stage` | `center` | 112 | 88 | — | — |
| `main_deck` | 3 | `env_far_sail` | `navy` | `bottom_center` | 262 | 158 | — | `pressure.stage` ≥ 3 |
| `main_deck` | 4 | `env_far_sail` | `navy` | `bottom_center` | 40 | 158 | — | `pressure.stage` ≥ 4 |
| `main_deck` | 5 | `env_far_sail` | `navy` | `bottom_center` | 316 | 158 | — | `pressure.stage` ≥ 5 |
| `main_deck` | 6 | `env_sea_<bölge>` | `far` | `top_left` | −112 | 158 | `x` | — |
| `main_deck` | 7 | `env_sea_<bölge>` | `middle` | `top_left` | −112 | 192 | `x` | — |
| `main_deck` | 8 | `int_main_deck` | `by_wet_deck` | `top_left` | −112 | −24 | — | — |
| `main_deck` | 9 | `env_rain` | `by_rain` | `top_left` | −112 | −24 | `xy` | — |
| `hold` | 1 | `int_hold` | `by_load` | `top_left` | −112 | −24 | — | — |
| `hold` | 2 | `vfx_lantern_glow` | `by_lamp` | `center` | 150 | 62 | — | — |
| `captain_cabin` | 1 | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| `captain_cabin` | 2 | `env_light_break` | `by_stage` | `center` | 481 | 92 | — | — |
| `captain_cabin` | 3 | `env_sea_<bölge>` | `far` | `top_left` | −112 | 118 | `x` | — |
| `captain_cabin` | 4 | `int_captain_cabin` | `by_cabin` | `top_left` | −112 | −24 | — | — |
| `captain_cabin` | 5 | `vfx_lantern_glow` | `by_lamp` | `center` | 250 | 62 | — | — |
| `surgeon_corner` | 1 | `env_sky_base` | `by_stage` | `top_left` | −112 | −24 | — | — |
| `surgeon_corner` | 2 | `env_light_break` | `by_stage` | `center` | 495 | 78 | — | — |
| `surgeon_corner` | 3 | `env_sea_<bölge>` | `far` | `top_left` | −112 | 88 | `x` | — |
| `surgeon_corner` | 4 | `int_surgeon_corner` | `by_surgery` | `top_left` | −112 | −24 | — | — |
| `surgeon_corner` | 5 | `vfx_lantern_glow` | `by_lamp` | `center` | 150 | 62 | — | — |
| `chart_table` | 1 | `top_chart_table` | `lamplit` | `top_left` | −112 | −24 | — | — |
| `capstan_head` | 1 | `top_capstan_head` | `lamplit` | `top_left` | −112 | −24 | — | — |

`<bölge>`: `region.bahama_banks` için `env_sea_bahama`. Öbür iki bölgenin denizi M4 ve M5'te çizilir ve bu eşlemeye bir satır ekler. `<liman>`: `port.nassau` için `port_nassau_back`, `port.harbour_island` için `port_harbour_back`; satırı olmayan liman `port_harbour_back` kullanır. Liman, o anki uğrağın limanıdır; denizde seferin varış limanıdır.

| `state` sözü | Nasıl seçilir |
|---|---|
| `by_stage` | `pressure.stage` 1–5: `whisper`, `notice`, `patrol`, `bounty`, `blockade` |
| `by_port_stage` | 1–2 `open`, 3–4 `patrol`, 5 `blockade` |
| `by_hull`, `by_rigging` | Bölüm 5.2. Rotada `storm` varsa sağlam armada `full` yerine `reefed` |
| `by_rain` | Sahne `storm_sea` ya da rotada `storm` varsa `heavy`. Yoksa ve `pressure.stage` ≥ 3 ise `light`; rotada `calm` varsa hiç çizilmez |
| `by_wet_deck` | `by_rain` yağmur veriyorsa `rain`, vermiyorsa `clear` |
| `by_haze` | Rotada `storm` ya da `fog` varsa `rain`, yoksa `clear` |
| `by_glint` | `pressure.stage` 1–3 `wide`, 4–5 `narrow` |
| `by_landing` | Nassau `planks`, öbür limanlar `stone` |
| `by_load` | Ambarın yarısı ya da fazlası doluysa `full`, yoksa `empty` |
| `by_cabin` | Köken evresinde `origin`. Sonra: içeriğin eşyasında `lantern` ya da `candle` varsa, bir de içerikten açılmayan ekranda `night`; öbürlerinde `grey_day` |
| `by_surgery` | Savaş sonu ekranında `after_battle`, başka her yerde `quiet` |
| `by_lamp` | `gutter`; az hareket açıkken `steady`. `grey_day` kamarada çizilmez. Köken ekranında `hold` ve `surgeon_corner` içinde de çizilmez, çünkü büstün arkasında kalır |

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
| Savaş | 37 | çekirdek 10, mesafe 3, niyet 12, durum 12 |
| Siyaset | 9 | söz, tutulan söz, bozulan söz, dert, dilekçe, meydan okuma, üç oy yönü |
| Maddeler | 5 | beş bölüm |
| Liman | 19 | hizmetler, kaptan işleri, bölüşme, talim |
| Sefer | 19 | beş vardiya sonucu, on rota etiketi, dört gidiş biçimi (hızlı, temkinli, gizli, fırsatçı) |
| Sistem | 12 | ayar, yardım, ses, dil, uyarı, kilit, kapat, geri, sayfa, kayıt, tekrar |

Tuş resimleri ayrıdır: klavye 6, Xbox ve Steam Deck 12, PlayStation 12. Klavyede harf ve F tuşları resim değildir: boş tuşun üstüne canlı yazıyla yazılır. Böylece tuşu değiştiren oyuncu da doğru harfi görür.

**Niyet simgesini `target_system` seçer:**

| `target_system` | `ico_intent` durumu |
|---|---|
| `player.hull` | `hull` |
| `player.rigging` | `rigging` |
| `player.crew` | `crew`; niyet yalnızca borda bordayken geçerliyse `board` |
| `combat.range` | Yaklaşıyorsa `close_in`, açılıyorsa `open_range` |
| `combat.position` | `position` |
| `combat.prize_integrity` | `cargo_overboard` |
| `combat.surrender` | `demand` |
| `player.escape_progress` | `escape` |
| `none` | `hold` |

Niyet ayrıca düşmanın kendi gövdesini ya da armasını onarıyorsa ilk simgenin yanına `repair` gelir.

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
| Parlama | Saniyede en çok 2, ekranın en çok %25'i. Parlama ayarı %50'de karenin küçüğünü (`small`) kullanır; %0'da parlama kareleri atlanır ve yalnızca duman çizilir |
| Sprite hızı | 8 kare/sn, deniz 6 kare/sn |

- **Yağmur ve bulut.** Karo ya da bant kayar, ayrı kare çizilmez. Hafif yağmur saniyede 192 piksel aşağı ve 48 piksel sola, sağanak 224 aşağı ve 112 sola kayar; ikisi de saniyede 8 adımla. Uzak bulut bandı saniyede 2, yakın bant 4 piksel sola kayar. Az hareket açıkken hepsi yerinde durur. `[T]`
- Her onay tuşu süren adımı bitirir. Basılı tutmak bütün gösterimi bitirir. Sonuç aynıdır.
- **Az hareket** açıkken her şey yerinde değişir, 80 ms geçiş kalır. Sarsıntı, parlama, bulut kayması ve paralaks kapanır.
- Hiçbir karar süreyle sınırlı değildir. `[P]`

---

## 10. Dört hedef kare

Bunlar M3'ten önce son kalitede bitirilecek dört karedir. Koordinatlar 640×360 güvenli alandadır. Boyama 864×408 tuvalde yapılır. Arayüzün kapattığı yerler 1280×720 penceredeki taslak HTML'den alınmıştır; başka pencerede açık yer küçülmez, sohbet ve köken ekranı dışında (Bölüm 4.1).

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
| Amaç | "Burada kural yok, iş var." Nassau, İlan aşaması: yarık %25, `port_nassau_back` `open`, kapıda okunmaz bir kâğıt. |
| Kadraj | Ufuk y=150. Baraka sırası y 130–172, rıhtım y 172–205. Tepede bakımsız kale, iş listesinin hemen sağında: x 232–288, y 98–122. Good Intent S ölçekte, x=520, pruvası sola. |
| Arayüz | Solda x 16–204 iş listesi. Altta x 216–624, y 213–336 iki panel. |
| Işık | Yarık x=470, y=90. Barakalar arkadan aydınlanır, ön yüzler gölgede. Pencereler açık, üçünde fener. |
| Palet | `wood`, `sail`, `sand`, `storm`. Giysi rengi en çok dört. |
| Odak | Terazi başındaki kalabalık, x=300. İkinci bakış: gemi. |
| Okunmalı | Baraka ve çadır karışımı, boş topların baktığı kale, çalışan insanlar, bayraksız tekneler. |
| Oyunda kurulumu | Gök, `port_nassau_back` (−112, −28), rıhtım, eşya ve insanlar Bölüm 7.3'ün `quay` tablosundaki gibi; eşya ve insanlar 170 piksel sağa kayar, kâğıt x=236'daki kapıya asılır. Sıra arkadan öne: gök, yarık, liman arkası, Good Intent, kulübe ve çadırlar, palmiye, sandal, rıhtım, eşya, insanlar, yağmur. Kulübe ve çadırların dayanağı alt orta, y=172. İlk altısı x=215'ten başlayarak 47 arayla, son ikisi x=590 ve 618'de durur; aradaki açıklık Good Intent'indir. Nassau: `port_kit_shack` `small`, `port_kit_tent` `closed`, `port_kit_shack` `open_front`, `port_kit_shack` `wide`, `port_kit_tent` `open`, `port_kit_shack` `small`, `port_kit_shack` `wide`, `port_kit_tent` `closed`. Harbour Adası: `port_kit_white_house` `large`, `small`, `small`, `large`, `small`, `large`, `small`, sonda `port_kit_shack` `small`. Öbür limanlar Harbour Adası'nın sırasını kullanır. Limanda ayrıca `spars` x=400, `net` x=450, `crate` x=560, `anchor` x=600, hepsi y=206; `port_palm` x=205, 372, 440, y=176, rotada `storm` varsa `wind`, yoksa `still`. Good Intent `ship_good_intent_far`, aynalı (Bölüm 4.2), su çizgisi y=172 |

İstem taslağı:

> `Early 18th century makeshift harbour town on low sandy ground: plank shacks with gabled roofs, tents of old sailcloth, barrels and rope on a sand landing, a neglected small stone fort on a low ridge left of the centre, many small sloops at anchor without flags. Working people carrying and weighing goods, women and men, mixed ages. Heavy storm sky, one gap of pale gold light behind the anchored masts at right.`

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
| Kadraj | Ufuk y=150. Ateş mesafesinde sen solda x=220, düşman sağda x=428, su çizgisi y=214, M ölçek. Aralarında en az 60 piksel boş su. |
| Öbür mesafeler | Takip: S ölçek, x=180 ve x=460. Borda: M ölçek, x=262 ve x=386. Su çizgisi hep y=214 |
| Arayüz | Üstte üç panel, y 34–136. Altta kartlar ve emir sırası, y 216–336. |
| Görünen pencere | x 140–500, y 110–214; y=136'dan aşağıda ekranın bütün genişliği. Sınıfı, hasarı ve bayrağı anlatan her şey bu pencerenin içinde kalır: bayrak kıç gönderinde, su çizgisinden en çok 60 piksel yukarıda; yırtık alt yelkendedir; direk sayısı 100 pikselin altında da okunur. Direk uçları panelin arkasında kalabilir |
| Işık | Yarık iki geminin arasında, x=324, y=126. İki yelken de iç yandan aydınlanır. |
| Palet | `sea_*` koyu yarısı, `sail`, `wood`, `storm`. Ateş anında `light`. |
| Odak | Namlu dumanının iki gemi arasındaki şeridi. |
| Okunmalı | Kim solda, kim sağda; bordalar; yırtık yelken; güvertedeki adam sayısı. |
| Oyunda kurulumu | Arkadan öne: `env_sky_base` (−112, −24); `env_light_break` ortası (324, 126); `env_horizon_haze` (−112, 144); `env_sea_<bölge>` `far` y=150, `middle` y=184, `near` y=248; `env_sea_glint` x=324, y=152 (`narrow`), 184 ve 216 (`by_glint`); soldaki gemi; sağdaki gemi, aynalı; `vfx_wake`; duman ve öbür efektler; `env_rain`; `vfx_night_mask`. Dayanak, `repeat` ve `by_` sözleri Bölüm 7.3'ün deniz tablosundakiyle aynıdır. Bir geminin kendi sırası: gövde, gövde takımı, arma, figürler, bayrak |

**Gemideki yerler.** Hepsi M ölçekte, geminin dayanağından (ortası, su çizgisi) ölçülür. Eksi x kıç yanıdır, eksi y yukarıdır. Aynalanan gemide x'in işareti döner. `[T]`

| Ne | x | y | Not |
|---|---|---|---|
| Güverte figürü, ayak altı | −4, −30, 22, −43, 35, −17, 9 | Küpeşte: 32 piksel yüksek gövdede −15, 36'da −17, 44'te −22 | Listenin ilk 7, 5 ya da 3 yeri. Gövde, küpeştesi ortada bu yüksekliğe gelecek biçimde çizilir |
| Bayrak, gönderin tepesindeki köşe | Good Intent, beratlı, rakip ve kıyı gemisi −56; kiralık şalopa −64; snov −64; üç direkli −80 | −60; snovda −57 | Bayrak bu köşeden kıça doğru uzanır. Gönder arma resminin parçasıdır ve her durumunda çizilir. Temas iki bayrak söylüyorsa flama bu köşede, sancak 14 piksel altındadır |
| Namlu alevi, ortası; duman `puff`, alt ortası | −25, −10, 5, 20 | −8 | Geminin kaç topu olursa olsun dört yer |
| Gövdeye isabet, `vfx_splinters` `hull`, ortası | 0 | −8 | Vurulan gemide |
| Armaya isabet, `vfx_splinters` `spar` ve `vfx_rope_snap`, ortası | 0 | −70 | Vurulan gemide |
| Suya düşen gülle, `vfx_splash`, alt ortası | 0 | 6 | Hedef gemide. M ölçekte `near`, S ölçekte `far` |
| Köpük, `vfx_wake`, alt ortası | 0 | 8 | Rotada `storm` varsa `fast`, yoksa `slow` |
| Yangın, `vfx_fire_small`, alt ortası | 50 | Küpeşte | Yangın koşulu sürerken |

İki şey gemiye değil sahneye bağlıdır: duman `bank`, son toptan sonra iki geminin arasında, alt ortası (324, 222); `vfx_hook_line`, borda bordayken, ortası (324, 190).

**Takip mesafesinde** (S ölçek) bütün sayılar yarıya iner ve sıfıra doğru yuvarlanır. Bayrak aynı resimdir, küçültülmez. Alev orada hep `small` durumudur. Güverte figürü, köpük ve yangın çizilmez, çünkü yalnızca M ölçekte vardır.

İstem taslağı:

> `Side view of two early 18th century single-masted sloops facing each other across open water at gun range, left ship seen from its side with four small guns, right ship with the same rig and a red-striped hull. Low drifting gun smoke between them. Dark storm sky with one narrow gap of pale gold light on the horizon exactly between the ships. Calm composition with empty upper corners.`

Elle temizlik:

- [ ] İki gemi aynı ölçekte (5 px = 1 m) ve aynı su çizgisinde
- [ ] Bayrak, yırtık ve direk sayısı görünen pencerenin içinde; 1280×720 taslağın altına konup bakıldı
- [ ] Duman hedefin en az yarısını açık bırakır
- [ ] Hasar parçaları ayrı katmanda
- [ ] Güvertede yüz ayrıntısı yok, 9 piksel figür
- [ ] Köşeler sakin
- [ ] Kan, düşen insan yok

### 10.4 Mürettebat konuşması

| Konu | Karar |
|---|---|
| Amaç | Karşında bir çalışan değil, hesap soran bir insan var. Baptiste. |
| Kadraj | Büst x 18–178, y 143–343. Fener x=150, y=62. Arkada ahşap duvar, sağda tek küçük kıç penceresi (x 470–520, y 44–104); konuşmada kişi dosyasının arkasında kalır. |
| Arayüz | x 195–445 söz ve cevaplar, x 457–624 kişi dosyası. |
| Işık | Fener sağ üstten ve biraz önden (6.1); sol yüz yarısı iki ton koyu. Penceredeki yarık yalnızca gözlük camında parlar. |
| Palet | `wood` sıcak yarısı, `skin_deep`, `iron` (siyah yelek), `wood` (önlük), `sail` (gömlek), tek `light`. |
| Odak | Gözler. İkinci bakış: ellerin tuttuğu küçük defter. |
| Okunmalı | Orta yaşlı, şakakları kır, dik duran, eğitimli bir adam. Yorgun ama ezik değil. |

İstem taslağı:

> `Bust portrait of a dark-skinned surgeon in his forties, grey at the temples, upright and composed, round nose spectacles without side arms, the bridge mended with wire, well-cut black waistcoat under a plain brown apron, white shirt, holding a small leather notebook in clean hands. Lantern light from the upper right and slightly in front, the left half of the face two tones darker, plank wall behind him, small stern window at the right with a sliver of storm light. Calm, attentive, slightly tired expression. Eyes directed slightly to the side.`

Elle temizlik:

- [ ] Ten en az dört ton, ışık yanında ayrıntı kaybı yok
- [ ] Işık sağ üstten; büst başka bir odaya konunca da doğru duruyor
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
| 6 | Renk denetimi | `tools/check_art.py` geçti: palet dışı ve yarı saydam piksel yok, ölçü ve dosya adı doğru. Kümeye çizerin kendisi bakar | Betik (paket M1-26) |
| 7 | Durum ve hareket kareleri | Katmanlı kaynak | — |
| 8 | Gerçek ekranda deneme | 1280×800 ve 1920×1080 ekran görüntüsü. M3-03 bitene kadar kare, taslak HTML'in ekran görüntüsünün altına yerleştirilip aynı iki ölçüde bakılır | Arayüz sorumlusu |
| 9 | Tarih ve hassasiyet okuması | Liste işaretlendi | Anlatı sorumlusu |
| 10 | Dışa aktarma ve manifest | PNG veya SVG + manifest satırı + `storage` kararı (Bölüm 11.2) | Teknik sanat |

**Çizen onaylamaz.** Görseli sahip çizdiyse onaylayan başka bir insandır: portrelerde ve dört hedef karede dış göz, öbürlerinde işi yapmamış bir çizer ya da dış göz, ayda bir toplu. O güne kadar durum `review` kalır. Kişilerin sahibi `09` Bölüm 1'dir.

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
incoming/<asset_id>/                              dış çizerin teslim ettiği dosya, denetlenene kadar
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
- **Dış çizer** dosyayı sahibin açtığı kapalı paylaşım klasörüne koyar. Sahip onu `incoming/<asset_id>/` altına indirir, `tools/check_art.py` ile denetler, kaynağı `source/` altına taşır; depoya PR'ı sahip açar. Çizer depoya ve özel klasöre doğrudan yazmaz. Hangi paylaşım hizmetinin kullanılacağını sahip seçer.
- Özel klasör git'te olmadığı için yedeği ayrıca alınır: haftada bir, iki ayrı şifreli diske. Disklerden biri evin dışında durur.

- Ad küçük harf, alt çizgi, İngilizce. Örnek: `chr_baptiste_bust__cold_anger.png`, `ship_snow_rig__torn_03.png`. Kare numarası iki hanelidir ve `01`'den başlar: `torn*4` dört dosyadır, `torn_01`…`torn_04`. Tek kareli durumda numara yazılmaz. `type` değeri `ui` olan piksel dosyada (`ui_paper_grain`) yalnız ad ve boy denetlenir, palet aranmaz.
- `_final`, `_new`, `_latest`, sürüm numarası ve kişi adı yasaktır.
- Piksel PNG: kayıpsız, en yakın komşu süzgeci, mipmap kapalı. Dayanak noktası gemide su çizgisinin ortası, figürde ayak altı, büstte alt orta, bayrakta sağ üst köşedir. Gemi dosyasında dayanak x'te resmin ortasıdır; su çizgisi alt kenardan M ölçekte 6, S ölçekte 3 piksel yukarıdadır.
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
| Üst şerit, sağ | Ortak kasa, Kaptanın Payı (eşiğe göre çubuk), Baskı. Tur ekranlarının hepsinde durur; ilk açılış, içerik notu, ana menü, profil, seyir defteri, künye, yeni tur, kaptan, özet ve ayarlarda yoktur |
| Alt şerit | O ekranda çalışan tuşlar. Kullanılan aygıta göre resim değişir |
| Orta | Bir ana soru, bir ana düğme |

Gemi değerleri: köken, satış, liman, deste ve talim, donanım, harita, vardiya başı, vardiya olayı, sakin vardiya, gözlem, temas, savaş sonu, ganimet, kart teklifi, toparlanma, hesap kapatma, kapanış. Sütunlar: bölüşme, sohbet, dilekçe, meydan okuma uyarısı, oylama, kurucu Maddeler, Maddeler, mürettebat paneli, kaptanın hesabı, Rooke'un bedeli. Savaşta orta bölmede hazırlık, barut ve ganimet bütünlüğü durur, çünkü öbür değerler yan panellerdedir.

**Ortak kasaya basınca** "Neden değişti?" penceresinin yerinde üç satır açılır: kasa, ihtiyat ve borç. Her borcun yanında vadesine kaç liman uğrağı kaldığı yazar. Satıra basınca o sayının geçmişi açılır.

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

%200'de hiçbir bilgi kaybolmaz, hiçbir ekran iki yönde kaydırılmaz. Bir sayfa yalnızca dikey kaydırılabilir; odak kaydırmayı kendisi sürükler. **%150 ve üstünde büst yerine kişinin 64×64 jetonu adının yanında durur.** Ana düğme ve üst şerit her sayfada yerindedir. Sayfa adı ve kaçıncı sayfa olduğu başlıkta yazar.

| Ekran | %150 ve üstünde sayfalar |
|---|---|
| Vardiya olayı, Köken, Toparlanma | Olay, Seçenekler, Kim görecek. Kökende üçüncü sayfa kurulan hikâyedir |
| Sohbet, Rooke'un bedeli | Söz, Cevaplar, Kişi dosyası |
| Savaş | El, Durum, Niyet. Niyetin tek satırlık özeti her sayfada durur. Gelen teklif Niyet sayfasındadır |
| Temas | Emirler, Gemi |
| Ganimet, Savaş sonu, Satış | Karar, Sayım, Savaştan kalan. Satışta üçüncü sayfa hesap defteridir |
| Bölüşme | Tutum, Paylar, Defter |
| Oylama | Taraflar, Neden, Son söz |
| Liman | İşler, Ayrıntı, Kalkış |
| Deste ve talim, Donanım, Kart teklifi | Liste, Ayrıntı |
| Harita | Rotalar, Ayrıntı, Harita |
| Dilekçe | Cevaplar, Kanıt, Bugünkü oy |
| Maddeler | Teklif, Yürürlükteki, Oy |
| Mürettebat paneli | Liste, Kişi dosyası |
| Hesap kapatma | İki yol, Çıkışlar, Kapanış hesabı |
| Kapanış | O adımın sorusu, Biten adımlar |
| Özet | Anlar, Son hesap, Açılanlar |
| Seyir defteri | Turlar, Açılanlar |
| Ayarlar | Bölümler, Ayarlar, Örnek |
| İlk açılış, İçerik notu, Ana menü, Profil, Künye, Yeni tur, Kaptan, Kurucu Maddeler, Vardiya başı, Sakin vardiya, Gözlem, Kaptanın hesabı, Meydan okuma uyarısı, Tur günlüğü, Duraklat | Tek sayfa, dikey kayar |

Örnek: taslaktaki "Olay %150" ve "Bölüşme %200" ekranları.

### 12.6 Girdi

| İş | Klavye | Kumanda |
|---|---|---|
| Gez | Oklar | Sol çubuk veya yön tuşları |
| Seç, onayla | Enter | A |
| Geri, kapat | Esc | B |
| Neden değişti? | W | Y |
| Ekranın hızlı işi (savaşta turu oyna) | R | X |
| Sıradaki kartı öne veya arkaya al | Shift + sol/sağ ok; tek tuş isteyen için odaktaki kartta "Öne al" düğmesi | Sağ çubuk sol/sağ |
| Sayfa değiştir | Tab, Shift+Tab | LB, RB |
| Gemi veya sütunlar | H | Görünüm |
| Terim açıklaması | F1 | Sol tetik |
| Duraklat | Esc (en üst ekranda) | Menü |

- Bütün tuşlar değiştirilebilir. Fare her yerde çalışır, hiçbir yerde zorunlu değildir.
- **Odak kaybolmaz.** Ekran açılınca ilk anlamlı seçenekte durur. Pencere kapanınca eski yerine döner.
- "Öne al" düğmesi yalnızca sıraya konmuş kart odaktayken görünür ve sıranın ikinci kartından başlayarak açıktır. İki tuşa birden basmak hiçbir iş için şart değildir.
- **Odak = önizleme, onay = seçim, basılı tutma = geri dönülmez.** Basılı tutma iki biçimde gelir. **Doğrudan:** denize açılmak ve paraları dağıtmak. **Onay kutusunun içinde:** oylamayı başlatmak, bayrak indirmek, saklamak, Madde oylatmak, hesabı kapatmak, son sefere çıkmak, turu bırakmak, Sakin Sular'a geçmek. Kutu üç satırda ne olacağını sayar, ilk odak "Vazgeç"tedir ve hiçbir ayarla kapatılamaz. "İki kez bas" ayarı basılı tutmanın yerine geçer; hiçbir iş basılı tutmayı zorunlu kılmaz.
- Odaklanan her öğenin ekran okuyucuya okunacak bir cümlesi vardır: ad, değer, değişim, kapalıysa neden.

---

## 13. Ekran ekran

Her ekranın **tek** ana sorusu vardır. Taslakta bir ekran açıkken N tuşu bu bilgiyi gösterir.

| Ekran | Oyuncunun sorusu | Kesin | Tahmini | Gizli | Ana eylem |
|---|---|---|---|---|---|
| İlk açılış | Rahat okuyor ve oynuyor muyum? | Üstte dil düğmesi; dört ayar: yazı boyu, karşıtlık, hareket, tuşlar. Her birinin örneği anında | — | — | Oyuna geç |
| İçerik notu | Bu oyun neye değiniyor? | Tek kâğıt | — | — | Devam; yanında "Bir daha gösterme" işareti |
| Ana menü* | Kaldığım yere mi döneyim? | Son turun yeri, vardiyası, bekleyen karar | — | — | Devam et |
| Profil | Kim oynuyor? | Üç yuva: son turun yeri, sayfa sayısı | — | — | Seç |
| Seyir defteri | Ne yaptım, sırada ne açılacak? | Sayfa sayısı, açılış sırası (`progression.json` `between_runs.order`), son yirmi tur ve tohumları | — | — | Turu aç |
| Künye | Kim yaptı, hangi lisansla? | Adlar, yazı tipi ve kitaplık lisans metinleri | — | — | Geri |
| Yeni tur | Nasıl bir tur oynuyorum? | Geçmiş, zorluk farkları, eşik, yeminler; "Ayrıntı" altında tohum | — | — | Tura başla |
| Kaptan | Ben kimim, ne için gidiyorum? | Ad, zamir, portre, hayal; hayalin eşiği ve şartı | — | — | Devam |
| Köken* | Hangi borçla kaptan oluyorum? | Sütun ve para etkisi | Güvenin yönü | Sonraki köken kararı | Bir seçenek seç |
| Kurucu Maddeler | Hangi kuralla başlıyoruz? | Beş Maddenin metni ve sayısı | — | — | İmzala |
| Satış | Neyi satıyorum, bugün bölüşecek miyiz? | Limanın talebi, vadesi gelen borç ve tazminat, bölüşmeye kaç sekizlik kaldığı; bırakılan geminin değeri ve dönecek tayfa | Satılmamış yükün değeri | — | Bölüşmeye geç; hesap bölünemiyorsa satışı bitir |
| Liman* | Kalkmadan önce neyi düzeltmeliyim? | Fiyat, sınır, sonuç, iş hakkı, tutuklanma yüzdesi, kalkış koşulu, hesabı kapatmak için ne eksik | Yükün satış aralığı | Görüşmede ne isteneceği | Rota seç |
| Deste ve talim | Hangi kartı değiştireyim? | Bütün kartlar, talim puanı, işin bedeli, 12 kart alt sınırı, uğrakta tek çıkarma hakkı | — | — | Geliştir ya da çıkar |
| Donanım | Bu yuvaya ne takayım? | Dört yuva; parçanın verdiği, istediği, bağlı kartı, fiyatı; eskinin satış fiyatı | — | — | Al ve tak |
| Kaptanın hesabı | Bende ne var, neyi borçluyum? | Pay, saklı kese, Rooke'un bedeli ve süresi, son denetimin istediği güven ve bugünkü | — | — | Öde ya da kapat |
| Harita* | Bu sefer neyi göze alıyorum? | Süre, erzak, karşılaşma yüzdesi, yol etiketleri, gidişin ve kalkışın bedeli, kaptanın adının bu ve sonraki seferdeki yüzdesi, varıştaki hizmetler ve alıcı | Avın ve işin gelir aralığı | Vardiyaların sırası | Denize açıl |
| Vardiya başı* | Devam etmeden bakmam gereken bir şey var mı? | Vardiya no, hava, erzak, açık sözler; Rooke'un bedeli açıksa ödeme düğmesi | — | Sıradaki vardiyanın türü | Vardiyayı başlat |
| Vardiya olayı* | Kimi veya neyi feda ederim? | Kaynak, para, Baskı, sütun; kim gördü | Güvenin yönü | Devamı ("Bunun devamı olabilir") | Bir seçenek seç |
| Sakin vardiya | Bu boşluğu neye harcıyorum? | Her emrin bedeli ve sonucu | — | — | Bir emir ver veya vardiyayı bitir |
| Gözlem | Bundan ne öğrendim? | Tek bir doğru bilgi | — | — | Devam |
| Temas* | Bu gemiye bulaşayım mı? | Bayrak, boy, değer sınıfı | Gövde ve tayfa aralığı | Yük, Direnç (tanıma 1'de) | Emir ver |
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
| Maddeler* | Hangi kuralla yaşıyoruz? | Eski ve yeni metin, sayı, evet ve hayır; sözünün Adalet ve güven bedeli | — | — | Oylat |
| Toparlanma | Hangi bedelle kurtuluyorum? | En az iki çıkış ve bedeli | Süre aralığı | — | Bir çıkış seç |
| Hesap kapatma* | Şimdi mi, bir sefer daha mı? | Kapanış hesabı, son denetimin istediği güven, açık her sözün bedeli, fazladan seferin bedeli, son donatımdan sonra geminin hâli, dört çıkışın avcısı, açılış ateşi, ateşten sonra kalan Gövde ve bedeli | Beklenen ek pay | Son seferin ayartması | Hesabı kapat |
| Kapanış* | Geride kime ne borçlu kalıyorum? | Biten adımların sonucu, son bölüşme, açık her derdin cevapları, kalan pay ve eşik | — | — | Sıradaki adıma cevap ver |
| Kapanış, söz adımı* | Bu sözün karşılığını veriyor muyum? | Söz, kime verildiği, bedeli, ödeyince kalan pay, reddedince ne olacağı | — | — | Öde ya da reddet |
| Kapanış, çıkış adımı* | Hangi kapıdan çıkıyorum? | Her çıkışın vardiyası, payı, Baskısı, güveni, avcısı, açılış ateşi, varış limanı; kapalıysa nedeni; bugünkü sayım | — | Son seferin ayartması | Son sefere çık |
| Özet* | Bu tur neden böyle bitti? | Altı an, son hesap, son oylama, varsa "Son avdan payın", tohum | — | — | Yeni tura başla |
| Ayarlar* | Oyunu bana nasıl uydururum? | Anında örnek | — | — | Değiştir |
| Duraklat* | Ne yapıyordum? | Bekleyen karar, son üç olay | — | — | Devam et |
| Tur günlüğü | Bu turda ne değişti? | Turun bütün değişimleri, yeniden eskiye | — | — | Geri |

`*` işaretli ekranların taslağı HTML dosyasındadır. Öbürleri aynı parçalardan kurulur. Yeri ölçüyle yazılması gerekenler ve taslağı olmayanlar:

- **İlk açılış:** ayarlar ekranının dört satırı ve örnek kutusu, üstünde dil düğmesi. Bir kez açılır, "Oyuna geç" ile hiçbir şey değiştirmeden de geçilir.
- **İçerik notu:** ortada tek kâğıt (`system_texts.json` `content_note`). Oyun her açılışta ana menüden önce, ilk açılışta ayarlardan sonra gösterir. "Bir daha gösterme" işaretlenirse kendiliğinden açılmaz; Künye ekranından yeniden okunur.
- **Ana menü:** sağda tek dar panel: x 928–1248 u, üst kenarı y=72 u, yüksekliği içeriği kadar, en çok y=672 u. Sırayla Devam et, Yeni tur, Seyir defteri, Profil, Ayarlar, Künye, Çık. Seçili yuva Profil düğmesinde yazar ("Profil 2"). Süren tur yoksa "Devam et" kapalıdır, nedeni yazar. Süren tur varken "Yeni tur" önce Turu bırak onayını açar, çünkü bir yuvada tek tur sürer. Geçici ad yazısı (`ui_wordmark_temp`) x 32–672 u, y 496–656 u'da, geminin altındaki sakin suda durur. Gerisi deniz.
- **Profil:** ana menünün paneli, aynı yerde. Üç yuva alt alta; boş yuvada "Boş" yazar. Süren tur kendi yuvasında bekler.
- **Seyir defteri:** harita masasının üstünde tek kâğıt, iki sayfa. *Turlar:* son yirmi turun geçmişi, zorluğu, sonucu, payı, sayfası ve tohumu; "Turu aç" o turun özetini açar. *Açılanlar:* sayfa sayısı, açılanlar ve sıradaki paket.
- **Künye:** tek kâğıt, dikey kayar. İki yazı tipinin OFL metni ve kitaplıkların lisansları tam olarak okunur. Altında "İçerik notu" düğmesi durur.
- **Yeni tur:** ayarlar ekranının üç sütunu: solda geçmişler, ortada zorluk ve yeminler, sağda seçilenin farkları ve eşik. En altta kapalı duran "Ayrıntı" açılınca isteğe bağlı tohum alanı çıkar. Alan boşsa tohumu oyun seçer (`07` TK-10).
- **Kaptan:** yeni tur ekranının ikinci sayfası; dört satır yukarıdan aşağı: ad, zamir, portre, hayal. Ad hazır listeden seçilir (`characters.json` `captain.ready_names`): Ashby, Brandt, Corrigan, Delacroix, Eames, Hallam, Lisle, Maddock, Orme, Pascoe, Thorne, Wyatt. İsteyen kendi adını yazar (en çok 24 karakter); kumandada ekran klavyesi açılır. Yazmak zorunlu değildir.
- **Kurucu Maddeler:** Maddeler ekranının kâğıdı; beş Madde alt alta, tek düğme.
- **Vardiya başı:** vardiya ekranının deniz görünümü ve sağda tek dar panel: x 928–1248 u, üst kenarı y=72 u, yüksekliği içeriği kadar, en çok y=672 u. Seçenek sütunu yoktur. Odak "Vardiyayı başlat"tadır.
- **Gözlem:** vardiya başı ekranının paneli, aynı yerde (x 928–1248 u, y=72 u'dan başlar). Bir cümle, onun söylediği tek bilgi ve "Devam".
- **Sakin vardiya:** vardiya ekranının seçenek sütunu; seçenekler `voyage.json` `captain_commands` listesidir, sonuncusu "Vardiyayı bitir". Ödenemeyen buyruk kapalı durur ve nedeni yazar.
- **Deste ve talim:** liman ekranının sol listesi yerine kart ızgarası, sağda odaktaki kartın eski ve yeni metni. Limandaki "Talim puanı harca" satırından açılır.
- **Kart teklifi:** üç kart yan yana, tam metinleri altında; Al, Geç. 22 karttan sonra "Değiştir" de çıkar ve hangi kartın gideceğini sorar. 26 kartta yalnızca Değiştir ve Geç açıktır.
- **Donanım:** liman ekranının sol listesinde dört yuva (Batarya, Yelken ve arma, Gövde, Kamara), ayrıntı panelinde parça. Yuva adıyla yazılır, ayrı simgesi yoktur. Kartı 26 sınırını aşacaksa önce hangi kartın çıkacağı sorulur.
- **Kaptanın hesabı:** bölüşme ekranının kâğıdı, tek sütun. Üst şeritteki Kaptanın Payından açılır. Rooke'un bedeli açıkken "Öde" düğmesi buradadır; satışta, limanda, vardiya başında ve sakin vardiyada basılır, başka ekranda nedeniyle kapalıdır.
- **Temas:** solda savaş ekranının kendi gemi paneli (x 32–278 u, y 68–272 u), sağda x 712–1248 u, y 68–272 u'da görülen geminin paneli (bayrak, boy, değer, gövde ve tayfa aralığı), onun altında y 284–672 u'da emirler. Temasın metni solda altta durur (x 32–688 u, alt kenarı y=672 u). Bu ekranda "kim görecek" paneli yoktur. Tanıma 1'de gemi ufukta tek yelkendir (`env_far_sail` `unknown`, x=300, y=158); tanıma 2'de S ölçekli resmi aynı yerde, aynalı, su çizgisi y=170'te, bayrağıyla görünür (Bölüm 10.3).
- **Toparlanma:** vardiya ekranının aynısı.
- **Mürettebat paneli:** kişi dosyasının beşli listesi, altında üç grup ve oy çubuğu. Çubuğun altında tek satır, meydan okuma için neyin eksik olduğunu yazar (`06` Bölüm 4).
- **Meydan okuma uyarısı:** oylama ekranının üst çubuğu ve sağ dökümü. Şerit ve son söz yoktur, çünkü oylama başlamadı; onların yerinde kalan vardiya ve sebep olan dert durur.
- **Duraklat:** altındaki ekranın üstünde tek dar panel, vardiya başı panelinin yerinde. Üstte bekleyen karar ve son üç olay, altında bu sırayla düğmeler. Arkalarındaki çağrılar `07` TK-10'dadır.

  | Düğme | Ne yapar |
  |---|---|
  | Devam et | Paneli kapatır |
  | Ayarlar | Ayarlar ekranını açar |
  | Sözlük | Sözlük penceresini bütün terimlerle açar |
  | Tur günlüğü | Tur günlüğü ekranını açar |
  | Son karara dön | Yalnızca kararı geri alma yardımı açıksa vardır, "Geri Dönüş Yok" turunda hiç yoktur. Son üç noktayı listeler; seçilen noktaya dönülür (`difficulty.json` `rewind_assist`) |
  | Sakin Sular'a geç | Onay kutusu, sıradaki limandan başlayarak neyin değişeceğini yazar. "Geri Dönüş Yok" turunda ve Sakin Sular'da nedeniyle kapalıdır |
  | Turu bırak | Her an açıktır. Onay kutusu kaç sayfa geleceğini yazar. Sonra ana menüye dönülür; tur seyir defterine "bırakıldı" diye girer, kayıp sayılmaz |
  | Ana menü | Tur kayıtta bekler |

- **Tur günlüğü:** altındaki ekranın üstünde tek kâğıt, dikey kayar. Satırları "Neden değişti?" penceresininkiyle aynıdır (Bölüm 16). Duraklat'tan ve o penceredeki "Bütün kayıt" düğmesinden açılır.
- **Satış:** liman ekranının sol listesi ve bölüşme ekranının defteri. Borç al (20, 40, 60) ve Borcu öde satırları listenin sonundadır; aynı iki satır Liman ekranında "Çarşı" bölümünün sonundadır. Limana varınca liman işlerinden önce açılır (`07` TK-03, `PortAccountPending`). Yalnızca düşük donatımla bölünebilen hesapta "Bölüşmeye geç" ile "Satışı bitir" yan yana durur. Bu limanın almadığı gemi satırında "Gemiyi bırak" düğmesi vardır; aynı düğme Liman ekranında da kalır.
- **Savaş sonu:** ganimet ekranının kâğıdı ve vardiya ekranının seçenekleri, arkada cerrah köşesinin savaş sonrası hâli. Emirlerin adı, cümlesi ve sayısı `voyage.json` `aftermath_orders` içindedir. Bir şey değiştirmeyecek emir kapalı durur ve nedeni yazar. Kısa kovalamacadan sonra, bir de gemi sağlam ve ağır yaralı yokken, emir sorulmaz.
- **Rooke'un bedeli:** sohbet ekranının aynısı. Rooke'un `calculating` büstü, tek cümlesi ve iki düğme (`system_texts.json` `division.concealed` ve `concealed_answers`). “Öde” düğmesi bedelin hangi cepten çıkacağını sorar: Kaptanın Payı ya da saklanan kese. Yetmeyen cep kapalı durur. Reddedersen süre işler; o sürede aynı düğme kaptanın kendi hesabında da durur.

**Kendi ekranı olmayan pencereler:**

- **Baskı paneli:** üst şeritteki Baskıya basınca "Neden değişti?" penceresinin yerinde açılır. Aşama, sonraki aşamaya kalan, aşamanın fiyat etkisi, beş aşamanın her birinde "bugün kapatsan" kaç avcı ve ne kadar açılış ateşi. 5. seferi kapatan limandan başlayarak uzayan turun bedeli de yazar (`06` Bölüm 4).
- **Sözlük:** "Neden değişti?" penceresinin yerinde açılır; solda terimler, sağda açıklaması (`content/glossary.json`). F1 ya da sol tetik yalnızca ekrandaki metinlerin terimlerini, Duraklat'taki düğme hepsini listeler.
- **Öğretici notu:** anlattığı panelin yanında, katran zeminde tek kutu, tek düğme. Ekranın geri kalanını kapatmaz ve karartmaz. Metinler `system_texts.json` `tutorial` içindedir.
- **Dönüş özeti:** 12 saatten uzun aradan sonra "Devam et" basılınca, bekleyen kararın ekranından önce tek kâğıt. Beş satır, bir düğme (`accessibility.json` `recap`).

**Kapanış tek ekrandır, dört kez sorar.** "Hesabı kapat" onaylanınca açılır. Solda, kâğıtta sekiz adım durur (`run.json` `settlement.steps`); biten adımın sonucu yazılır, geri alınmaz. Sağda yalnızca o adımın sorusu vardır:

| Adım | Ne sorulur | Kural |
|---|---|---|
| Son bölüşme | Tutum, donatım payı ve ihtiyattan sayılan. "Sakla" ve "bu limanda yapacakların" yoktur | Bölüm 14 ile aynı; öbekler tek satır sayı olarak durur. Donatım payı yüzde 100'de, ihtiyattan sayılan 0'da açılır (`run.json` `settlement.steps`) |
| Açık dertler | Her dert için bir kez, dilekçenin cevapları | Artık yapılamayacak iş ve yeni söz kapalıdır, nedeni yazar (`run.json` `settlement.closed_answers`) |
| Açık sözler | Her söz için bir kez: öde ya da reddet | Cümleler `system_texts.json` `settlement.open_promise`, bedel `run.json` `settlement.promise_price`. Pay yetmiyorsa "öde" kapalıdır |
| Çıkış | Dört çıkış ve varış limanı | "Son sefere çık" onay kutusu açar. Kutu bugünkü sayımı yazar; rakip kazanabiliyorsa bunu uyarı olarak söyler (`06` Bölüm 4) |

**Denetimden sonra yalnızca eşiğin üstündeki para harcanır.** Payı eşiğin altına indirecek tutum, paydan ödenen sahne seçeneği, dert cevabı ve söz ödemesi kapalıdır; nedeni yazar: "Payın eşiğin altına iner." Harfiyen bölmek ve reddetmek hep açıktır. Çıkışın bedeli indirebilir. Kural `run.json` `settlement.share_floor` alanındadır.

Denetimden sonra pay eşiğin altına düştüyse kapanış durur: ekran nedenini tek cümleyle yazar ve Liman ekranına döner. Ödenen ve satılan öyle kalır. Soru kalmayan adım atlanır.

Taslağı olan iki ekranın taslakta görünmeyen düğmeleri:

- **Liman:** "Haber topla" basılınca üç öneriden hangisinin okunacağını sorar. Üç öneri burada da kısa satır olarak görünür.
- **Harita:** Harita Sandığı takılıysa seçili önerinin altında "Bu öneriyi yenile" düğmesi durur; uğrakta bir kez çalışır.

**Hangi bekleyen karar hangi ekranı açar.** Sol sütun `07` TK-03 ile aynıdır; orada olup burada olmayan karar hatadır.

| Bekleyen karar | Ekran |
|---|---|
| `CaptainDetailPending` | Kaptan |
| `OriginOptionPending` | Köken. Kurucu seçim de aynı ekrandır |
| `FoundingArticlesPending` | Kurucu Maddeler |
| `PortAccountPending` | Satış, ardından Bölüşme |
| `ConcealmentPricePending` | Rooke'un bedeli |
| `PortActionPending` | Liman; oradan Deste ve talim, Donanım, Kaptanın hesabı, Mürettebat paneli, Harita, Hesap kapatma |
| `ArticlePositionPending` | Maddeler |
| `CardOfferPending` | Kart teklifi |
| `RecoveryPending` | Toparlanma |
| `DivisionStancePending` | Kapanış, son bölüşme adımı |
| `PromiseSettlementPending` | Kapanış, söz adımı |
| `FinalExitPending` | Kapanış, çıkış adımı |
| `BeginWatchPending` | Vardiya başı. Gözlem çıktıysa önce Gözlem, sonra yine Vardiya başı |
| `EventOptionPending` | Vardiya olayı |
| `QuietCommandPending` | Sakin vardiya |
| `ContactOrderPending` | Temas |
| `CombatPlanPending` | Savaş; kısa kovalamacada da |
| `AftermathPending` | Savaş sonu |
| `PrizeDispositionPending` | Ganimet |
| `DialoguePending` | Sohbet |
| `PetitionPending` | Dilekçe; hesap kapatılırken Kapanış, dert adımı |
| `ChallengePending` | Oylama. Uyarı ekranı karar değil, `ChallengeWarned` olayının gösterimidir |
| `EndedPhase` | Üç bitişten biri, ardından Özet |

**Ekranın arkasında ne vardır.** Adlar Bölüm 7.3'teki sahnelerdir.

| Ekran | Dünya katmanı |
|---|---|
| Köken, Vardiya olayı, Sohbet, Toparlanma | İçeriğin kendi `art` alanı |
| Vardiya başı, Sakin vardiya, Gözlem, Temas | Rotada `storm` varsa `storm_sea`, yoksa `shoals` varsa `shoal_water`, yoksa `wreck_ground` varsa `wreck_ground`, hiçbiri yoksa `open_sea` |
| Satış, Liman, Deste ve talim, Donanım | Liman karesi (Bölüm 10.2) |
| Harita, Kurucu Maddeler, Maddeler, Kapanış, Ayarlar, Seyir defteri | `chart_table` |
| Bölüşme | `capstan_head` |
| Oylama | `top_deck_plan`; limanda `day`, denizde `lamplit` |
| Meydan okuma uyarısı | `main_deck` |
| Dilekçe, Mürettebat paneli, Kaptanın hesabı, Rooke'un bedeli, Yeni tur, Kaptan | `captain_cabin`; Yeni tur ve Kaptan ekranında `origin` hâliyle |
| Savaş | Savaş karesi (Bölüm 10.3) |
| Ganimet, Kart teklifi | Savaş karesinin gök ve denizi, ufuk y=176: deniz sıraları y=176, 210, 274; yarık (282, 116); ışık yolu x=282, y=178, 210, 242. Yalnızca alınan gemi: M ölçek, `struck`, aynalı, x=306, su çizgisi y=262, bayraksız. Kendi gemin çizilmez. Kâğıt ile kararların arasında x 226–376 açıktır; geminin sınıfı ve hasarı orada okunur. Gemi batmış ya da kaçmışsa kart teklifinde deniz boştur |
| Savaş sonu | `surgeon_corner`, `after_battle` hâliyle |
| İlk açılış, İçerik notu, Ana menü, Profil, Künye | `open_sea`, Fısıltı aşamasıyla |
| Hesap kapatma | `open_sea` |
| Duraklat, Tur günlüğü | Altındaki ekran, karartılmış |
| Özet | Bitişe göre; aşağıda "Üç bitiş" |

**Beş kişiden biri vurulunca** yeni ekran açılmaz. Kural `politics.json` `named_crew_state`, cümleler `system_texts.json` `combat` ve `named_crew` içindedir.

| Nerede | Ne görünür |
|---|---|
| Savaş | Sınır, Tayfa değerinin açıklamasında hep yazar. Kayıp yaklaşınca niyet panelinin altında tek satır çıkar ve kişinin adını söyler |
| Savaş sonu | Emirden önce tek satır: kim, kaç vardiya. Ölümde önce kişinin kendi kayıp metni, ardından `named_crew.dead` |
| Bölüşme | Ağır yaralının öbeği durur, jetonu sargılıdır. Ölenin öbeği bir sonraki hesapta kalkar |
| Oylama, Madde oyu | "Oy kullanamıyor" satırı, nedeniyle |
| Döndüğü vardiyanın başı | `named_crew.recovered` |

**Üç bitiş.** Özet ekranı aynıdır, dünya değişir. Zafer: `harbour`, Fısıltı aşamasıyla; yarık açık. Battı: su altından bakış; `env_sea_*` `near` karosu ekranı doldurur, en üstte Abluka aşamasının ince ışığı kalır, çan bir kez çalar. Metin "Battı" yazar, altında neden battığı (`ports.json` `endings.sunk_in_combat` `cause_line`), sonra teslim olmama nedeni durur. İndirildi: `main_deck`, ışık yeni kaptanın üstünde; en ağır oyu kimin verdiği ve sebebi yazar (`endings.deposed_by_vote`). Üçü için de yeni çizim gerekmez. Kaybeden oyuncuya alay eden metin yazılmaz.

**Özetteki altı an.** İlk satır köken, son satır turu bitiren olaydır. Aradaki dördü, etkisi en büyük kayıtlardır: |pay| ÷ 5 + |sütun| + |güven| + kayıp Gövde ÷ 5 toplamı en yüksek olanlar. Eşitlikte sonraki kayıt seçilir, ekranda zaman sırasıyla dizilir. Seçimi ekran değil App yapar.

**Son avdan payın.** Son seferde ganimet alındıysa özetin son hesabında ayrı bir satırdır (`run.json` `final_voyage.final_score`). Eşiğe eklenmez, hiçbir şey açmaz. Ayartmanın emir düğmesinde önceden aralık olarak yazar: "Sana düşecek: yaklaşık {min}–{max}, eşiğe sayılmaz."

**Özetin alt düğmeleri.** "Yeni tura başla" ana düğmedir. "Aynı tohumla oyna" Yeni tur ekranını, tohum alanı bu turun tohumuyla dolu olarak açar. "Kaptanın defterini aç" Seyir defteri ekranını açar. Tohum alanı ve "Aynı tohumla oyna" 1.0'da herkese açıktır.

**Yedinci seferden sonra** Liman ekranında "Rota seç" düğmesinin üstünde "Turu burada bırak" düğmesi de durur; Duraklat'taki "Turu bırak" ile aynı onay kutusunu açar. Pay ile kese eşiğin altındaysa yanında tek satır yazar (`progression.json` `between_runs.abandoned_run.port_line`).

**Ayarlar sekmeleri** `accessibility.json` `group` alanından kurulur: Yazı ve görme (`text`, `vision`), Hareket (`motion`), Kumanda (`input`), Ses (`sound`), Anlama ve yardım (`understanding`, `assist`), Görüntü ve dil (`display`). Liste dikey kayar.

**En küçük düğme** 44×36 u'dur, içindeki yazı küçük de olsa. Yazı boyu yalnızca `ui-tokens.json` `type.scale_u` içindeki on bir değerden biridir.

**Boş, bekleyen ve hatalı durumlar.**

| Durum | Ne yazar |
|---|---|
| Bölüşecek para yok | "Bölüşmek için en az {threshold} sekizlik gerekir. Para ortak kasada kalır." Sayı o günkü toplam paydır |
| Söz yok | "Açık söz yok." |
| Kayıt bozuk | "Son kayıt okunamadı. Bir önceki kayıt açıldı: Sefer 3, vardiya 1." |
| Yetersiz kaynak | "Barut yetmiyor: 2 gerekiyor, 1 var." |

Hata metni ne olduğunu ve ne yapılacağını söyler. Özür dilemez.

### 13.1 Sahnenin akışı

Mürettebat sahnesi tek bir cümle değildir. Sohbet ekranı şu sırayla ilerler:

1. Odayı kuran metin (`setting`) tek başına, düz yazı tipiyle açılır; Devam.
2. Satırlar sırayla gelir. Solda yalnızca o an konuşanın büstü durur; konuşan değişince büst 80 ms geçişle değişir. Dinleyen ana karakter söz panelinin sağ üstünde 64×64 jetonuyla durur.
3. Kaptanın satırında büst değişmez, satırın başında kaptanın jetonu durur.
4. Grup konuşursa büst yerine `chr_cohort_token` çıkar, yuvanın ortasında ve iki kat büyük.
5. Seçenekler son satırla birlikte görünür.
6. Cevap (`reply`) seçeneklerin yerine yazılır; Devam. Yayın üçüncü adımında sonuç metni cevabın hemen altında, aynı ekranda durur.

- Söz panelinde aynı anda bir satır okunur ve kaçıncı satır olduğu yazar. "Önceki" düğmesi bir satır geri okur.
- Çarpışmada iki ana karakter konuşur; büst ile jeton yer değiştirir. Kişi dosyasının yerinde "İki kişi" paneli durur: ikisinin güveni, baktığı sütun ve etkilediği grup.
- Metnin akış hızını erişilebilirlik ayarı belirler. Devam tuşu önce satırı tamamlar, sonra ilerler.
- `setting` ve `reply` bir kişinin sözü değildir: Caslon değil, düz yazı tipiyle ve tırnaksız yazılır.

### 13.2 Savaş ekranının sabit yerleri

| Ne | Nerede | Nasıl |
|---|---|---|
| Etkin koşullar | Mesafe şeridinin altında, iki yanda | 24 u simge satırı. Seninkiler solda, düşmanınkiler sağda, en çok altı. Odaklanınca adı, etkisi ve süresi yazar. Altıdan fazlaysa sonuncunun yerinde "+2" durur ve hepsini açar |
| Önleme havuzu | Aynı satırda, kendi koşullarının başında | Kalkan (`prevention`) ve kalan sayı |
| Düşmanın teslim isteği | Niyet panelinin yerinde: niyet tek satıra iner, altına tuzlu kâğıt gelir | Ne gider, ne kalır, kaç tur geçerli, reddedersen ne olur. İki düğme: "Bayrağı indir" (onay kutulu), "Reddet" |
| Yaralanma uyarısı | Niyet panelinin altında tek satır | Yalnızca `named_crew_state.forecast` söyleyince |
| Odaktaki kartın tam metni | Emir sırası panelinin üstünde | Bölüm 7.1 |

Teklif bir önceki turun niyetinden doğar. Bu yüzden kâğıdın üstündeki tek satır **bu turun** niyetidir: adı, etkisi, batma tehlikesi (kural kitabı Bölüm 12). Odaklanınca açıklaması açılır. "Bayrağı indir" `ConcedeBattle`, "Reddet" `OfferOrDemandSurrender` (`reject_pending`) gönderir. Reddetmek turun tek emridir, o tur kart oynanmaz. Cevap vermeden kart oynanırsa teklif süresi dolunca düşer; kâğıt bunu yazar. Düşman kendi bayrağını indirmeyi önerirse aynı kâğıt "Kabul et" ve "Reddet" ile açılır.

---

## 14. Bölüşme ekranı

Oyunun kimliği iki ekrandır; birincisi budur. Sahne ırgat başıdır: yuvarlak, paradan parlamış tahta. Herkes çevresindedir.

### 14.1 Yerleşim

| Bölüm | İçerik |
|---|---|
| Sol, kâğıt | **Hesap defteri.** Yukarıdan aşağı tek yol: kasada duran, satış ve ücret, kesinti, borç, tazminat, kalan, ihtiyat, donatım, bölüşülecek, pay başına değer, ihtiyata dönen artan. "Kasada duran", hesaptan önce kasada olan paradır; 0 ise satırı çizilmez. Satırların toplamı böylece hep tutar. Sıra defterin kendi sırasıdır (`04` Bölüm 2.1) |
| Kâğıdın altı | **Üç ayar.** Donatım payı, ihtiyattan faturaya sayılan, bu limanda yapmayı düşündüğün işler (14.2, madde 5) |
| Orta, ırgat başı | **Dokuz öbek.** Üç grup, beş kişi, sen. Üstünde güven değişimi, altında tutar, pay sayısı, ad |
| Orta alt | Tek cümle, Kaptanın Payı ve ortak kasanın eski ve yeni değeri |
| Alt | **Dört tutum** ve seçilen tutumun alt seçeneği |
| Sağ alt | Paraları dağıt, basılı tutarak. "Sakla" seçiliyse önce onay kutusu |

Sikke resminin değeri `ceil(dört tutumdaki en büyük öbek / 22)` sekizliktir, ekran açılınca bir kez hesaplanır ve köşede yazar. Tutum değişince ölçek değişmez; öbekler karşılaştırılabilir kalır ve ekrana sığar.

### 14.2 Davranış

1. Ekran "Harfiyen böl" önizlemesiyle açılır, ama hiçbir şey onaylanmış değildir.
2. Odak bir tutuma gelince masa hemen değişir: sikke öbekleri, defter satırları, güven işaretleri, iki kasa. Farklar + ve − ile yazılır. Odaktaki tutum açık bir sözü tutuyor ya da bozuyorsa düğmede yazar: "Mercer'a verdiğin söz tutulur" ya da "bozulur" (`voyage.json` `promise_rules`).
3. "Payından vazgeç" alt seçeneği yarısıdır. Krizde (açık bir dert 3 ya da daha ağırsa veya rakip uyarısını verdiyse) "tamamı" da çıkar. Para mürettebata gider, ortak kasaya değil. "Birini ödüllendir" kişiyi sorar ve **rakibini adıyla**, rakibin açılacak ya da büyüyecek derdini de şiddetiyle ("Kayırma") yazar.
4. **Sakla** düğmesi, seçilmeden önce tutarı ve sınırı yazar: "33 sekizlik. Bir kese en çok 35 alır." Tutar ikisinden küçük olandır: satış ve ücretin yüzde 12'si ya da kesenin aldığı (`economy.json` `purse_holds_at_most`). Seçilince defter eksik tutarla yeniden yazılır, saklanan sikkeler senin öbeğinde kesik çizgiyle durur ve kâğıdın altında "Deftere girmeyen" satırı çıkar. Rooke'un göreceği **kesin** yazılır. Susma koşulu ve Rooke'un şu anki güveni yan yana durur. Düğme ve onay kutusu, kese saklanmadan önce iki sayıyı da söyler: "Rooke'un susması için {n}, hesap kapanırken {n+1} güven gerekir. Sus payı son denetimi atlatmaz." Üçüncü kesede şu cümle eklenir: "Güven en çok 5 olur. Bu keseler son denetimi geçemez."
5. **Üç ayar tutumdan bağımsızdır** ve hepsi defteri hemen yeniden yazar. Kuralları `economy.json` `outfitting_hold` ve `reserve` içindedir; komuttaki karşılıkları `outfitting_percent`, `reserve_draw`, `planned_action_ids`.
   - **Donatım payı:** dört düğme, yüzde 0, 50, 100, 125. Ekran 100'de açılır. 125'te "para kasada tutuldu" uyarısı ve Adalet kaybı görünür. Bölüşülecek tutarı toplam payın altına düşüren yüzde kapalıdır ve nedeni yazar.
   - **İhtiyattan say:** 0'dan başlar, oyun kaptan adına artırmaz. Üç düğme: 0, sınırın yarısı, sınırın tamamı; sayıyla yazar. Sınır, bu hesabın ihtiyatı ayrıldıktan sonra ihtiyatta duranın yarısıdır.
   - **Bu limanda yapacakların:** rüşvet, karaya izin, haber. İşaretlemek yalnızca faturayı büyütür, para ayırtmaz ve işi yaptırmaz. Kimin ödeyeceği burada sorulmaz; Liman ekranında memura rüşvet verirken, Temas ekranında devriyeyi satın alırken sorulur. Orada kasa düğmesi bedeli yazar: Adalet −1; "Sandıktan rüşvet çıkmaz" yürürlükteyse Adalet −2 ve "Sözün 6 vardiya Madde oylarında sayılmaz". Kendi payın düğmesinde bu bedel yoktur. Limanın sunmadığı iş görünmez.
6. Onaydan sonra gösterim: defter satırları sırayla kapanır, öbekler soldan sağa konur, **senin payın en son** konur. Bu canlandırma en çok 4 saniye sürer ve bir tuşla atlanır. Sonra en çok üç kişinin tek satırlık tepkisi (`system_texts.json` `division`) masanın üstünde belirir. Tepkiler **kendiliğinden kaybolmaz**; oyuncu "Devam" diyene kadar kalır.
7. Kaptanın Payı hiçbir zaman ortak kasayla toplanmaz. İkisi farklı simge, farklı renk, farklı sikke resmidir.

### 14.3 Özel durumlar

| Durum | Ekran |
|---|---|
| Donatım %0 iken bile bölüşülecek tutar hesabın toplam payından az (herkes gemideyken ve kaptan 4 pay alırken 37) | Öbekler boş, tek açıklama satırı, düğme "Satışı bitir" olur |
| Hesap yalnızca düşük bir donatımla bölünebiliyor | Tutmayan yüzdeler kapalı. "Paraları dağıt" düğmesinin yanında "Satışı bitir" de açık durur |
| Ödenmemiş vadeli borç veya tazminat var | Bölüşme açılmaz; o satır işaretlenir ve ödeme düğmesi çıkar |
| Kaptanın payı 8'den az | "Birini ödüllendir" kapalı: "Vereceğin kadar payın yok. En az 8 gerekir, payın {available}." (`07` TK-04, `allocation_too_small`) |
| Satış ve ücret 100'den az veya Rooke yok | "Sakla" kapalı, nedeni yazılı |
| Açık dertlerin en ağırı 3'ün altında ve uyarı verilmemiş | "Payının tamamı" alt seçeneği **hiç görünmez**, yalnızca "yarısı" kalır |
| Beş kişiden biri öldü | Açık hesapta öbeği durur. Bir sonraki hesapta kalkar, pay toplamı ve defterdeki pay sayısı değişir |
| Beş kişiden biri ağır yaralı | Payını alır; öbeği durur, jetonu sargılıdır, tepki satırı söylemez |
| Son hesap (hesap kapatılırken) | Kapanış ekranında sorulur; "Sakla" sunulmaz, farkları Bölüm 13 sayar |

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
3. Kesin oy belirsiz gösterilmez. Belirsiz oy kesin gösterilmez. Puan 0 ise "3'te 2 senin", −1 ise "3'te 1 senin". Sakin Sular'da kararsız oyun yanında "bu zorlukta senin" yazar; Açık Deniz'e ilk geçişte oylama ekranı farkı bir kez söyler.
4. Son söz seçilince ilgili jetonlar şerit değiştirir ve çubuk yeniden dizilir. Onaylanana kadar geri alınır. Bedeli (pay, söz, sonradan ortaya çıkma) aynı düğmede yazar.
5. Bir şeritte dörtten çok kişi varsa jetonlar dar biçime geçer. Sekiz kişi tek şeride sığar.
6. Oy kullanamayan kişi (ölü ya da ağır yaralı) şeritlerde yoktur; şeritlerin altında "Oy kullanamıyor" satırında nedeniyle durur.
7. **Açılış.** Kesin oylar yerinde durur. Kararsızlar sabit kimlik sırasıyla tek tek yürür: önce −1, 0 veya +1 görünür, sonra adım sesi, sonra taraf. Kişi başı 600 ms.
8. **Sonuç.** Kaldıysan "Hâlâ kaptansın" ve "dertler yerinde duruyor" yazar. İndirildiysen yeni kaptanın adı yazar ve tur özetine geçilir. Kararsızların attığı adım her iki sonuçta da listelenir.
9. Oylama bir sayı gösterisi değildir. Müzik oylamada susar, yalnızca güverte ve adım duyulur.

### 15.3 Oylamadan önce

Oyuncu bu ekrana hazırlıksız düşmez. Önce üç yerde aynı oy çubuğunu görür: mürettebat panelinde, dilekçede ("Bugün oylama olsa") ve meydan okuma uyarısında. Çubuk her yerde aynı biçim, aynı sıra, aynı renktedir. Son seferin sonundaki sayımda da (`SupportCounted`), oylama olmayacak olsa bile her turda bir kez görünür.

### 15.4 Madde oyu aynı paneli kullanır

Maddeler ekranında bir oy verene odaklanınca aynı panel açılır; başlığı **"Neden böyle oy veriyor?"** olur. Üç satır vardır ve toplamları o kişinin puanına eşittir:

| Satır | Nereden |
|---|---|
| Yeni Maddeyi ne kadar ister | `voter_leanings`, teklif edilen Madde |
| Eskisini ne kadar isterdi | `voter_leanings`, yürürlükteki Madde, ters işaretle |
| Senin sözün | Desteklersen güven adımı, karşı çıkarsan tersi. Sözün sayılmıyorsa 0 ve kalan vardiya |

Puan 1 ve üstüyse evet, değilse hayır. Bu oyda kararsız yoktur, bu yüzden üç daire çizilmez. "Teklifi destekle" düğmesi, geçerse Adaletin ne olacağını yazar: kendi payını azaltan teklifte +1, artıranda −2. Artıranda, görevdeki Mercer ile Baptiste'in güveninin de 1 düşeceği yazar. Mürettebatın teklifinde "Karşı çık" düğmesi, teklif edenin adını ve "Güven −1" yazar; kendi teklifine karşı çıkmanın bedeli yoktur. Formülün sahibi Maddeler sözleşmesi 6.2'dir.

### 15.5 Dilekçe

İmzalar bir çemberin çevresine atılır. Bu, denizcilerin belgelenmiş bir dilekçe biçimidir. Kimse listenin başında değildir. Kalın imza grubu veya ana karakteri, ince imza tek kişiyi gösterir. Denizciler bunu 1627'de, bir korsan kumpanyası da 1720'lerin başında kullandı (`tarih-denetimi.md` bölüm 2.5). Yani 1717'de bilinen bir biçimdir.

---

## 16. "Neden değişti?"

Ekrandaki **her sayı** bu soruyu cevaplar. `[P]`

- W veya Y, odaktaki sayının geçmişini sağdan açar. Odakta sayı yoksa ekranın en önemli sayısı açılır.
- Pencerede: şimdiki değer, sonra en yeniden eskiye değişimler. Her satır: **değişim, olay, yer ve zaman, nasıl bilindiği** ("herkes gördü", "Rooke'un defteri", "Shaw bildirdi", "kural").
- En az son beş değişim gösterilir. "Bütün kayıt" tur günlüğünü açar.
- Satırların toplamı başlangıç değerinden şimdikine ulaşır.
- Güven satırından sebep olan sütuna, sütun satırından sebep olan olaya geçilir. Zincir: olay → sütun → kişi → grup → oy.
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
| `mus_politics` | Dilekçe, uyarı | `bed`, `tension`, `release` | Dilekçede `bed`, uyarıda `tension`. Oylama başlayınca **susar**. Kaptan kalırsa `VoteResolved` sonunda `release` |
| `mus_ends` | Üç bitiş | `won`, `sunk`, `deposed` | Her biri 40–60 sn |

Her parçanın uzunluğu, hızı ve tonu varlık listesinin `notes` sütunundadır `[T]`. Ton hepsinde re minördür, böylece bir işaret öbürüne bağlanır.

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
- Pencere odağı kaybolunca ses 200 ms'de susar; `accessibility.mute_in_background` bunu kapatır. `accessibility.mono` bütün yolları tek kanala indirir.
- **Kanal ve boy.** Kısa sesler (`sfx_*`, `voc_*`) tek kanal, ortam ve müzik iki kanaldır. En uzun boylar `[T]`: arayüz sesi 250 ms (odak 40 ms, basılı tutma sesi 700 ms); sikke, kâğıt, kilit ve adım 800 ms; kişi sesi 900 ms; isabet, su, halat, yelken, tulumba ve rampa 1,5 sn; top, tüfek, çan, tahta ve kalabalık 3 sn; `sfx_water_rising` 8 sn.

### 17.4 Kritik sesler ve yazıları

Aşağıdaki seslerin her biri aynı anda **görünür**. "Önemli" ayarı bunları, "Hepsi" ayarı öbür sesleri de yazar.

| Ses | Olay (07 TK-04) | Türkçe yazı | English caption | Görsel karşılığı |
|---|---|---|---|---|
| `sfx_ship_bell__watch` | `WatchStarted` | [Çan. Vardiya başladı] | [Bell. A new Watch begins] | Üst şeritte vardiya sayısı yanar |
| `sfx_ship_bell__alarm` | `ContactSighted` | [Çan hızlı çalıyor] | [The bell rings fast] | Temas paneli açılır |
| `sfx_ship_bell__last` | `SunkLatched`, `ship` değeri `player` | [Çan son kez çalıyor] | [The bell rings for the last time] | Gövde 0, ekran kararır |
| `sfx_gun_fire` | `CardMoved` (`from: queue`), top kartı | [Bizim borda ateşi] | [Our broadside] | Namlu dumanı, kendi bordanda |
| `sfx_gun_far` | Düşman niyetinin ilk `DamageApplied` olayı: hedef `player.hull` ya da `player.rigging`, mesafe takip ya da ateş | [Düşman topları] | [Enemy guns] | Namlu dumanı, düşman bordasında |
| `sfx_shot_hull` | `DamageApplied`, hedef `player.hull`, gerçek hasar 0'dan büyük | [Gövdeye isabet] | [Hit on the hull] | Gövde çubuğu değişir |
| `sfx_shot_rig` | `DamageApplied`, hedef `player.rigging`, gerçek hasar 0'dan büyük | [Armaya isabet] | [Hit in the rigging] | Arma çubuğu değişir |
| `sfx_boarders` | `RangeChanged`, yeni mesafe `alongside`; ya da rampa kartının `CardMoved` olayı | [Rampacılar güvertede] | [Boarders on deck] | Mesafe "Borda" olur |
| `sfx_pump__fast` | Savaşta `DamageApplied` (`player.hull`), savaş dışında `HullChanged`; `after` ilk kez %33 veya altına inince | [Tulumba hızlandı] | [The pump quickens] | Gövde simgesi yanıp sönmez, çerçeve alır |
| `sfx_feet_cross` | `VoteResolved` gösteriminde bir kişinin adımı | [{name} senin yanına geçti] ya da [{name}, {rival} tarafına geçti] | [{name} crosses to your side] or [{name} crosses to {rival}] | Jeton şerit değiştirir |
| `sfx_feet_group` | `VoteResolved` gösteriminde bir grubun adımı | [{group} senin yanına geçti] ya da [{group}, {rival} tarafına geçti] | [The {group} cross to your side] or [The {group} cross to {rival}] | Jeton şerit değiştirir |
| `sfx_crowd_reaction__approve` | `AccountDivided` ile gelen `RelationshipChanged` olaylarının mutlak değerce en büyüğü artıysa | [Güvertede memnun mırıltı] | [Approving murmur on deck] | Tepki satırı |
| `sfx_crowd_reaction__grumble` | Aynı olay eksiyse | [Güvertede homurtu] | [Muttering on deck] | Tepki satırı |
| `sfx_crowd_reaction__hush` | `ChallengeActivated` | [Güverte sustu] | [The deck goes quiet] | Oylama ekranı açılır |
| `sfx_water_rising` | `RunEnded`, `loss_reason` değeri `sunk_in_combat` | [Su doluyor] | [Water coming in] | Batma ekranı |

Kartın sesini `combat/cards.json` içindeki `tags` seçer. **Top kartı:** `fire` etiketi olan ve `small_arms` etiketi olmayan kart, bir de `card.warning_shot`. **Rampa kartı:** `assault` etiketi olan kart. Düşman borda bordayken ateş ederse yalnızca isabet sesi duyulur. Aynı turda aynı yazı bir kez çıkar.

Yazı alt şeridin üstünde, koyu zeminde durur. Kendiliğinden kaybolmaz: yenisi gelince yukarı kayar, oyuncu tuşa basınca kapanır, günlükte kalır. Sesin yönü yalnızca kuralların bildiği yerde yazılır; savaş kurallarında sancak ve iskele yoktur, bu yüzden hiçbir yazı yön söylemez.

### 17.5 Öbür seslerin olayları

"Hepsi" ayarı bu sesleri de yazar. Arayüz seslerinin yazısı yoktur, çünkü oyuncunun kendi basışıdır. Olayı yazmayan ses arayüzündür: komut göndermez, çekirdeğin haberi olmaz. Rastgele aralıkları sunum kendi zarıyla seçer; oyunun rastgele akışlarına dokunmaz.

| Ses | Ne zaman | Türkçe yazı | English caption |
|---|---|---|---|
| `sfx_shot_water` | Top kartının `CardMoved` olayından aynı kartın `DamageApplied` olayı çıkmadıysa; `card.warning_shot` oynanınca | [Gülle suya düştü] | [Shot falls in the water] |
| `sfx_muskets` | `small_arms` etiketli kartın `CardMoved` olayı (`from: queue`); düşman niyetinin `player.crew` hedefli `DamageApplied` olayı, mesafe borda değilse | [Tüfek yaylımı] | [Musket volley] |
| `sfx_sail_handling` | `maneuver` etiketli kartın `CardMoved` olayı, top kartları dışında; `DepartedPort` | [Halatlar ve yelken] | [Ropes and canvas] |
| `sfx_rope_part` | `SystemConditionApplied`, `condition.system.torn_rigging` ya da `condition.system.dismasted` | [Bir halat koptu] | [A line parts] |
| `sfx_wood_strain` | Denizde Gövde %66 ve altındayken her 40–90 saniyede bir | [Kaburgalar gıcırdıyor] | [The timbers creak] |
| `sfx_pump__slow` | Denizde Gövde %34–66 arasındayken `amb_below_deck` ile birlikte sürer | [Tulumba çalışıyor] | [The pump is working] |
| `sfx_coin_single` | `AccountDivided` gösteriminde her öbek | [Donuk sikke sesi] | [Dull clink of coin] |
| `sfx_coin_captain` | Aynı gösterimde senin öbeğin, en son | [Parlak sikke sesi] | [Bright clink of coin] |
| `sfx_coin_hidden` | `DivisionStanceChosen`, `conceal` | [Beze sarılı bir kese] | [A purse wrapped in cloth] |
| `sfx_chest_lock__open`, `__close` | Satış ekranı açılırken; `AccountDivided` ya da `PortSalesFinished` sonunda | [Üç kilit açılıyor], [Üç kilit kapanıyor] | [Three locks open], [Three locks close] |
| `sfx_ledger_page__turn`, `__write`, `__strike_out` | Hesap defteri açılırken; `AccountDivided` gösteriminde her satır kapanırken; `ArticleSetChanged` olunca eski Maddenin üstü çizilirken | [Sayfa çevrildi], [Kalem yazıyor], [Bir satırın üstü çizildi] | [A page turns], [A pen writes], [A line is struck out] |
| `sfx_paper_petition` | `PetitionRaised`, `ArticleProposed` | [Kalın bir kâğıt açıldı] | [A heavy sheet unrolls] |
| `voc_*__weigh` | `DialogueStarted`, sahnenin konuşanı | [{name} duraksıyor] | [{name} hesitates] |
| `voc_*__agree`, `voc_*__refuse` | `DialogueOptionChosen` sonrası o kişinin `RelationshipChanged` olayı artı ya da eksiyse | [{name} onaylıyor], [{name} beğenmedi] | [{name} approves], [{name} disapproves] |
| `voc_*__effort` | Kişinin zabit kartı savaşta `CardMoved` (`from: queue`) olunca | [{name} zorlanıyor] | [{name} strains] |
| `sfx_ui_focus`, `sfx_ui_select`, `sfx_ui_refuse` | Odak değişince; açık seçenek seçilince; kapalı seçeneğe basılınca | — | — |
| `sfx_ui_commit__rise`, `__done` | Basılı tutarken; tutma tamamlanınca | — | — |
| `sfx_ui_paper__open`, `__close`, `sfx_ui_why` | Kâğıt panel açılıp kapanırken; "Neden değişti?" açılınca | — | — |

Yazıların veri dosyası `ui.tr.po` ve `ui.en.po`'dur (paket M3-06); anahtar `caption.` ile başlar ve sesin adını taşır, örneğin `caption.sfx_gun_far`. Süren ortam sesi ekran değişince bir kez yazılır.

| Ortam sesi | Hangi hâli ne zaman çalar | Türkçe yazı | English caption |
|---|---|---|---|
| `amb_sea_open` | Deniz ekranları ve savaş. Rotada `calm` varsa `calm`, `storm` varsa `storm`, yoksa `fresh` | [Sakin deniz], [Fırtınalı deniz], [Rüzgâr ve dalga] | [Calm sea], [Storm at sea], [Wind and waves] |
| `amb_rain` | `env_rain` çiziliyorsa aynı hâliyle: `light`, `heavy` | [Hafif yağmur], [Sağanak] | [Light rain], [Heavy rain] |
| `amb_below_deck` | `captain_cabin`, `hold`, `surgeon_corner`, `chart_table` sahneleri. Gövde %66 üstündeyse `quiet`, değilse `working` | [Güverte altı sessiz], [Güverte altında tulumba] | [Quiet below deck], [The pump below deck] |
| `amb_nassau`, `amb_harbour_island` | O limanın ekranları. Baskı aşaması 1–2 `open`, 3–5 `patrol` | [Liman kalabalık], [Liman suskun] | [Busy harbour], [Hushed harbour] |
| `amb_deck_crowd` | Meydan okuma uyarısı ve bölüşme `restless`, oylama `split`; `ChallengeActivated` anında ve İndirildi ekranında `silent` | [Güverte huzursuz], [Güverte ikiye ayrıldı], [Kimse konuşmuyor] | [Restless deck], [The deck is split], [Nobody speaks] |

---

## 18. Taslak dosyası nasıl okunur

`arayuz-taslaklari.html` gri kutu değil, paletli taslaktır. Resimler tarayıcıda çizilen yer tutuculardır: ışık, ölçek ve boşluk doğrudur, çizim kalitesi hedef **değildir**.

| Tuş | Ne yapar |
|---|---|
| Q, E veya alttaki çubuk | Önceki, sonraki ekran |
| Oklar, Enter | Gez, seç |
| W | Neden değişti? |
| N | Ekran notu: soru, kesin, tahmini, gizli, ana eylem |
| Tab | Sayfa değiştir (büyük yazılı iki ekranda), ayarlarda sekme değiştir |
| H | Üst şeridi çevir |
| G | Klavye veya kumanda resimleri |
| B | Alttaki taslak çubuğunu gizle |
| Esc | Pencereyi kapat; pencere yoksa Duraklat panelini aç |

Çalışan parçalar: savaşta kart sırası, sıra değiştirme ve odaktaki kartın tam metni; düşmanın teslim çağrısı; bölüşmede dört tutum, donatım, ihtiyat ve işaretlenen iş; sohbette ve çarpışmada satırların akışı; oylamada son sözler ve sonuç; haritada rotalar; kapanışta dört soru ve son bölüşmenin iki ayarı; Duraklat panelinin düğmeleri; ayarlarda altı sekme, karşıtlık, renk takımı, yazı tipi ve arka plan karartma. Belli bir durumu açan adres ekleri (`#bolusme?crisis=true`, `#kapanis?k=2`, `#hesap?audit=fail` ve öbürleri) dosyanın başındaki açıklamada yazar. Taslakta iki ekran büyük yazıyı gösterir: "Olay %150" ve "Bölüşme %200". Dosya, yazı tipleri kurulu değilse bilgisayardaki benzer tipleri kullanır; satır kırılmaları gerçek tiplerde biraz değişir.

**Yapılan denetim.** 23 ekran, 103 durumda betikle tarandı: taşan, panelinden çıkan ya da üst üste binen yazı yok; 44×36 u'dan küçük düğme yok; yazı boyları `type.scale_u` içindeki değerler (ana menüdeki ad yazısı yazı değil resimdir). Karşıtlık çiftleri `ui-tokens.json` içinde ayrıca hesaplıdır. Düğmelere yalnızca oklarla ulaşıldığı 23 ekranın hepsinde sınandı; gerçek arayüzde M3-05'te yeniden bakılır. Tarama yedek yazı tipleriyle yapıldı; gerçek yazı tipiyle M3-06'da yinelenir. **İnsanla kullanım testi yapılmadı.**

---

## 19. İlk oynanabilir dilimin varlık toplamı

Kapsam: Bahama Sığlıkları, Nassau ve Harbour Adası, 36 kart, üç zorunlu düşman gövdesi, beş ana karakter, Harrow, iki kaptan gövdesi. Kıyı gemisinin armasına ve uzaktan çizilen her düşmana ayrı satır açıldı, çünkü motor gemi resmini küçültmez.

**Kapsam yalnızca çizimi sınırlar.** M3 yapımı üç bölgeyi, altı limanı ve yazılmış bütün temasları kurallarıyla taşır. Çizimi olmayan yerin geçici eşlemesi aşağıdadır; M4'te silinir.

| Çizimi olmayan | M3'te yerine geçen |
|---|---|
| Öbür iki bölgenin denizi, `env_sea_<bölge>` | `env_sea_bahama` |
| Öbür iki bölgenin haritası | `map_bahama_chart` |
| Öbür dört limanın arkası, ev sırası ve sesi | `port_harbour_back`, Harbour Adası'nın sırası (Bölüm 10.2), `amb_harbour_island` |
| Donanma Korveti | `ship_hired_sloop_*` |
| Kıyı gemisi, üç direkli tüccar, Kayıtlı İspanyol Tüccarı; çizimleri öncelik 2'dir | `ship_snow_*` |
| Rakip korsan; çizimi öncelik 2'dir | `ship_privateer_*` |

Öncelik 2 çizim M3'te hazırsa eşleme değil çizimin kendisi kullanılır. Yerine geçen gemi, bayrak ve figür yerlerini de kendi gövdesinden alır (Bölüm 10.3).

| Tür | Satır | Çıktı (kare veya dosya) | Öncelik 1 satırı |
|---|---:|---:|---:|
| Deniz, gök, hava | 12 | 54 | 11 |
| Gemi | 22 | 147 | 13 |
| Liman | 9 | 45 | 8 |
| İç mekân ve üstten sahne | 7 | 13 | 7 |
| Olay sahnesi ve eşyası | 18 | 63 | 9 |
| Karakter | 17 | 58 | 14 |
| Kart resmi ve çerçeve | 22 | 31 | 22 |
| Simge ve tuş resmi | 19 | 168 | 16 |
| Arayüz, yazı tipi, harita | 9 | 23 | 7 |
| Efekt | 10 | 78 | 7 |
| **Görsel toplam** | **145** | **680** | **114** |
| Ses ve müzik | 45 | 120 | 32 |
| **Genel toplam** | **190** | **800** | **146** |

CSV'de `states` alanı noktalı virgülle ayrılır; `durum*kare` biçimi hareket karesi sayısıdır. Her `state` için onu seçen bir kural vardır: sahne katmanlarında Bölüm 7.3, gemide 5.2 ve 5.3, büstte 6.1, simgede 8, efektte 9 ve 10.3, seste 17. `size_px` içinde `u` ile biten ölçü arayüz birimidir. Notlardaki x ve y, 640×360 güvenli alanın sol üst köşesinden ölçülür (Bölüm 7.3). `source_method`: `ai_draft_cleanup`, `hand_pixel`, `hand_vector`, `engine_drawn`, `recorded_foley`, `licensed_library`, `composed`.

**Üretim sırası.** (1) dört hedef kare, (2) beş jeton ve simgeler, (3) Good Intent ve üç düşman, (4) beş büst, (5) kart resimleri, (6) ikinci liman ve öncelik 2.

**Kısma sırası.** Öncelik 2 satırlar; sonra ikinci limanın özel arka planı; sonra kart resmi 19'dan 12'ye. Beş ana karakterin beş ifadesi, bölüşme sahnesi ve oylama sahnesi kısılmaz.

---

## 20. Kabul ölçütleri

| Kod | Ölçüt | Nasıl bakılır | Durum |
|---|---|---|---|
| V1 | Metin çiftleri 4,5:1, yüksek karşıtlıkta 7:1 | `ui-tokens.json` hesabı (235 çift) ve taslakta betik | Hesap geçti; en düşük yazı 4,52, yüksek karşıtlıkta 7,78 |
| V2 | Taslakta taşma, binme, ulaşılamayan düğme yok | Betikle tarama | Taşma ve binme geçti (hedef yazı tipleriyle M3-06'da yinelenir). Oklarla ulaşma 23 ekranın hepsinde geçti; gerçek arayüzde M3-05'te yinelenir |
| V3 | Dünya görselinde palet dışı ve yarı saydam piksel yok | `tools/check_art.py` | M1-26'da yazılır, ilk hedef kareden önce biter; M3-22 onu CI'da çağırır |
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
