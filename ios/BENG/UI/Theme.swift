import SwiftUI

extension Color {
    init(hex: UInt32, alpha: Double = 1) {
        self.init(.sRGB, red: Double((hex >> 16) & 0xFF) / 255, green: Double((hex >> 8) & 0xFF) / 255,
                  blue: Double(hex & 0xFF) / 255, opacity: alpha)
    }

    /// ARGB like the Android colors (0xAARRGGBB).
    init(argb: UInt32) {
        self.init(hex: argb & 0xFFFFFF, alpha: Double((argb >> 24) & 0xFF) / 255)
    }

    // The app's colors follow the chosen theme (see AppTheme). Astral keeps the original night-sky values.
    /// Text and marks on the primary (filled) button and on accent fills.
    static var midnight: Color { AppTheme.palette.onPrimary }
    static var muted: Color { AppTheme.palette.muted }
    static var accent: Color { AppTheme.palette.accent }
    static var gold: Color { AppTheme.palette.gold }
    static var mint: Color { AppTheme.palette.mint }
    static var sky: Color { AppTheme.palette.sky }
    static var rose: Color { AppTheme.palette.rose }
    /// Main text color.
    static var ink: Color { AppTheme.palette.ink }
    /// Secondary text that is a bit stronger than muted.
    static var soft: Color { AppTheme.palette.soft }
    /// Input fields and small inset boxes.
    static var field: Color { AppTheme.palette.field }
    static var field2: Color { AppTheme.palette.field2 }
    /// Card and field outlines, and dividers.
    static var line: Color { AppTheme.palette.line }
    static var hairline: Color { AppTheme.palette.hairline }
    static var toggleOn: Color { AppTheme.palette.toggleOn }

    /// [astral] in the Astral theme, [light] in the light themes: for one-off colors drawn for the night sky.
    static func pick(_ astral: Color, _ light: Color) -> Color { AppTheme.current == .astral ? astral : light }
}

var accentGradient: LinearGradient {
    LinearGradient(colors: AppTheme.palette.primary, startPoint: .topLeading, endPoint: .bottomTrailing)
}

/// The themes the user can pick in Tools. Astral is the original look.
enum AppTheme: String, CaseIterable, Identifiable {
    case astral, safak, kutup
    var id: String { rawValue }

    private static let key = "theme"
    private static var cached: AppTheme?

    static var current: AppTheme {
        get {
            if let cached { return cached }
            let value = AppTheme(rawValue: Shared.defaults.string(forKey: key) ?? "") ?? .astral
            cached = value
            return value
        }
        set {
            cached = newValue
            Shared.defaults.set(newValue.rawValue, forKey: key)
        }
    }

    static var palette: Palette { current.palette }

    /// The names are the same in every language.
    var name: String {
        switch self {
        case .astral: return "Astral"
        case .safak: return "Şafak"
        case .kutup: return "Kutup"
        }
    }

    var descriptionKey: String { "theme_\(rawValue)_description" }
    var isLight: Bool { self != .astral }
    var colorScheme: ColorScheme { isLight ? .light : .dark }

    var palette: Palette {
        switch self {
        case .astral: return .astral
        case .safak: return .safak
        case .kutup: return .kutup
        }
    }
}

/// Every color role of a theme.
struct Palette {
    var background: Color
    var ink: Color
    var soft: Color
    var muted: Color
    var accent: Color
    var onPrimary: Color
    var primary: [Color]
    var secondary: [Color]
    var secondaryText: Color
    var destructive: [Color]
    var destructiveText: Color
    var gold: Color
    var mint: Color
    var sky: Color
    var rose: Color
    var surface: [Color]
    var tint: [Color]
    var line: Color
    var hairline: Color
    var field: Color
    var field2: Color
    var toggleOn: Color
    var pillText: Color
    var pillFill: Color
    var radius: CGFloat
    var buttonRadius: CGFloat
    var timeDesign: Font.Design
    var timeWeight: Font.Weight
    var badge: [Color]
    var reminder: [Color]
    var reminderText: Color
    var reminderButton: Color
    var reminderButtonText: Color

