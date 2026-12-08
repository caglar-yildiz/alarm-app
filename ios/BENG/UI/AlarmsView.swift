import SwiftUI
import AlarmKit
import UserNotifications

struct EditorTarget: Identifiable {
    var id: String
    var alarm: Alarm?
}

struct AlarmsView: View {
    @EnvironmentObject private var app: AppModel
    @State private var editing: EditorTarget?
    @State private var deleting: Alarm?
    @State private var notificationsAllowed = true
    /// Permissions the user was just sent to Settings for, and the ones still off when they came back.
    @State private var permissionsAsked: Set<PermissionsCard.Step> = []
    @State private var permissionsStillOff: Set<PermissionsCard.Step> = []

    var body: some View {
        let _ = app.revision
        let alarms = AlarmStore.all().sorted { $0.time < $1.time }
        VStack(alignment: .leading, spacing: 10) {
            if let ring = app.ring { ringingCard(ring) }
            WakeConfirmations()
            PermissionsCard(notificationsAllowed: notificationsAllowed, asked: $permissionsAsked, stillOff: permissionsStillOff)
            nextAlarmCard()
            Button(L.s("add_alarm")) { editing = EditorTarget(id: "new", alarm: nil) }.bengStyle()
            Text(L.s("my_alarms")).sectionTitle()
            if alarms.isEmpty {
                Text(L.s("no_alarms")).foregroundStyle(Color.muted).card()
            }
            ForEach(alarms) { alarm in alarmCard(alarm) }
        }
        .screen()
        .sheet(item: $editing) { target in AlarmEditorView(original: target.alarm).environmentObject(app) }
        .confirmationDialog(L.s("editor_delete_confirm"), isPresented: Binding(get: { deleting != nil }, set: { if !$0 { deleting = nil } }),
                            titleVisibility: .visible) {
            Button(L.s("delete"), role: .destructive) {
                if let alarm = deleting { AlarmStore.delete(alarm.id); Scheduler.request() }
            }
            Button(L.s("cancel"), role: .cancel) {}
        }
        .task(id: app.revision) {
            notificationsAllowed = await UNUserNotificationCenter.current().notificationSettings().authorizationStatus != .denied
            // Back from Settings: a permission the user went there for and left off is called out on the card.
            permissionsStillOff.formUnion(permissionsAsked)
            permissionsAsked = []
        }
    }

