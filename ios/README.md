# BENG — iOS

Android uygulamasının (`app/`) iPhone sürümü. SwiftUI ile yazıldı, alarmlar için Apple'ın **AlarmKit**
çerçevesini kullanır; bu yüzden **iOS 26 ve üstü** gerekir. Aynı 5 sekme (Alarmlar, Hatırlatıcı, Hava,
Araçlar, Premium), aynı görevler, aynı 14 dil ve aynı gece gökyüzü tasarımı vardır.

## Klasörler

| Klasör | İçerik |
| --- | --- |
| `Core/` | Uygulama, widget ve kilit ekranı düğmelerinin paylaştığı kod: alarm modeli, tatil/atlama mantığı, hatırlatıcılar, resmi tatiller, istatistik, hava durumu ayrıştırıcı, il/ilçe araması, dil, **AlarmKit zamanlayıcısı** (`Scheduler.swift`). |
| `BENG/` | Uygulama: SwiftUI ekranları (`UI/`), StoreKit 2 aboneliği ve ses (`Services/`), kaynaklar (sesler, `places_tr.tsv`, simge, çeviriler). |
| `BENGWidget/` | Ana ekran widget'ı (sonraki alarm + "20 dk şekerleme" / "30 dk sonra alarm" düğmeleri) ve AlarmKit'in Live Activity görünümü. |
| `BENGTests/` | Android birim testlerinin Swift karşılıkları. |
| `tools/convert_strings.py` | Android `strings.xml` dosyalarından iOS `Localizable.strings`/`.stringsdict` üretir. |

## Kurulum

1. Mac'te **Xcode 26** ve [XcodeGen](https://github.com/yonaskolb/XcodeGen) gerekir:
   ```sh
   brew install xcodegen
   cd ios && xcodegen generate
   open BENG.xcodeproj
   ```
2. Xcode'da **BENG** ve **BENGWidget** hedeflerinde *Signing & Capabilities* altında takımını seç
   (ya da `project.yml` içindeki `DEVELOPMENT_TEAM` değerini doldur). İki hedef de
   `group.com.caglaryildiz.alarm` App Group'unu kullanır; Apple Developer hesabında bu grubu oluştur.
3. Gerçek bir iPhone'da çalıştır. Simülatörde arayüz çalışır ama AlarmKit alarmları ve kamera
   gerçek cihazda denenmelidir.

Çeviriler Android'den gelir. Android'de bir metni değiştirdiğinde:

```sh
python3 ios/tools/convert_strings.py
```

Yalnızca iOS'ta farklı olan metinler (App Store, Apple Hesabı, AlarmKit izni…) `tools/ios_strings.json`
dosyasındadır.

GitHub Actions'taki **iOS app** iş akışı (`.github/workflows/ios.yml`) her `ios/` değişikliğinde projeyi
macOS'ta üretir, derler ve testleri simülatörde çalıştırır.

## TestFlight

Memo Everything (`script-prep`) ile aynı yöntem: Mac gerekmez, imzalama GitHub Actions'ta her derlemede
App Store Connect API'si ile sıfırdan yapılır, saklanan bir sertifika yoktur.

**Bir kez yapılacaklar**

1. **API anahtarı → GitHub secrets.** Memo Everything aynı Apple geliştirici hesabındaysa onun anahtarı
   burada da çalışır. GitHub secret değerleri geri okunamadığı için anahtar dosyası (`AuthKey_….p8`)
   elinde değilse yeni bir tane oluştur: App Store Connect → **Users and Access → Integrations →
   App Store Connect API → Team Keys → +**, rol **App Manager**, `.p8` dosyasını indir (bir kez indirilir).
   Sonra bu depoda GitHub → **Settings → Environments → New environment** → ad `app-store-signing`
   (Play için kullanılan `play-signing` gibi). **Deployment branches and tags** → *Selected branches and
   tags* → `main` ekle; böylece imza anahtarına yalnızca `main`'den çalışan iş akışı ulaşır. İstersen
   **Required reviewers**'a kendini ekle: her TestFlight gönderimi senin onayını bekler. Sonra aynı
   sayfada **Environment secrets → Add environment secret**:

   | Secret | Değer |
   | --- | --- |
   | `ASC_KEY_ID` | Anahtarın Key ID'si (ör. `2X9R4HXF34`) |
   | `ASC_ISSUER_ID` | Aynı sayfanın üstündeki Issuer ID |
   | `ASC_KEY_P8` | `.p8` dosyasının tüm metni (`-----BEGIN PRIVATE KEY-----` satırları dahil) |

2. **App Group.** developer.apple.com → **Certificates, Identifiers & Profiles → Identifiers** → sağ
   üstteki açılır menüden **App Groups** → **+** → açıklama `BENG`, kimlik `group.com.caglaryildiz.alarm`.