    static let astral = Palette(
        background: Color(hex: 0x0B1021), ink: .white, soft: Color(hex: 0xD9DCF5), muted: Color(hex: 0xC0C4E1),
        accent: Color(hex: 0xC5BAFF), onPrimary: Color(hex: 0x0B1021),
        primary: [Color(hex: 0x9BDFFF), Color(hex: 0xC3A0FC)],
        secondary: [Color(argb: 0xA6253152), Color(argb: 0xA42F2149)], secondaryText: Color(hex: 0xC5BAFF),
        destructive: [Color(argb: 0xE65E213E), Color(argb: 0xE6461B36)], destructiveText: Color(hex: 0xFFC4D1),
        gold: Color(hex: 0xFFD98C), mint: Color(hex: 0x9BE8C0), sky: Color(hex: 0x9BDFFF), rose: Color(hex: 0xFFB4C4),
        surface: [Color(argb: 0xDD242F58), Color(argb: 0xD137204F)], tint: [Color(argb: 0xDD242F58), Color(argb: 0xD137204F)],
        line: Color(argb: 0x748C8CD8), hairline: Color(argb: 0x338C8CD8),
        field: Color(argb: 0xDA11192F), field2: Color(argb: 0xD6231C37), toggleOn: Color(hex: 0x6969BD),
        pillText: Color(hex: 0xE7DFFF), pillFill: Color(argb: 0x604E407B),
        radius: 20, buttonRadius: 18, timeDesign: .default, timeWeight: .light,
        badge: [Color(hex: 0x5B4BC4), Color(hex: 0x2B3C86)],
        reminder: [Color(hex: 0xFFB08A), Color(hex: 0xE57A9C), Color(hex: 0x8A57C2), Color(hex: 0x2E2C6E)],
        reminderText: .white, reminderButton: .white, reminderButtonText: Color(hex: 0x3A2A73))

    static let safak = Palette(
        background: Color(hex: 0xFBF6F0), ink: Color(hex: 0x2A1E17), soft: Color(hex: 0x4A382C), muted: Color(hex: 0x6E5848),
        accent: Color(hex: 0xB4501A), onPrimary: Color(hex: 0xFBF6F0),
        primary: [Color(hex: 0x2A1E17), Color(hex: 0x2A1E17)],
        secondary: [Color(hex: 0xF6E3D2), Color(hex: 0xF6E3D2)], secondaryText: Color(hex: 0x2A1E17),
        destructive: [Color(hex: 0xFBE3E0), Color(hex: 0xFBE3E0)], destructiveText: Color(hex: 0xB3261E),
        gold: Color(hex: 0x9A5F0E), mint: Color(hex: 0x2E7D4F), sky: Color(hex: 0xB4501A), rose: Color(hex: 0xB3261E),
        surface: [.white, .white], tint: [Color(hex: 0xF6E3D2), Color(hex: 0xF6E3D2)],
        line: Color(hex: 0xEADCCD), hairline: Color(hex: 0xEADCCD),
        field: Color(hex: 0xFBF6F0), field2: Color(hex: 0xFBF6F0), toggleOn: Color(hex: 0xD9581F),
        pillText: Color(hex: 0x8A4A22), pillFill: Color(hex: 0xF6E3D2),
        radius: 20, buttonRadius: 18, timeDesign: .serif, timeWeight: .regular,
        badge: [Color(hex: 0xF59A6B), Color(hex: 0xD9581F)],
        reminder: [Color(hex: 0xFFD8B0), Color(hex: 0xF59A6B), Color(hex: 0xC9466A)],
        reminderText: Color(hex: 0x2A1012), reminderButton: Color(hex: 0x2A1012), reminderButtonText: Color(hex: 0xFFF1E6))