    private func ringingCard(_ ring: RingState) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            let reminder = ring.alarmId.hasPrefix(Reminders.prefix)
                ? Reminders.get(String(ring.alarmId.dropFirst(Reminders.prefix.count))) : nil
            Text(L.s(reminder == nil ? "alarm_ringing" : "reminder_card_title")).font(.title3.weight(.semibold)).foregroundStyle(Color.ink)
            if let label = reminder?.title ?? AlarmStore.get(ring.alarmId)?.label, !label.isEmpty { Text(label).foregroundStyle(Color.ink) }
            Button(L.s("open_ringing_alarm")) { app.ringDismissed = false }.bengStyle()
        }
        .card()
    }

    private func nextAlarmCard() -> some View {
        let next = AlarmStore.nextRing()?.1
        let authorized = isDemo || AlarmManager.shared.authorizationState == .authorized
        return VStack(alignment: .leading, spacing: 4) {
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(L.s("next_alarm")).font(.subheadline).foregroundStyle(Color.muted)
                    Text(next == nil ? L.s("no_alarm_planned") : (!authorized ? L.s("alarm_permission_needed") : L.nextAlarm(next!)))
                        .font(.title2.weight(.semibold)).foregroundStyle(Color.ink)
                    if let summary = RemindersView.nextReminderSummary() {
                        Button { app.tab = .reminders } label: {
                            Text(summary).font(.footnote).foregroundStyle(Color.pick(Color(hex: 0xD9DCF5), .soft)).lineLimit(2).multilineTextAlignment(.leading)
                        }
                    }
                    if authorized, let sleep = sleepNowText() {
                        Text(sleep).font(.footnote).foregroundStyle(Color.pick(Color(hex: 0xC9C3F0), .soft))
                    }
                }
                Spacer(minLength: 4)
                AstralPlanet().frame(width: 112, height: 96)
            }
            Button {
                app.tab = .tools
                app.tool = .wake
            } label: {
                if Premium.unlocked && WakeCheck.enabled {
                    Pill(text: L.s("wake_chip_on", WakeCheck.delay), color: .mint, fill: Color(argb: 0x403A8A64), stroke: Color(argb: 0x889BE8C0), icon: "alarm.waves.left.and.right")
                } else {
                    Pill(text: L.s("wake_chip_off"), color: .gold, fill: Color(argb: 0x30FFD98C), stroke: Color(argb: 0x88FFD98C), icon: "alarm.waves.left.and.right")
                }
            }
            .frame(minHeight: 40)
            if let vacation = AlarmStore.vacation {
                Button {
                    app.tab = .tools
                    app.tool = .vacation
                } label: {
                    Pill(text: vacation.started() ? L.s("vacation_chip_active", L.date(vacation.until)) : L.s("vacation_chip_scheduled", L.date(vacation.from)),
                         color: Color.pick(Color(hex: 0xB8F0EA), .mint), fill: Color(argb: 0x403AA6A0), stroke: Color(argb: 0x883AA6A0), icon: "beach.umbrella")
                }
                .frame(minHeight: 40)
            }
        }
        .card()
    }

    /// "Sleep now and you get 7 h 40 min" when the next real alarm is within a night's reach.
    private func sleepNowText() -> String? {
        guard let next = Bedtime.nextAlarm() else { return nil }
        let minutes = Int(next.timeIntervalSinceNow / 60)
        guard (60...16 * 60).contains(minutes) else { return nil }
        return L.s("bedtime_sleep_now", L.sleepDuration(minutes))
    }

    static func repeatText(_ alarm: Alarm) -> String {
        if alarm.days.isEmpty { return alarm.date.map { L.date($0) } ?? L.s("repeat_once") }
        if alarm.days.count == 7 { return L.s("repeat_every_day") }
        if alarm.days == [6, 7] { return L.s("repeat_weekend") }
        if alarm.days == Set(1...5) { return L.s("repeat_weekdays") }
        return alarm.days.sorted().map { L.weekday($0, short: true) }.joined(separator: " · ")
    }

    private func skippedDate(_ alarm: Alarm) -> Day? {
        guard let skip = alarm.skipDate, alarm.enabled, alarm.repeating, skip >= .today() else { return nil }
        return skip
    }

    private func alarmCard(_ alarm: Alarm) -> some View {
        let dateExpired = alarm.date != nil && !alarm.repeating && alarm.nextAfter(Date()) == nil
        let color: Color = alarm.enabled ? Color.ink : .muted
        return VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 10) {
                TimeText(alarm.time.text, size: 35, color: color)
                if !alarm.label.isEmpty {
                    Text(alarm.label).font(.body.weight(.semibold)).foregroundStyle(color).lineLimit(2)
                }
                Spacer()
                Toggle("", isOn: Binding(get: { alarm.enabled && !dateExpired }, set: { on in
                    if on && dateExpired {
                        editing = EditorTarget(id: alarm.id, alarm: alarm)
                    } else {
                        var copy = alarm
                        copy.enabled = on
                        copy.snoozeAt = nil
                        AlarmStore.save(copy)
                        Scheduler.request()
                    }
                }))
                .labelsHidden()
                .tint(Color.toggleOn)
                .accessibilityLabel(L.s("alarm_switch_description", alarm.time.text))
                Menu {
                    menuItems(alarm)
                } label: {
                    Image(systemName: "ellipsis").rotationEffect(.degrees(90)).foregroundStyle(Color.muted).frame(width: 36, height: 44)
                }
                .accessibilityLabel(L.s("alarm_more", alarm.time.text))
            }
            HStack(spacing: 5) {
                Pill(text: Self.repeatText(alarm))
                if alarm.task != .noTask { Pill(text: alarm.task.label) }
            }
            if let skipped = skippedDate(alarm) {
                Button {
                    var copy = alarm
                    copy.skipDate = nil
                    AlarmStore.save(copy)
                    Scheduler.request()
                } label: {
                    Text(L.s("skip_until", L.date(skipped))).font(.footnote.weight(.medium)).foregroundStyle(Color.accent)
                        .padding(.horizontal, 10).frame(minHeight: 36)
                        .background(Color(argb: 0x30A0D8FF), in: Capsule()).overlay(Capsule().stroke(Color(argb: 0x669BDFFF)))
                }
                .accessibilityLabel(L.s("skip_tag_description", L.s("skip_until", L.date(skipped))))
            }
            if dateExpired && alarm.enabled {
                Text(L.s("alarm_date_passed")).font(.footnote).foregroundStyle(Color.muted)
            }
            if let snooze = alarm.snoozeAt, snooze > Date() {
                Button(L.s("cancel_snooze")) {
                    var copy = alarm
                    copy.snoozeAt = nil
                    AlarmStore.save(copy)
                    Scheduler.request()
                }.bengStyle(.secondary)
            }
        }
        .card()
        .contentShape(Rectangle())
        .onTapGesture { editing = EditorTarget(id: alarm.id, alarm: alarm) }
    }

    @ViewBuilder private func menuItems(_ alarm: Alarm) -> some View {
        if alarm.enabled && alarm.repeating {
            if skippedDate(alarm) != nil {
                Button(L.s("skip_undo_menu")) {
                    var copy = alarm
                    copy.skipDate = nil
                    AlarmStore.save(copy)
                    Scheduler.request()
                }
            } else if let next = AlarmStore.next(alarm) {
                Button(L.s("skip_next_menu", L.date(Day(next)))) {
                    var copy = alarm
                    copy.skipDate = Day(next)
                    AlarmStore.save(copy)
                    Scheduler.request()
                }
            }
        }
        Button(L.s("editor_delete"), role: .destructive) { deleting = alarm }
    }
}