3. **Uygulama kimlikleri.** Identifiers → **+** → App IDs → App:
   - `com.caglaryildiz.alarm` (açıklama `BENG`)
   - `com.caglaryildiz.alarm.widget` (açıklama `BENG widget`)

   İkisinde de **App Groups**'u işaretle → **Configure** → `group.com.caglaryildiz.alarm` → Save.
   (İş akışı eksik kimliği kendisi kaydeder ama gruba atamayı Apple'ın API'si yapamaz; atama yoksa iş
   akışı durur ve ne yapılacağını yazar.)
4. **Uygulama kaydı.** App Store Connect → **Apps → + → New App**: iOS, ad `BENG Alarm: Wake-Up Missions`
   (alınmışsa başka bir ad), birincil dil English (U.S.), bundle ID `com.caglaryildiz.alarm`,
   SKU `beng-alarm`.

**Her sürümde**

GitHub → **Actions → iOS TestFlight → Run workflow** (`main` dalında). Derleme numarası iş akışının çalışma
numarasıdır; sürüm (`1.0.0`) `project.yml` içindeki `MARKETING_VERSION`'dır. 10–30 dakika sonra App Store
Connect'te **TestFlight** sekmesinde görünür. Kendini **Internal Testing** grubuna ekle, iPhone'a
**TestFlight** uygulamasını kur ve daveti kabul et.

**Arkadaşlara açmak (dış test):** derleme TestFlight'ta hazır görününce GitHub → **Actions → iOS TestFlight
testers → Run workflow**. İş akışı "Friends" dış test grubunu herkese açık bağlantıyla kurar, son derlemeyi ekler,
test bilgilerini doldurur ve derlemeyi Beta App Review'a gönderir. Bunun için `app-store-signing` ortamında üç
secret daha gerekir: `ASC_CONTACT_NAME` (ad soyad), `ASC_CONTACT_EMAIL` (geri bildirim ve inceleme iletişimi),
`ASC_CONTACT_PHONE` (ülke koduyla). Onaydan sonra bağlantı App Store Connect → TestFlight → Friends →
**Public Link**'tedir. Her TestFlight çalışması önceki BENG imza sertifikasını iptal eder; Apple'ın bu konudaki
e-postası beklenen bir şeydir ve yüklenmiş derlemeleri etkilemez.

"Upload succeeded" yalnızca Apple'ın dosyayı aldığı anlamına gelir. Apple sonradan reddederse derleme hiçbir
yerde görünmez; sebep yalnızca hesap sahibine e-postayla gelir (ITMS kodlarıyla). Gizlilik bildirimleri
(`BENG/PrivacyInfo.xcprivacy`, `BENGWidget/PrivacyInfo.xcprivacy`) bu yüzden hazır ve iş akışı yüklemeden önce
bunları kontrol eder. Her `ios/` değişikliğinde çalışan **iOS app** iş akışı da Release derlemesini imzasız
olarak dener.

## Alarm nasıl çalar? (Android'den farkları)

iOS, uygulamanın arka planda kendi ekranını açmasına veya sesi kilitlemesine izin vermez. Bunun yerine:

- **AlarmKit** alarmları sessiz modda ve Odak açıkken de tam ekran, sesli çalar. Kilit ekranında iki düğme
  vardır: **Durdur** ve **Görev** (görevsiz alarmlarda **Ertele**).
- **Görev** düğmesi uygulamayı görev ekranında açar; alarm sesi uygulama içinde (kademeli ses ve titreşimle)
  görev bitene kadar devam eder.