    static let kutup = Palette(
        background: Color(hex: 0xF4F5F7), ink: Color(hex: 0x0E1116), soft: Color(hex: 0x2C333D), muted: Color(hex: 0x555C68),
        accent: Color(hex: 0x1E3FD0), onPrimary: .white,
        primary: [Color(hex: 0x2F5BFF), Color(hex: 0x2F5BFF)],
        secondary: [Color(hex: 0xE8ECFF), Color(hex: 0xE8ECFF)], secondaryText: Color(hex: 0x1E3FD0),
        destructive: [Color(hex: 0xFDE7E7), Color(hex: 0xFDE7E7)], destructiveText: Color(hex: 0xC62828),
        gold: Color(hex: 0x8A6D00), mint: Color(hex: 0x1B7A4C), sky: Color(hex: 0x1E3FD0), rose: Color(hex: 0xC62828),
        surface: [.white, .white], tint: [Color(hex: 0xE8ECFF), Color(hex: 0xE8ECFF)],
        line: Color(hex: 0xE3E5EA), hairline: Color(hex: 0xE3E5EA),
        field: Color(hex: 0xF4F5F7), field2: Color(hex: 0xF4F5F7), toggleOn: Color(hex: 0x2F5BFF),
        pillText: Color(hex: 0x1E3FD0), pillFill: Color(hex: 0xE8ECFF),
        radius: 12, buttonRadius: 10, timeDesign: .default, timeWeight: .medium,
        badge: [Color(hex: 0x2F5BFF), Color(hex: 0x1E3FD0)],
        reminder: [Color(hex: 0xDCE7FF), Color(hex: 0x7C9BFF), Color(hex: 0x1E2F8F)],
        reminderText: Color(hex: 0x0A1033), reminderButton: .white, reminderButtonText: Color(hex: 0x0A1033))
}

/// The night sky behind every screen: deep blue with two soft glows and a fixed field of stars.
struct Starfield: View {
    private struct Star { var x: CGFloat; var y: CGFloat; var size: CGFloat }
    private static let stars: [Star] = {
        var generator = SeededGenerator(seed: 87)
        return (0..<94).map { _ in
            Star(x: .random(in: 0...1, using: &generator), y: .random(in: 0...1, using: &generator), size: .random(in: 0...1, using: &generator))
        }
    }()

    var body: some View {
        if AppTheme.current.isLight {
            AppTheme.palette.background.ignoresSafeArea()
        } else {
            sky
        }
    }

    private var sky: some View {
        Canvas { context, size in
            context.fill(Path(CGRect(origin: .zero, size: size)), with: .color(Color(hex: 0x0B1021)))
            context.fill(Path(CGRect(origin: .zero, size: size)), with: .radialGradient(
                Gradient(colors: [Color(argb: 0x783E1B66), Color(argb: 0x003E1B66)]),
                center: CGPoint(x: size.width * 0.94, y: size.height * 0.72), startRadius: 0, endRadius: size.width * 0.86))
            context.fill(Path(CGRect(origin: .zero, size: size)), with: .radialGradient(
                Gradient(colors: [Color(argb: 0x68302C76), Color(argb: 0x00302C76)]),
                center: CGPoint(x: size.width * 0.13, y: size.height * 0.12), startRadius: 0, endRadius: size.width * 0.61))
            for star in Self.stars {
                let radius = (1 + star.size) * size.width / 530
                let rect = CGRect(x: star.x * size.width - radius, y: star.y * size.height - radius, width: radius * 2, height: radius * 2)
                context.fill(Path(ellipseIn: rect), with: .color(star.size > 0.9 ? Color(argb: 0xA7C6C6FF) : Color(argb: 0x49C6C6FF)))
            }
        }
        .ignoresSafeArea()
    }
}

/// A small deterministic random generator, so the stars stay in place.
struct SeededGenerator: RandomNumberGenerator {
    private var state: UInt64
    init(seed: UInt64) { state = seed &* 0x9E3779B97F4A7C15 | 1 }
    mutating func next() -> UInt64 {
        state ^= state << 13
        state ^= state >> 7
        state ^= state << 17
        return state
    }
}

/// The ringed purple planet used on the home card and the ringing screen.
struct AstralPlanet: View {
    var body: some View {
        Canvas { context, size in
            let x = size.width / 2, y = size.height / 2
            let radius = min(x, y) * 0.51
            guard radius > 0 else { return }
            let circle = Path(ellipseIn: CGRect(x: x - radius, y: y - radius, width: radius * 2, height: radius * 2))
            if AppTheme.current.isLight {
                // The light themes draw a plain sun instead of the night planet.
                let badge = AppTheme.palette.badge
                context.fill(Path(ellipseIn: CGRect(x: x - radius * 1.5, y: y - radius * 1.5, width: radius * 3, height: radius * 3)),
                             with: .color(badge[0].opacity(0.18)))
                context.fill(circle, with: .linearGradient(Gradient(colors: badge), startPoint: CGPoint(x: x - radius, y: y - radius),
                                                          endPoint: CGPoint(x: x + radius, y: y + radius)))
                return
            }
            context.fill(circle, with: .radialGradient(
                Gradient(stops: [.init(color: Color(hex: 0xB593FF), location: 0), .init(color: Color(hex: 0x514291), location: 0.43),
                                 .init(color: Color(hex: 0x131730), location: 1)]),
                center: CGPoint(x: x + radius * 0.42, y: y - radius * 0.48), startRadius: 0, endRadius: radius * 1.6))
            var ring = context
            ring.translateBy(x: x, y: y)
            ring.rotate(by: .degrees(-25))
            let oval = Path(ellipseIn: CGRect(x: -radius * 1.76, y: -radius * 0.34, width: radius * 3.52, height: radius * 0.68))
            ring.stroke(oval, with: .color(Color(argb: 0xB7C3BBFF)), lineWidth: radius * 0.047)
        }
        .accessibilityHidden(true)
    }
}