/// Pending "are you awake?" confirmations; shown wherever the user lands first.
struct WakeConfirmations: View {
    @EnvironmentObject private var app: AppModel

    var body: some View {
        let _ = app.revision
        let pending = Premium.unlocked ? WakeCheck.active().compactMap { AlarmStore.get($0.alarmId) } : []
        if !pending.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                Text(L.s("wake_prompt_title")).font(.title3.weight(.semibold)).foregroundStyle(Color.ink)
                Text(L.s("wake_prompt_text")).font(.subheadline).foregroundStyle(Color.pick(Color(hex: 0xF1E6D6), .soft))
                ForEach(pending) { alarm in
                    Button(L.s("wake_confirm_for", alarm.label.isEmpty ? alarm.time.text : alarm.label)) {
                        WakeCheck.confirm(alarm.id)
                        Scheduler.request()
                    }.bengStyle()
                }
            }
            .card([Color(argb: 0xEE6B4A2A), Color(argb: 0xEE4A2A5E)])
        }
    }
}

/// Alarm and notification permissions that are missing, with a way to fix each.
/// BENG cannot do its job without them, so this is the first card on the screen and it is hard to miss.
struct PermissionsCard: View {
    enum Step { case alarms, notifications }

    var notificationsAllowed: Bool
    @Binding var asked: Set<Step>
    var stillOff: Set<Step>
    @EnvironmentObject private var app: AppModel

    var body: some View {
        let _ = app.revision
        let alarmState = AlarmManager.shared.authorizationState
        if !isDemo && (alarmState != .authorized || !notificationsAllowed) {
            VStack(alignment: .leading, spacing: 8) {
                Text(L.s("missing_permissions")).font(.headline).foregroundStyle(Color.gold).accessibilityAddTraits(.isHeader)
                Text(L.s("missing_permissions_intro")).font(.subheadline).foregroundStyle(Color.ink)
                if alarmState == .notDetermined {
                    Text(L.s("permission_exact_alarm")).font(.footnote).foregroundStyle(Color.muted)
                    Button(L.s("permission_exact_alarm_button")) {
                        Task {
                            _ = try? await AlarmManager.shared.requestAuthorization()
                            Scheduler.request()
                        }
                    }.bengStyle(.secondary)
                } else if alarmState == .denied {
                    Text(L.s("ios_alarms_denied")).font(.footnote).foregroundStyle(Color.muted)
                    Button(L.s("ios_open_settings")) { fix(.alarms) }.bengStyle(.secondary)
                    if stillOff.contains(.alarms) { stillOffNote }
                }
                if !notificationsAllowed {
                    Text(L.s("permission_notifications")).font(.footnote).foregroundStyle(Color.muted)
                    Button(L.s("permission_notifications_button")) { fix(.notifications) }.bengStyle(.secondary)
                    if stillOff.contains(.notifications) { stillOffNote }
                }
            }
            .card([Color(argb: 0xDD3A3046), Color(argb: 0xD14A2B3D)], stroke: Color(argb: 0xCCFFD98C))
        }
    }

    private var stillOffNote: some View {
        Text(L.s("permission_still_off")).font(.footnote).foregroundStyle(Color.gold)
    }

    /// Both are switched on in the app's page in Settings; remembers which one the user went there for.
    private func fix(_ step: Step) {
        asked.insert(step)
        openSettings()
    }
}

func openSettings() {
    if let url = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(url) }
}
