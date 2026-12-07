# BENG Alarm: App Store Connect answers (draft for your review)

Bundle ID `com.caglaryildiz.alarm` (widget `com.caglaryildiz.alarm.widget`), version 1.0.0, iOS 26+, iPhone only.
These answers are based on the code in `ios/`. Nothing has been submitted. The one-time Apple setup (API key,
GitHub secrets, App Group, app IDs, app record) and the TestFlight upload are in `ios/README.md`, "TestFlight".

## 1. App Information

| Field | Answer |
| --- | --- |
| Name / subtitle | Per language in `store-listing.md` |
| Primary language | English (U.S.) |
| Category | Primary **Utilities**, secondary **Productivity** |
| Content rights | **Yes**, the app shows third-party content: weather from MET Norway (CC BY 4.0, credited in the app) and public holidays from Nager.Date (free public API). You have the rights to show both |
| Age rating | See section 3 |
| Privacy policy URL | `https://caglar-yildiz.github.io/alarm-app/` (covers the iPhone app since 2026-12-07; merge it to `main` first) |
| License agreement | Apple's standard EULA (leave as is; the description links to it) |

## 2. Version page (1.0.0)

| Field | Answer |
| --- | --- |
| Promotional text, description, keywords | Per language in `store-listing.md` |
| Support URL | `https://github.com/caglar-yildiz/alarm-app/issues` (public, so it needs no email address), or your own page |
| Marketing URL | Leave empty |
| Copyright | `2026 Çağlar Yıldız` (or the name on your developer account) |
| Build | The TestFlight build from the **iOS TestFlight** workflow |
| Sign-in required | **No** |
| Version release | Manually release this version |

**Screenshots:** a 6.9" iPhone set is required (1320 × 2868 or 1290 × 2796); App Store Connect scales it for the
smaller iPhones. The **iOS app** workflow already takes screenshots of every tab with demo data
(`BENG-screenshots` artifact), but on whichever iPhone simulator comes first, so check the size before uploading.

## 3. Age rating (questionnaire)

Answer **None** / **No** to everything:
- Violence, sexual content, nudity, profanity, horror, drugs, alcohol, tobacco, gambling, contests: None
- Medical or treatment information: None
- Unrestricted web access: No · User-generated content: No · Messaging or chat: No
- Advertising: No · Parental controls: No · Age assurance: No
- Expected result: **4+**

## 4. App Privacy

- Data collection: **"No, we do not collect data from this app"**.
- Why this is right: nothing is sent to you. The weather request carries the coordinates of the place the user
  picked (not their location), holidays send only a country code, and Apple's geocoder and StoreKit are Apple's
  own services. The privacy manifest (`ios/BENG/PrivacyInfo.xcprivacy`) also declares no collected data.
- Result: the "Data Not Collected" label.

## 5. Pricing and availability

- Price: **Free** (Premium is an in-app subscription).
- Availability: all countries **except China mainland**. Apps there need an ICP filing, which BENG doesn't have.
  Taiwan and Hong Kong are fine.

## 6. Subscriptions (Monetization > Subscriptions)

Subscription group **BENG Premium** with two auto-renewable subscriptions (the IDs are in the code):

| Reference name | Product ID | Duration | US price | Introductory offer |
| --- | --- | --- | --- | --- |
| BENG Premium Yearly | `com.caglaryildiz.alarm.premium.yearly` | 1 year | $24.99 | Free, 1 week, new subscribers |
| BENG Premium Monthly | `com.caglaryildiz.alarm.premium.monthly` | 1 month | $3.99 | Free, 1 week, new subscribers |

Use the same prices as on Play (`play-console/console-answers.md`, "Prices"); App Store Connect lets you set the
US price and adjust each country.

Localization (display name max 30, description max 45):

| Language | Yearly name | Monthly name | Description |
| --- | --- | --- | --- |
| English (U.S.) | Premium Yearly | Premium Monthly | All missions, tones and the wake check |
| Turkish | Yıllık Premium | Aylık Premium | Tüm görevler, sesler ve uyanıklık kontrolü |

Group display name: `BENG Premium`. Each subscription also needs a **review screenshot** (the Premium tab) and a
short review note ("Unlocks the Premium missions, tones and the wake check").
The first subscriptions must be submitted **together with the app version** (select them on the version page,
"In-App Purchases and Subscriptions").

## 7. App Review information

- Sign-in: not required. Contact: your name, phone and email (only Apple sees them).
- Notes:

```
BENG is an alarm clock. No account is needed.

Alarms are scheduled with AlarmKit. Please allow alarms when asked on first launch; without that permission the
Alarms screen shows a warning and no alarm is scheduled.

To try it: Alarms tab > Add alarm, set a time 2 minutes ahead, pick the "Math" mission and save. When it rings,
tap the mission button on the alarm to open the app and solve the problem to stop it.

Background audio (UIBackgroundModes "audio") is used only while a ringing alarm's mission screen is open, so the
alarm keeps sounding until the mission is done. The app plays nothing in the background otherwise.

Premium (missions such as QR code, shake and steps, extra tones, the wake check) is an auto-renewable
subscription with a 1-week free trial for new subscribers, and can be bought in the sandbox from the Premium tab.
The QR mission needs any QR code: the user scans one when setting the alarm and the same one to stop it.
```

## 8. Export compliance

`ITSAppUsesNonExemptEncryption` is `false` in `ios/project.yml` (only HTTPS), so App Store Connect asks no
encryption questions for the build.
