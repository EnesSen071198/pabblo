# Pabblo — Google Play Yayın Rehberi

## 0. Önce bilmen gerekenler

- **Kayıt ücreti:** Tek seferlik 25 USD.
- **Yeni kişisel hesap kuralı:** Kişisel hesaplar 13 Kasım 2023'ten sonra açıldıysa üretime çıkmadan önce **kapalı test** zorunlu: en az **12 test kullanıcısı**, **kesintisiz 14 gün**. Sonra Play Console'daki "Üretim erişimi için başvur" düğmesine basılır. (Kaynak: Play Console Yardım "Test requirements for new personal developer accounts")
- **Hedef API:** Yeni uygulamalar ve güncellemeler **Android 16 (API 36)** hedeflemeli (son tarih 31 Ağustos 2026). Pabblo Capacitor 8 ile API 36 hedefliyor, sorun yok.
- **Format:** Play Store `.apk` değil **`.aab`** (Android App Bundle) ister. Bu repo bunu otomatik üretir (Bölüm 2).
- **Ücretsiz mi ücretli mi:** Bir kez ücretsiz yayınladıktan sonra ücretliye çevrilemez. Pabblo için ücretsiz ve reklamsız yayınla.

## 1. Gerekli belgeler ve bilgiler (kontrol listesi)

1. Google hesabı (yalnızca bu iş için ayrı bir hesap önerilir).
2. 25 USD ödemek için kart.
3. Kimlik doğrulama: Kimlik belgesi (TC kimlik/ehliyet/pasaport) ve adres kanıtı. Kişisel hesapta ad ve adresin **mağaza sayfasında görünmesi** gerekebilir.
4. Telefon numarası ve e-posta (doğrulama için).
5. Android cihaz: Play Console doğrulaması için gerekebilir.
6. Gizlilik politikası adresi (hazır: Bölüm 3).
7. Mağaza görselleri (hazır: `store/` klasörü).
8. Yükleme anahtarı (hazır: sana ayrıca verdiğim `pabblo-upload.jks`).
9. 12 kişilik test ekibi: e-posta adresleri (Gmail). Aile, arkadaş, iş yerinden olabilir.

## 2. İmzalı AAB'yi üretme