- **Kaçış yok:** Kilit ekranında görev yapılmadan **Durdur**'a basılırsa ya da görev ekranından çıkılırsa
  alarm **1 dakika sonra yeniden çalar** (Android'deki "ekrandan kaçılamaz" davranışının karşılığı). İlk
  çalmadan 30 dakika sonra bu bırakılır ve gün "kaçırıldı" sayılır.
- iOS alarm çalarken uygulama kodu çalıştırmaz. Bu yüzden tek seferlik alarmın kapanması, kullanılmış
  atlama/erteleme kayıtlarının silinmesi gibi işler uygulama açılınca, bir alarm düğmesine basılınca veya
  arka plan yenilemesinde yapılır. Planın tamamı her değişiklikte `Scheduler` tarafından yeniden hesaplanır
  ve sistemdeki alarmlar buna eşitlenir.
- Tekrarlayan alarmlar sistemin haftalık tekrarını kullanır, uygulama hiç açılmasa da çalar. **Sonrakini atla**
  veya **tatil modu** varken o alarm, istisnadan sonraki iki haftayı da kapsayan tek tek alarmlara çevrilir.
- Ses seviyesini kilitleme (Android'deki %60 alt sınır) iOS'ta mümkün değildir; AlarmKit sistem alarm sesini kullanır.
- Pil/üretici ayarları kartı iOS'ta gereksizdir; yerine **AlarmKit izni** ve **bildirim izni** kartı vardır.
  İzinlerden biri eksikse bu kart Alarmlar ekranının en üstünde altın kenarlıkla durur ve "bunlar olmadan
  BENG tam çalışamaz" der. Kullanıcı Ayarlar'a gidip izni açmadan dönerse kart "hâlâ kapalı" diye uyarır.
  İzin eksikken alarm kaydedilince de neyin kapalı olduğunu söyleyen, Ayarlar'ı açan bir uyarı çıkar
  (AlarmKit izni yoksa alarm hiç kurulmaz; Android'deki "üstte görünme" izninin iOS'ta karşılığı yoktur).

## Özellikler (Android ile aynı)

- **Görevler:** matematik (zorluk, 1–5 soru), hafıza dizisi, yazma; Premium: salla (ivmeölçer), QR kod
  (kamera), şekil bulma, yürüme (Hareket ve Fitness izni; adım sayar).
- Görev önizlemesi, gün/tarih seçimi, yazarak saat/tarih girme, yörünge saat kadranı, 9 yerleşik ses
  (6'sı Premium), kademeli ses.
- **Sonrakini atla** (kart menüsü ve alarmdan 2 saat önceki "Bu sefer atla" bildirimi), **tatil modu**.
- **Uyanıklık kontrolü** (Premium): alarm kapandıktan sonra seçilen sürede "Uyanık mısın?" bildirimi;
  60 saniyede onaylanmazsa alarm yeniden çalar.
- **Sabah özeti** (Premium ile sesli okuma: `AVSpeechSynthesizer`), **istatistikler**, **yatma vakti hatırlatıcısı**,
  **kronometre**, **sayaçlar**, **dil seçimi** (uygulama içinden, 14 dil).
- **Hatırlatıcılar** (önceden haber ve "alarm gibi çal" Premium), **resmi tatiller** (Nager.Date; Türkiye için
  Diyanet tarihleri) ve **özel günler**.
- **Hava durumu** (MET Norway, Türkiye'nin 81 il ve 974 ilçesi uygulamada; yurt dışı için Apple'ın coğrafi kodlayıcısı).
- **Widget** ve **değerlendirme isteği** (StoreKit `requestReview`, aynı kurallar).

iOS bir uygulamada en fazla 64 bekleyen bildirime izin verir; en yakın 60 bildirim (hatırlatıcılar, tatiller,
uyanıklık kontrolü, sayaçlar, yatma vakti) planlanır ve uygulama açıldıkça yenilenir.

## Premium (App Store)

App Store Connect'te **BENG Premium** abonelik grubu ve iki otomatik yenilenen abonelik oluştur:

| Ürün kimliği | Süre |
| --- | --- |
| `com.caglaryildiz.alarm.premium.yearly` | 1 yıl |
| `com.caglaryildiz.alarm.premium.monthly` | 1 ay |

**7 günlük ücretsiz deneme:** Android'deki kartsız deneme App Store kurallarına (3.1.1/3.1.2) uymaz.
iOS'ta deneme, iki aboneliğe eklenen **1 haftalık ücretsiz tanıtım teklifi** (introductory offer) ile verilir;
uygun kullanıcılara Premium ekranında "7 günlük ücretsiz denemeyi başlat" düğmesi çıkar. Deneme Apple
Hesabı başına birdir ve Apple tarafından takip edilir.

Yerel test için `BENG/BENG.storekit` dosyası şemaya bağlıdır (Xcode'dan çalıştırınca sahte fiyatlar ve satın
alma çalışır). Debug derlemelerde Premium ekranındaki test düğmesi ödeme olmadan özellikleri açar.

Satın alma doğrulaması StoreKit 2'nin imzalı işlemleriyle cihazda yapılır; sunucu gerekmez. Abonelik
yönetimi uygulama içinden `manageSubscriptionsSheet` ile açılır.

## App Store'a göndermeden önce

- App Store Connect'te uygulama kaydı (`com.caglaryildiz.alarm`), App Group ve abonelikler.
- Gizlilik etiketleri: veri toplanmaz; hava durumu için konum yerine seçilen şehrin koordinatı MET Norway'e
  gönderilir. Gizlilik politikası: https://caglar-yildiz.github.io/alarm-app/
- 14 dildeki App Store metinleri `app-store/store-listing.md`, App Store Connect form cevapları (yaş sınırı,
  gizlilik etiketi, abonelikler, inceleme notu) `app-store/connect-answers.md` dosyasındadır.
- Uygulama arka planda ses için `audio` modunu yalnızca görev ekranında çalan alarm sesi için kullanır; inceleme
  notunda bunu belirt.
