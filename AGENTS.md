# The Captain's Share: çalışma kuralları

Kullanıcıyla Türkçe ve sade konuş. Kullanıcı projenin sahibidir; kod okumak zorunda kalmamalı.

## Önce oku

1. [beyin/simdi.md](beyin/simdi.md): proje nerede, sıradaki adım ne. Oturum başında kendiliğinden verilir.
2. İşine değen yer: [omurga](docs/foundation/00-omurga.md) hangi dosyanın neyin sahibi olduğunu söyler.
3. Bir şey önermeden önce [beyin/istenmeyenler.md](beyin/istenmeyenler.md).

## Beyni güncel tut

Bir şey değiştirdiysen bitirmeden önce ilgili beyin sayfasını düzelt ve şunu çalıştır:

    python3 tools/beyin.py isle "ne yapıldı ve neden, tek cümle"

- Kullanıcı yeni bir şeye karar verdiyse: `docs/production/decision-log.csv` dosyasına satır, `beyin/kararlar.md` sayfasına sade Türkçesi, `docs/foundation/okuma/kararlar.json` dosyasına metni; sonra `python3 tools/foundation/karar_sayfasi.py --damga`.
- Kullanıcı bir şeyi istemediğini söylediyse: `beyin/istenmeyenler.md`.
- Kendi aldığın kararı kullanıcının kararı gibi yazma. Kayıtta `By delegated authority on <tarih>` diye başlat; kullanıcınınkini `By explicit user decision on <tarih>` diye.
- `beyin/durum.json` elle düzenlenmez.

## Değişmeyenler

- On kilitli karar ve `[P]` kuralları yalnızca kullanıcı değiştirir ([liste](docs/foundation/00-omurga.md)).
- Sayı ve içerik `prototypes/foundation/` ve `prototypes/articles/` içindedir; belgede tekrar edersen aynı kalmalarından sen sorumlusun. `prototypes/{combat,economy,politics}` donmuş kanıttır, dokunma.
- Bot sonucunu ya da yapay zekâ denetimini insan denemesi diye anlatma.
- GitHub deposu herkese açıktır. Lisanslı ses, ücretli yazı tipi, katmanlı çizim dosyası, kişisel bilgi ve anahtar girmez.
- Oyun kodu iş paketi sırasıyla başlar: [üretim belgesi](docs/foundation/09-uretim-ve-hazirlik.md), Bölüm 2.2.

## Commit ve depo

Kullanıcının 2026-12-26 tarihli kuralı: iş ilerledikçe commit atılır, gün sonunda depoya gönderilir. Aşağıdakiler bunun çalışma ayrıntısıdır.

- Denetimleri geçen her parçayı konusuna göre ayrı commit yap, günün işini tek yığın hâlinde bekletme. Geçmeyen bir denetim varsa commit mesajında söyle.
- Gün sonunda çalışılan dalı GitHub'a gönder. `main` dalına birleştirmeden önce kullanıcıya sor.
- Göndermeden önce gizli bilgi, kişisel veri ve lisanslı dosya taraması yap; depo herkese açıktır.

## Denetimler

Birbirinden bağımsızdır, aynı anda çalıştır:

    python3 tools/verify_foundation.py
    python3 tools/verify_m0_week2.py
    python3 tools/verify_m0_week3.py
    python3 tools/beyin.py kontrol
    python3 -m unittest tests.test_verify_foundation
    python3 -m unittest tests.test_verify_m0_week2
    python3 -m unittest tests.test_verify_m0_week3
    python3 -m unittest tests.test_beyin
    python3 -m unittest discover -s tests/project_audit -t .
    python3 -m unittest tests.test_okuma
    python3 -m unittest tests.test_karar_sayfasi

Kart, düşman veya savaş kuralı değiştiyse `tools/foundation/combat_sim.py --lint` ve `--measure`; para, siyaset veya sefer kuralı değiştiyse `tools/foundation/run_sim.py`.