1. Sana verdiğim `ANAHTAR-BILGILERI.txt` ve `keystore-base64.txt` dosyalarını güvenli sakla (Google Drive'a yükleme, e-posta ile gönderme; bir parola yöneticisi veya USB uygundur).
2. GitHub'da repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - `KEYSTORE_PASSWORD` = `ANAHTAR-BILGILERI.txt` içindeki şifre
   - `KEYSTORE_BASE64` = `keystore-base64.txt` içeriğinin tamamı (tek satır)
3. Repo → **Actions → "Play Store AAB" → Run workflow** → sürüm adı `1.0.0` → Run.
4. Bitince çalışmanın altındaki **Artifacts → `Pabblo-AAB`** dosyasını indir. ZIP içinden `app-release.aab` çıkar. Play'e yüklenecek dosya budur.
5. Her yeni yüklemede workflow'u tekrar çalıştır. Sürüm kodu (versionCode) otomatik artar.

⚠️ `.jks` dosyasını kaybedersen Play Console'dan "yükleme anahtarı sıfırlama" talep etmen gerekir. Dosyayı repoya koyma.

## 3. Gizlilik politikası

Hazır. Repo'da `www/privacy.html`. GitHub'da **Settings → Pages → Source: GitHub Actions** seçip bir kez push'a çalıştırınca adres şu olur:

`https://enessen071198.github.io/pabblo/privacy.html`

Bu adresi Play Console'a gir. Politikadaki iletişim adresi şimdilik GitHub Issues. İstersen kendi e-postanı ekle.

## 4. Play Console adımları

**A. Hesap**
1. https://play.google.com/console → Geliştirici hesabı oluştur → **Kişisel** seç.
2. 25 USD öde, kimlik ve adres doğrulamasını tamamla (birkaç güne kadar sürebilir).

**B. Uygulamayı oluştur**
1. **Uygulama oluştur** → Ad: `Pabblo` → Varsayılan dil: Türkçe → Uygulama → **Ücretsiz** → bildirimleri kabul et.

**C. Mağaza girişi (Ana mağaza girişi)**

| Alan | Değer |
|---|---|
| Uygulama adı (≤30) | Pabblo: Odak Zamanlayıcı |
| Kısa açıklama (≤80) | Odaklan, bilye kazan, Pabblo'nun evini kur. Sevimli çalışma arkadaşın. |
| Simge | `store/icon-512.png` (512×512) |
| Öne çıkan grafik | `store/feature-graphic-1024x500.png` |
| Telefon ekran görüntüleri | `store/ss1-odak.png`, `ss2-magaza.png`, `ss3-ev.png`, `ss4-ilerleme.png` (en az 2) |
| Kategori | Verimlilik (alternatif: Eğitim) |
| E-posta | Herkese açık iletişim e-postan |

**Uzun açıklama (öneri, ≤4000):**

> Pabblo, odaklanmanı oyuna çeviren sevimli bir çalışma arkadaşı.
>
> • Süre seç, odaklan: 5 dakikadan 2 saate kadar seans, 5/10/15 dakikalık molalar, Pomodoro döngüsü
> • Bilye kazan: Her seans bilye kazandırır. Seri yaptıkça bonus büyür
> • Evini kur: 8 oda, onlarca eşya, duvar ve zemin renkleri, mevsim temaları
> • Pabblo'ya bak: Besle, sev, kıyafet giydir. Sen çalışırken o da örgü örer
> • Günlük hedef ve haftalık rapor: Konu bazlı çalışma sürelerini gör
> • Odak sesleri: Yağmur, kafe, beyaz gürültü
> • Kendi konularını ekle: KPSS, ALES, ders, ne istersen
> • Paylaşılabilir resim kartları
>
> Hesap yok, reklam yok, internet gerekmez. Tüm verilerin cihazında kalır.

**D. Uygulama içeriği (Policy → App content) — önerilen cevaplar**

| Form | Cevap |
|---|---|
| Gizlilik politikası | Bölüm 3'teki adres |
| Reklamlar | Hayır, reklam yok |
| Uygulama erişimi | Tüm işlevler özel erişim gerektirmeden kullanılabilir |
| İçerik derecelendirme | E-posta gir, kategori "Diğer/Yardımcı program". Şiddet, cinsellik, kumar, kontrollü madde: hepsi **Hayır**. Kullanıcı etkileşimi/konum paylaşımı: **Hayır** |
| Hedef kitle | **13+** (13-15, 16-17, 18+ seç). 13 yaş altını seçme: Aile politikası ek şart getirir |
| Haberler uygulaması | Hayır |
| COVID-19 | Hayır |
| Veri güvenliği | Veri toplanıyor mu: **Hayır**. Veri paylaşılıyor mu: **Hayır**. (Hiçbir veri cihazdan çıkmıyor.) |
| Devlet uygulaması | Hayır |
| Finans özellikleri | Yok |
| Sağlık | Yok |
| Reklam kimliği (Advertising ID) | Hayır, kullanmıyor |

Uygulama bildirim izni kullanır (`POST_NOTIFICATIONS`). Özel bir beyan formu gerekmez. Tam zamanlı alarm izinlerini AAB'den bilerek çıkardım, böylece ek beyan formu istemez.

**E. Test ve yayın**
1. **Test ve yayınlama → Kapalı test → Sürüm oluştur**.
2. `app-release.aab` dosyasını yükle. Play App Signing'i kabul et.
3. Sürüm notu: `İlk sürüm`.
4. **Test kullanıcıları**: 12+ Gmail adresi içeren bir liste oluştur, kaydet. Her birine kapalı testin **katılma bağlantısını** gönder ve onlardan bağlantıya girip **"Test kullanıcısı ol"** demelerini ve uygulamayı kurmalarını iste.
5. 12 kişi **14 gün üst üste** kayıtlı kalmalı. Biri çıkarsa sayaç bozulabilir; 14-16 kişi topla.
6. 14 gün dolunca **Pano → Üretim erişimi için başvur** → soruları cevapla (test ve geri bildirim süreci).
7. Onaylanınca **Üretim → Sürüm oluştur** → aynı AAB veya yenisini seç → İncele → **Yayınla**.
8. İlk inceleme genelde 1-7 gün sürer.

## 5. Yayın sonrası

- Her güncellemede workflow'u çalıştır, yeni AAB'yi Üretim'e yükle.
- Çökme raporlarını Play Console → Android vitals'tan izle.
- Widget Play Store'da ayrı bir şey gerektirmez, uygulamayla gelir.

## 6. Sık hatalar

⚠️ Debug APK'yı (`app-debug.apk`) Play'e yükleme: reddedilir. Yalnızca `Pabblo-AAB`.
⚠️ Hedef kitleyi 13 yaş altı seçersen Aile politikası devreye girer ve incelemeler uzar.
⚠️ Veri güvenliği formunda "Veri toplanmıyor" dedikten sonra uygulamaya analiz/reklam kütüphanesi eklersen formu güncellemen gerekir.
⚠️ Test kullanıcılarının aynı Google hesabıyla Play Store'a girmiş ve bağlantıdan katılmış olması gerekir; yalnızca listeye eklemek yetmez.
