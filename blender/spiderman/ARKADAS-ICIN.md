# 3D Spider-Man kostümünü uygulamaya ekleme (Claude için talimat)

Bu dosyayı Claude Code'a ver ve şunu yaz: **"blender/spiderman/ARKADAS-ICIN.md dosyasını oku ve adım adım uygula."**

---

## Claude'a: görev

Bu depo (repo) **grogu-maskot**: macOS masaüstünde gezen, Claude Code'un durumuna tepki veren piksel bir maskot uygulaması. Uygulamada 7 Marvel karakteri var. Spider-Man'in iki kostümü mevcut:
- `spiderman`: klasik, piksel çizim.
- `spiderman-holland`: Tom Holland kostümü, piksel çizim.

Görevin bunlara üçüncü bir kostüm eklemek: **Blender ile render edilmiş 3D Spider-Man**. Klasörü `karakterler/kareler/spiderman-3d` olacak, menüdeki adı "Tom Holland (3D)".

Hedef görünüm `karakterler/onizleme/blender-spiderman-gercekci-cycles.png` dosyasında. Kırmızı-siyah *Far From Home* kostümü, gerçekçi oranlar, kabarık ağ çizgileri ve file dokulu siyah kumaş.

Kişisel ve yerel bir deneme projesi. Kullanıcıyla Türkçe konuş. Her adımda ne yaptığını ve neden yaptığını kısaca açıkla, çünkü kullanıcı öğreniyor.

## Hazır olanlar (yazılmış, ama bu haliyle hiç çalıştırılmadı)

- `blender/spiderman/model.py`:
  - Gövdeyi kurar: Blender'ın ücretsiz CC0 "Human Base Meshes" paketindeki erkek gövdesi.
  - Maskeyi biçimlendirir, kasları kalınlaştırır, 26 kemikli iskeleti (rig) takar.
  - Kostümü köşe rengi (color attribute) olarak boyar.
  - `GERCEK=1` ile fiziksel kumaş malzemesini kullanır.
- `blender/spiderman/anim3d.py`: `model.py` içinden `ANIM=1` ile çalışır.
  - Uygulamanın 23 gövde durumunu ve 8 bakış yönünü 3D pozlarla render eder: `idle`, `walking`, `thinking`, `sallan`, `sarkma`, `tirman` ve diğerleri, toplam yaklaşık 330 kare.
  - Kareleri sağa baksın diye aynalar.
  - Efekt, mermi ve yardımcı karelerini `spiderman-holland` klasöründen kopyalar.
  - `manifest.json` dosyasını yazar.

`model.py` daha önce 5 pozu sorunsuz render etti (EEVEE ve Cycles). `ANIM=1` yolu hiç çalıştırılmadı, hata çıkarsa düzelt.

## Adımlar

1. **Depo ve dal.** Kodun en güncel hali `marvel-karakterleri` dalında.
   - Kaynak: https://github.com/mustafacebi/grogu-maskot
   - Hüseyin'in reposundaki PR birleştirildiyse kaynak https://github.com/Huseyin-creator/grogu-maskot `main` dalı.
   - `git log --oneline -5` ile en üstte "3D kostum" commit'ini gör.
   - Depo yoksa klonla. Masaüstü iCloud'a eşitleniyorsa Masaüstü yerine `~/projects` gibi bir klasör seç, yoksa iCloud kopya dosyalar üretir.
2. **Blender'ı kur.** Kaynak: https://www.blender.org/download/. 4.2 veya üstü olmalı; 5.3.1 ile test edildi. Kontrol: `/Applications/Blender.app/Contents/MacOS/Blender -b --version`.
3. **Gövde paketini indir.** CC0 lisanslı, yaklaşık 50 MB. Boş bir klasöre indir:
   ```
   mkdir -p ~/blender-govde && cd ~/blender-govde
   curl -L -A "Mozilla/5.0" -o hbm.zip https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
   unzip -q hbm.zip
   ```
   Dosyanın yolu: `~/blender-govde/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend`.
