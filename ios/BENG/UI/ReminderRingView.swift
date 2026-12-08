import SwiftUI

/// The full-screen card a reminder opens at its moment: a soft dawn gradient instead of the alarm's night sky,
/// the reminder in large type, and only "Done" and "Snooze". There is no mission.
/// A long reminder (Premium) keeps ringing here until Done, because its system alarm stopped when it opened BENG;
/// a short one already played its chime with the notification.
struct ReminderRingView: View {
    @EnvironmentObject private var app: AppModel
    @Environment(\.dismiss) private var dismiss
    let state: RingState

    private var reminderId: String { String(state.alarmId.dropFirst(Reminders.prefix.count)) }
    private var reminder: Reminder? { Reminders.get(reminderId) }

    var body: some View {
        let reminder = reminder
        let palette = AppTheme.palette
        let text = palette.reminderText
        ZStack {
            LinearGradient(colors: palette.reminder, startPoint: .top, endPoint: .bottom).ignoresSafeArea()
            // A soft light at the top, like the sun coming up behind the text.
            RadialGradient(colors: [Color.white.opacity(0.35), .clear], center: .top, startRadius: 10, endRadius: 360)
                .ignoresSafeArea()
            VStack(spacing: 14) {
                Spacer(minLength: 24)
                Image(systemName: "bell.fill")
                    .font(.system(size: 34, weight: .regular))
                    .foregroundStyle(text)
                    .frame(width: 84, height: 84)
                    .background(text.opacity(0.18), in: Circle())
                    .overlay(Circle().stroke(text.opacity(0.5), lineWidth: 1))
                    .accessibilityHidden(true)
                Text(L.s("reminder_card_title").uppercased())
                    .font(.footnote.weight(.semibold)).tracking(2).foregroundStyle(text.opacity(0.85))
                Text(reminder?.title ?? L.s("reminder_notice_now"))
                    .font(.system(size: 38, weight: .bold))
                    .foregroundStyle(text)
                    .multilineTextAlignment(.center)
                    .minimumScaleFactor(0.6)
                    .lineLimit(4)
                if let note = reminder?.note, !note.isEmpty {
                    Text(note).font(.title3).foregroundStyle(text.opacity(0.9)).multilineTextAlignment(.center).lineLimit(6)
                }
                TimeText(L.clock(state.startedAt), size: 56, color: text).padding(.top, 6)
                Text(L.date(Day(state.startedAt))).font(.subheadline).foregroundStyle(text.opacity(0.85))
                Spacer(minLength: 24)
                Button(L.s("reminder_done")) { done() }.buttonStyle(ReminderButtonStyle(filled: true))
                Button(L.s("snooze_5")) { snooze() }.buttonStyle(ReminderButtonStyle(filled: false))
            }
            .padding(.horizontal, 28)
            .padding(.bottom, 24)
        }
        .interactiveDismissDisabled(true)
        .onAppear(perform: start)
        .onDisappear { AlarmAudio.shared.stop() }
    }

    private func start() {
        guard reminder?.sound == .long, Premium.unlocked, !AlarmAudio.shared.playing else { return }
        // Same 30-minute cap as a ringing alarm (RingStore.maxAge).
        AlarmAudio.shared.play(tone: BuiltInTone.all[0].id, crescendo: false, limit: RingStore.maxAge, vibrate: true)
    }

    private func done() {
        AlarmAudio.shared.stop()
        RingFlow.finish(state.alarmId, startedAt: state.startedAt, retry: false)
        Scheduler.request()
        dismiss()
    }

    private func snooze() {
        AlarmAudio.shared.stop()
        RingFlow.snooze(state.alarmId)
        Scheduler.request()
        dismiss()
    }
}

/// Buttons on the reminder card: a filled one for Done, an outline for Snooze, in the theme's reminder colors.
private struct ReminderButtonStyle: ButtonStyle {
    var filled: Bool

    func makeBody(configuration: Configuration) -> some View {
        let palette = AppTheme.palette
        let button = palette.reminderButton
        return configuration.label
            .font(.body.weight(.semibold))
            .foregroundStyle(filled ? palette.reminderButtonText : button)
            .frame(maxWidth: .infinity, minHeight: 54)
            .background(filled ? AnyShapeStyle(button.opacity(0.95)) : AnyShapeStyle(button.opacity(0.16)),
                        in: RoundedRectangle(cornerRadius: palette.buttonRadius + 4, style: .continuous))
            .overlay(RoundedRectangle(cornerRadius: palette.buttonRadius + 4, style: .continuous).stroke(button.opacity(0.55), lineWidth: 1))
            .opacity(configuration.isPressed ? 0.75 : 1)
    }
}
