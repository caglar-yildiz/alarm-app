import Foundation

#if DEBUG
/// Sample data for screenshots in CI (`-seedDemo`); never part of a release build.
enum DemoData {
    static var active: Bool { ProcessInfo.processInfo.arguments.contains("-seedDemo") }

    static var tab: Tab? {
        let args = ProcessInfo.processInfo.arguments
        guard let index = args.firstIndex(of: "-demoTab"), index + 1 < args.count else { return nil }
        return Tab(rawValue: args[index + 1])
    }

    /// A screen to open on launch: editor, ring, briefing or a tool name.
    static var screen: String? {
        let args = ProcessInfo.processInfo.arguments
        guard let index = args.firstIndex(of: "-demoScreen"), index + 1 < args.count else { return nil }
        return args[index + 1]
    }

    /// The app language for the screenshots (-demoLanguage tr); -demoTurkish is the older spelling of it.
    static var language: String {
        let args = ProcessInfo.processInfo.arguments
        if let index = args.firstIndex(of: "-demoLanguage"), index + 1 < args.count { return args[index + 1] }
        return args.contains("-demoTurkish") ? "tr" : ""
    }

    /// Premium shown as not bought, with sample prices: the subscription's review screenshot (-demoLocked).
    static var locked: Bool { ProcessInfo.processInfo.arguments.contains("-demoLocked") }

    /// Sample prices for the Premium screen, as in the US store.
    static func price(_ plan: PremiumPlan) -> String { plan == .yearly ? "$24.99" : "$3.99" }

    /// Names in the sample alarms and reminders, so the screenshots read naturally in each language:
    /// work, weekend run, dentist, bring the card, mom's birthday.
    private static let names: [String: [String]] = [
        "": ["Work", "Weekend run", "Dentist", "Bring the card", "Mom's birthday"],
        "tr": ["İş", "Hafta sonu koşusu", "Dişçi", "Kartı getir", "Annemin doğum günü"],
        "de": ["Arbeit", "Wochenendlauf", "Zahnarzt", "Karte mitnehmen", "Mamas Geburtstag"],
        "fr": ["Travail", "Course du week-end", "Dentiste", "Apporter la carte", "Anniversaire de maman"],
        "es": ["Trabajo", "Carrera del finde", "Dentista", "Llevar la tarjeta", "Cumpleaños de mamá"],
        "it": ["Lavoro", "Corsa del weekend", "Dentista", "Portare la tessera", "Compleanno della mamma"],
        "pt-BR": ["Trabalho", "Corrida de sábado", "Dentista", "Levar o cartão", "Aniversário da mãe"],
        "nl": ["Werk", "Weekendloop", "Tandarts", "Pasje meenemen", "Verjaardag mama"],
        "ja": ["仕事", "週末ラン", "歯医者", "診察券を持参", "母の誕生日"],
        "ko": ["출근", "주말 달리기", "치과", "카드 챙기기", "엄마 생일"],
        "zh-Hant": ["上班", "週末慢跑", "看牙醫", "帶健保卡", "媽媽生日"],
        "ar": ["العمل", "جري نهاية الأسبوع", "طبيب الأسنان", "إحضار البطاقة", "عيد ميلاد أمي"],
        "th": ["ทำงาน", "วิ่งวันหยุด", "หมอฟัน", "พกบัตรไปด้วย", "วันเกิดแม่"],
        "id": ["Kerja", "Lari akhir pekan", "Dokter gigi", "Bawa kartu", "Ulang tahun ibu"],
    ]

    static func seed() {
        guard active else { return }
        AppLanguage.current = language
        Premium.preview = !locked
        guard AlarmStore.all().isEmpty else { return }
        let name = names[language] ?? names[""]!
        let today = Day.today()
        AlarmStore.write([
            Alarm(time: ClockTime(hour: 7, minute: 0), days: Set(1...5), task: .math, label: name[0]),
            Alarm(time: ClockTime(hour: 9, minute: 30), days: [6, 7], task: .steps, label: name[1]),
            Alarm(time: ClockTime(hour: 6, minute: 15), enabled: false, task: .noTask, date: today.adding(days: 3))
        ])
        Reminders.write([
            Reminder(title: name[2], note: name[3], date: today.adding(days: 2), time: ClockTime(hour: 14, minute: 30)),
            Reminder(title: name[4], date: today.adding(days: 12), time: ClockTime(hour: 9, minute: 0), repeatRule: .yearly, leadDays: 7)
        ])
        WakeCheck.enabled = true
        Holidays.enabled = true
        Holidays.country = "TR"
        WeatherStore.savePlace(WeatherPlace(name: "İstanbul", region: "Türkiye", lat: 41.0138, lon: 28.9497))
    }
}
#endif

/// True while CI takes screenshots with demo data, which hides the permission warnings a simulator
/// would show. Always false in release builds.
var isDemo: Bool {
    #if DEBUG
    return DemoData.active
    #else
    return false
    #endif
}