4. **Önce kısa bir deneme yap.** Yalnız 3 durum render et ve karelere gözle bak:
   ```
   cd <depo>/blender/spiderman
   B=~/blender-govde/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend
   export ANIM=1 GERCEK=1 MOTOR=eevee KAFA_OLCEK=1.12
   /Applications/Blender.app/Contents/MacOS/Blender -b --disable-autoexec "$B" -P model.py -- /tmp/sm3d-deneme idle,walking,sallan
   ```
   Kontroller:
   - Kareler 480x440 olmalı, arka plan şeffaf.
   - Karakter sağa bakmalı.
   - Ayaklar alttan yaklaşık 44 piksel yukarıda olmalı (240x220 ızgarada 198. satır).
   - Görünüm `onizleme/blender-spiderman-gercekci-cycles.png` dosyasına benzemeli.
   - Pozlar doğal durmalı. Bacakların iç içe geçmesi ya da kolun gövdeden geçmesi gibi bir sorun varsa `anim3d.py` içindeki yön vektörlerini düzelt.

   Yönler **gövde uzayında**: `+x` karakterin solu, `-y` önü, `+z` yukarı.
5. **Tüm kareleri üret.** Doğrudan uygulamanın kare klasörüne yaz:
   ```
   export SABLON=<depo>/karakterler/kareler/spiderman-holland
   /Applications/Blender.app/Contents/MacOS/Blender -b --disable-autoexec "$B" -P model.py -- <depo>/karakterler/kareler/spiderman-3d
   ```
   - Çıktıda `MANIFEST yazildi` ve `BITTI` görünmeli.
   - Süre: EEVEE ile birkaç dakika. `MOTOR=eevee` kaldırılırsa Cycles kullanılır; daha gerçekçi olur ama kare başına yaklaşık 2 dakika sürer, saatler alır. Önce EEVEE ile yap.
6. **Manifest'i kontrol et.** `karakterler/kareler/spiderman-3d/manifest.json` içinde şunlar olmalı:
   - `karakter.kostumu` = `"spiderman"`
   - `karakter.kostumAdi` = `"Tom Holland (3D)"`
   - Her durumun `frames` listesindeki dosyalar klasörde gerçekten var.
   - `yardimci-*`, `efekt*`, `mermi-*` klasörleri kopyalanmış.
7. **Uygulamaya kur.** `overlay/install.sh` komutunu çalıştır; derleyip `~/Library/Application Support/GroguOverlay` altına kurar. Yalnızca macOS'ta çalışır.
   - Menü çubuğundaki pati simgesinden **Karakter → Spider-Man** seç, sonra **Kostüm → Tom Holland (3D)** seç.
   - Canlı deneme aracı: `overlay/deneme/cek.sh`. Örnekler: `./cek.sh gonder karakter:spiderman-3d`, `./cek.sh gonder sallan`, `./cek.sh gonder sarkma`, `./cek.sh resim /tmp/x.png`.
   - Bakılacaklar:
     - Yürürken kayma var mı?
     - Şehir sallanmasında (karaktere 3 kez tıkla) ip ele bağlı mı? İpin bağlandığı nokta manifest'teki `sallanEl` değeri.
     - Ağ atışında ağ elden çıkıyor mu? Bu nokta efektlerdeki `el` değeri.
8. **Commit ve push.** Kullanıcıya sorarak yap. `karakterler/kareler/spiderman-3d`, değişen betikler ve gerekirse `tasks.json` içindeki BLENDER-01 görevinin `status`/`evidence` alanları commit'lenir.
   - Adı `" 2.png"` ile biten ya da `"spiderman 2"` gibi klasörler iCloud kopyasıdır, commit'leme.
   - Push'u kullanıcının istediği dala yap.

## Kurallar

- `karakterler/kareler/spiderman` ve `spiderman-holland` klasörlerine dokunma; piksel kostümler aynen kalsın.
- `karakterler/uret.py` betiğini argümansız çalıştırma; tüm piksel karakterleri yeniden üretir. Gerekmiyor.
- Hazır bir Spider-Man 3D modeli indirme. Gövde yalnızca yukarıdaki CC0 paketten gelir.
- Silme, push ve para harcama işlemlerinden önce kullanıcıya sor.
- Proje kuralları `CLAUDE.md` ve `STATUS.md` dosyalarında; önce onları oku.
