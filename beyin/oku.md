# Beyin nasıl çalışır

Bu klasör projenin hafızasıdır. Claude ve Codex her oturumun başında burayı okur, sonunda günceller. Senin bir şey çalıştırman gerekmez.

| Sayfa | Ne tutar |
|---|---|
| [simdi.md](simdi.md) | Proje şu an nerede, sıradaki adım ne |
| [kararlar.md](kararlar.md) | Alınan kararlar, hangisi senin |
| [planlananlar.md](planlananlar.md) | Sıradaki ve sonraki işler |
| [istenmeyenler.md](istenmeyenler.md) | Bilerek yapılmayacaklar |
| [acik-sorular.md](acik-sorular.md) | Cevap bekleyenler |
| [gunluk.md](gunluk.md) | Ne yapıldı, en yenisi üstte |
| `durum.json` | Hangi dosyanın işlendiği. Elle düzenlenmez |

**Döngü.** Oturum açılınca `simdi.md`, son kayıtlar ve işlenmemiş değişiklikler yapay zekâya verilir. Bir dosya değiştiyse oturum, beyin güncellenmeden kapanmaz. Senin elle yaptığın değişiklikler de bir sonraki oturumda görünür.

**Sen ne yapabilirsin?** Bir şeyi istemediğini ya da değiştirdiğini söylemen yeter. Sayfaları elle de düzeltebilirsin.

**Sınırları.** Kararı yapay zekâ yazar, bu yüzden yanlış anlayabilir. `python3 tools/beyin.py kontrol` eksik kararı ve kırık bağlantıyı bulur, yanlış yorumu bulamaz. Codex kancaları ilk açılışta bir kere onay ister (`/hooks`).

**Komutlar:** `degisen`, `isle "ne yapıldı ve neden"`, `kontrol`. İki dal birleşirken `durum.json` çakışırsa birini seçip `isle` çalıştırmak yeter.