struct GlassCard: ViewModifier {
    var colors: [Color] = AppTheme.palette.surface
    var radius: CGFloat = AppTheme.palette.radius
    var stroke = Color.line
    var padding = EdgeInsets(top: 12, leading: 16, bottom: 12, trailing: 16)

    func body(content: Content) -> some View {
        content
            .padding(padding)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(LinearGradient(colors: colors, startPoint: .topLeading, endPoint: .bottomTrailing),
                        in: RoundedRectangle(cornerRadius: radius, style: .continuous))
            .overlay(RoundedRectangle(cornerRadius: radius, style: .continuous).stroke(stroke, lineWidth: 1))
    }
}

extension View {
    /// A card. Custom [colors] are drawn for the night sky; the light themes show them as their tinted surface.
    func card(_ colors: [Color]? = nil, radius: CGFloat? = nil, stroke: Color? = nil) -> some View {
        let palette = AppTheme.palette
        let fill = colors.map { AppTheme.current.isLight ? palette.tint : $0 } ?? palette.surface
        let corner = AppTheme.current.isLight ? palette.radius : (radius ?? palette.radius)
        return modifier(GlassCard(colors: fill, radius: corner, stroke: stroke ?? palette.line))
    }

    /// The standard screen frame: night sky, scrolling column, 20 pt margins.
    func screen() -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 10) { self }
                .padding(.horizontal, 20)
                .padding(.top, 8)
                .padding(.bottom, 24)
        }
        .scrollDismissesKeyboard(.interactively)
        .background(Starfield())
    }
}

enum ButtonKind { case primary, secondary, destructive, gold, mint }

struct BengButtonStyle: ButtonStyle {
    var kind: ButtonKind = .primary
    @Environment(\.isEnabled) private var enabled

    func makeBody(configuration: Configuration) -> some View {
        let background: AnyShapeStyle
        let foreground: Color
        let palette = AppTheme.palette
        let light = AppTheme.current.isLight
        switch kind {
        case .primary:
            background = AnyShapeStyle(accentGradient)
            foreground = palette.onPrimary
        case .secondary:
            background = AnyShapeStyle(LinearGradient(colors: palette.secondary, startPoint: .topLeading, endPoint: .bottomTrailing))
            foreground = palette.secondaryText
        case .destructive:
            background = AnyShapeStyle(LinearGradient(colors: palette.destructive, startPoint: .topLeading, endPoint: .bottomTrailing))
            foreground = palette.destructiveText
        case .gold:
            background = AnyShapeStyle(light ? LinearGradient(colors: [palette.gold, palette.gold], startPoint: .topLeading, endPoint: .bottomTrailing)
                                             : LinearGradient(colors: [.gold, Color(hex: 0xC3A0FC)], startPoint: .topLeading, endPoint: .bottomTrailing))
            foreground = light ? .white : .midnight
        case .mint:
            background = AnyShapeStyle(light ? LinearGradient(colors: [palette.mint, palette.mint], startPoint: .topLeading, endPoint: .bottomTrailing)
                                             : LinearGradient(colors: [.mint, .sky], startPoint: .topLeading, endPoint: .bottomTrailing))
            foreground = light ? .white : .midnight
        }
        return configuration.label
            .font(.body.weight(kind == .secondary ? .regular : .medium))
            .multilineTextAlignment(.center)
            .foregroundStyle(enabled ? foreground : .muted)
            .padding(.vertical, 12)
            .padding(.horizontal, 12)
            .frame(maxWidth: .infinity, minHeight: 48)
            .background(background, in: RoundedRectangle(cornerRadius: AppTheme.palette.buttonRadius, style: .continuous))
            .overlay(RoundedRectangle(cornerRadius: AppTheme.palette.buttonRadius, style: .continuous)
                .stroke(AppTheme.current.isLight ? Color.clear : Color.line, lineWidth: 1))
            .opacity(configuration.isPressed ? 0.75 : (enabled ? 1 : 0.6))
    }
}

