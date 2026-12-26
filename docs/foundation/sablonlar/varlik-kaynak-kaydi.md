# Varlık kaynak kaydı

**Ne işe yarar:** Bir görselin, sesin veya yazı tipinin nereden geldiğini ve insanın ona ne yaptığını gösterir. Mağaza bildirimi, künye ve olası bir hak sorusu bu kayda dayanır.
**Kural:** Her varlık için bir kayıt. İş biterken doldurulur, sonradan hatırlanarak değil. Boş `license` veya `ai_used` alanı sürümü durdurur.

**Nereye konur:** Depoya: `art/records/<asset_id>.kaynak.md`. Katmanlı kaynak dosyanın kendisi depoya girmez, özel klasörde durur (`08` Bölüm 11.2). Depo herkese açıktır; bu kayda kişi adı yerine kod, sözleşme yerine numarası yazılır.
**Manifest ile ilişkisi:** `(m)` işaretli alanlar M3-22'den sonra `game/assets/manifest.json` içinde tutulur ve oradan okunur; bu dosyada yalnızca uzun açıklamalar kalır. M3-22'ye kadar hepsi burada durur. Alanların tanımı: `docs/foundation/08-gorsel-ses-arayuz.md` Bölüm 11.3.

Çizgiden sonrası kopyalanır.

---

# Kaynak kaydı: `[asset_id]`

## 1. Kimlik

| Alan | Değer |
|---|---|
| `asset_id` (m) | [ilk-dilim-varlik-listesi.csv ile aynı] |
| `type`, `states`, `size_px` (m) | |
| Kısa tarif | [ne, nerede görünür, hangi durumlar] |
| `owner` (m), yapan | [kişi veya şirket kodu] |
| `approver` (m), onaylayan | [yapan kişi olamaz] |
| `storage` (m) | `public` / `private` |
| `source_path`, `export_paths`, `sha256` (m) | [özel klasördeki dosyada yol o klasöre göre] |
| Bitiş tarihi | |

## 2. Köken

Birini işaretle.

- [ ] Sıfırdan elle yapıldı
- [ ] Yapay zekâ taslağı + elle yeniden çizim (Bölüm 4 zorunlu)
- [ ] Lisanslı kütüphane (Bölüm 3 zorunlu)
- [ ] Kendi kaydımız (ses): yer, tarih, aygıt, kayıttaki kişilerin izni
- [ ] Sözleşmeli kişi yaptı: `contract_ref` (m) ve teslimdeki devir belgesinin tarihi

**Bakılan referanslar**

| Ne | Bağlantı veya kitap, sayfa | Kullanım |
|---|---|---|
| | | yalnızca bakıldı / içine girdi |

"İçine girdi" ise onun da lisansı Bölüm 3'e yazılır.

## 3. Lisans

| Alan | Değer |
|---|---|
| `license` (m) | [ör. CC0-1.0, OFL-1.1, Sonniss GDC, "eser sahibi: şirket"] |
| Alındığı sayfa ve tarih | |
| Lisans metninin kopyası (`license_record`, m) | [`art/records/licences/` altındaki dosya adı; indirildiği gün kaydedilir] |
| Ticari kullanım | evet / hayır. Hayırsa varlık kullanılmaz |
| Değiştirme izni | evet / hayır |
| Künye satırı gerekiyor mu | evet: [tam metin] / hayır |
| Dosyayı herkese açık depoda dağıtma izni (`public_redistribution`, m) | evet / hayır. Hayırsa ya da belli değilse `storage` `private` olur |

## 4. Yapay zekâ

| Alan | Değer |
|---|---|
| `ai_used` (m) | `none` / `draft_only` |
| `ai_tool`, `ai_model_version` (m) | [araç, model ve sürüm] |
| Hesap planı ve o günkü koşulların kopyası | [ücretli plan; dosya adı] |
| `ai_prompt_file`, `ai_seed` (m) | |
| `ai_inputs` (m) | [verilen resimler; hepsinin hakkı bizde mi] |
| Taslakların yeri | özel klasörde `ai_drafts/<asset_id>/` |

- [ ] Yaşayan sanatçı, oyun veya film adı istemde yok
- [ ] Gerçek kişinin yüzü girdi olarak verilmedi
- [ ] Başkasının işi, izni olmadan modele yüklenmedi

## 5. İnsan eli

**`human_work_notes` (m):** [Hangi katman elle çizildi? Ne silindi, ne eklendi, ne değişti? En az üç somut cümle. "Temizlendi" yetmez.]

**`human_minutes` (m):** [dakika]

| Elle yeniden çizilmesi zorunlu | Var mı | Yapıldı mı |
|---|---|---|
| Yüz | | |
| El ve parmaklar | | |
| Silüet | | |
| İp ve arma | | |
| Bayrak | | |

**Kanıt:** Önceki ve sonraki hâlin yan yana görüntüsü: [dosya adı]

## 6. Denetim

- [ ] Palet dışı ve yarı saydam piksel yok (betik)
- [ ] 1280×800 ve 1920×1080'de oyunun içinde görüldü
- [ ] Gri tonda okunuyor
- [ ] Resmin içinde okunur yazı yok
- [ ] Tarih hataları listesi okundu (`08` Bölüm 1.3): `history_checked_by` (m) [ad]
- [ ] Hassas etiket (m): yok / `slavery` / `colonial_violence` / `coercion` / `medical`. Etiket varsa dış göz: [ad, tarih]
- [ ] Ses ise: döngüde tık yok, tavanı aşmıyor, kritikse yazısı var

## 7. Mağaza bildirimi

`store_disclosure` (m): `none` / `pre_generated_ai`

`ai_used` alanı `draft_only` ise bu alan `pre_generated_ai` olmak zorundadır.

## 8. Onay

| Karar | Kim | Tarih | Not |
|---|---|---|---|
| kabul / geri döndü | | | |