extension Button {
    func bengStyle(_ kind: ButtonKind = .primary) -> some View { buttonStyle(BengButtonStyle(kind: kind)) }
}

/// A small rounded tag, e.g. a status or a Premium marker.
struct Pill: View {
    var text: String
    var color: Color = AppTheme.palette.pillText
    var fill: Color = AppTheme.palette.pillFill
    var stroke: Color = Color.pick(Color(argb: 0x668C8CD8), .clear)
    var icon: String?

    var body: some View {
        HStack(spacing: 6) {
            if let icon { Image(systemName: icon).font(.caption) }
            Text(text).lineLimit(1)
        }
        .font(.caption.weight(.medium))
        .foregroundStyle(color)
        .padding(.horizontal, 10)
        .padding(.vertical, 4)
        .background(fill, in: Capsule())
        .overlay(Capsule().stroke(stroke, lineWidth: 1))
    }

    static func premium() -> Pill { Pill(text: L.s("premium_badge"), color: .gold, fill: Color(argb: 0x40FFD98C), stroke: Color(argb: 0x99FFD98C)) }
    static func on(_ text: String) -> Pill { Pill(text: text, color: .mint, fill: Color(argb: 0x403A8A64), stroke: Color(argb: 0x889BE8C0)) }
}

/// A round, softly lit badge that holds a line icon.
struct IconBadge: View {
    var symbol: String
    var size: CGFloat = 52
    var colors: [Color] = AppTheme.palette.badge
    var tint: Color = .white

    var body: some View {
        Image(systemName: symbol)
            .font(.system(size: size * 0.42, weight: .regular))
            .foregroundStyle(tint)
            .frame(width: size, height: size)
            .background(LinearGradient(colors: colors, startPoint: .topLeading, endPoint: .bottomTrailing), in: Circle())
            .overlay(Circle().stroke(Color.white.opacity(0.4), lineWidth: 1))
            .accessibilityHidden(true)
    }
}

/// A heading with a light time-like font.
struct TimeText: View {
    var text: String
    var size: CGFloat
    var color: Color = .ink

    init(_ text: String, size: CGFloat, color: Color = .ink) {
        self.text = text
        self.size = size
        self.color = color
    }

    var body: some View {
        Text(text)
            .font(.system(size: size, weight: AppTheme.palette.timeWeight, design: AppTheme.palette.timeDesign))
            .tracking(size * 0.055)
            .monospacedDigit()
            .foregroundStyle(color)
    }
}

/// A toggle row in the app's style.
struct BengToggle: View {
    var title: String
    var locked = false
    @Binding var isOn: Bool

    var body: some View {
        Toggle(isOn: $isOn) {
            Text(locked ? "\(title)  ✦" : title).font(.body).foregroundStyle(Color.ink)
        }
        .tint(Color.toggleOn)
        .frame(minHeight: 48)
        .accessibilityLabel(locked ? L.s("premium_feature_description", title) : title)
    }
}

/// A row of choices that look like buttons, the chosen one filled.
struct ChoiceRow<Value: Hashable>: View {
    var values: [Value]
    var selected: Value
    var columns = 3
    var label: (Value) -> String
    var pick: (Value) -> Void

    var body: some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 6), count: columns), spacing: 8) {
            ForEach(values, id: \.self) { value in
                Button(label(value)) { pick(value) }.bengStyle(value == selected ? .primary : .secondary)
            }
        }
    }
}

struct HeroHeader: View {
    var symbol: String
    var colors: [Color]
    var title: String
    var description: String

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 14) {
                IconBadge(symbol: symbol, size: 60, colors: colors)
                Text(title).font(.title3.weight(.semibold)).foregroundStyle(Color.ink)
            }
            Text(description).font(.subheadline).foregroundStyle(Color.muted)
        }
        .card()
    }
}

extension Text {
    func sectionTitle() -> some View {
        font(.title2.weight(.semibold)).foregroundStyle(Color.ink).padding(.top, 18).accessibilityAddTraits(.isHeader)
    }
}
