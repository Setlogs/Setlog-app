import SwiftUI
import WidgetKit
import AppIntents

struct CalendarOptions: WidgetConfigurationIntent {
    static var title: LocalizedStringResource = "Setlog"
    static var description = IntentDescription("Lämna koden tom för automatisk uppdatering.")
    @Parameter(title: "Kalenderkod (reserv)")
    var fallback: String?
}

struct CalendarEntry: TimelineEntry {
    let date: Date
    let snapshot: MonthSnapshot?
    var loading = false
    var dark = SharedStore.read(SharedStore.theme).first == "dark"
}

enum CalendarSource {
    static func sample() -> CalendarEntry {
        let now = Date()
        let today = Civil.day(now)
        let days = [0,3,7,10,14,17,21].map { offset -> String in
            let date = Date(timeIntervalSince1970:Double(today-offset)*86400)
            let c = Civil.utc.dateComponents([.year,.month,.day],from:date)
            return String(format:"%04d-%02d-%02d",c.year!,c.month!,c.day!)
        }
        return CalendarEntry(date:now,snapshot:MonthSnapshot(days:days,today:today,prs:12))
    }
    static func current(_ fallback: String? = nil) -> CalendarEntry {
        CalendarEntry(date: Date(), snapshot: SharedStore.snapshot(fallback: fallback))
    }
    static func timeline(_ fallback: String? = nil) -> Timeline<CalendarEntry> {
        if let shared = SharedStore.snapshot() {
            SharedStore.write(String(shared.stamp), to: SharedStore.seen)
        }
        let cal = Calendar(identifier: .gregorian)
        let now = current(fallback)
        let start = cal.startOfDay(for: now.date)
        let later = (1...8).compactMap { cal.date(byAdding: .day, value: $0, to: start) }
            .map { CalendarEntry(date: $0, snapshot: now.snapshot) }
        return Timeline(entries: [now] + later, policy: .after(now.date.addingTimeInterval(3600)))
    }
}

struct AutomaticProvider: TimelineProvider {
    func placeholder(in context: Context) -> CalendarEntry {
        CalendarEntry(date: Date(), snapshot: nil, loading: true)
    }
    func getSnapshot(in context: Context, completion: @escaping (CalendarEntry) -> Void) {
        completion(context.isPreview ? CalendarSource.sample() : CalendarSource.current())
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<CalendarEntry>) -> Void) {
        completion(CalendarSource.timeline())
    }
}

struct CodeProvider: AppIntentTimelineProvider {
    func placeholder(in context: Context) -> CalendarEntry {
        CalendarEntry(date: Date(), snapshot: nil, loading: true)
    }
    func snapshot(for configuration: CalendarOptions, in context: Context) async -> CalendarEntry {
        context.isPreview ? CalendarSource.sample() : CalendarSource.current(configuration.fallback)
    }
    func timeline(for configuration: CalendarOptions, in context: Context) async -> Timeline<CalendarEntry> {
        CalendarSource.timeline(configuration.fallback)
    }
}

private struct Flame: Shape {
    func path(in rect:CGRect) -> Path {
        var path = Path()
        func p(_ x:CGFloat,_ y:CGFloat) -> CGPoint {
            CGPoint(x:rect.minX+x*rect.width/42,y:rect.minY+y*rect.height/50)
        }
        path.move(to:p(21,49))
        path.addCurve(to:p(8,15),control1:p(4,49),control2:p(-5,33))
        path.addCurve(to:p(12,23),control1:p(8,22),control2:p(12,23))
        path.addCurve(to:p(19,1),control1:p(12,13),control2:p(23,11))
        path.addCurve(to:p(32,23),control1:p(34,8),control2:p(34,19))
        path.addCurve(to:p(36,16),control1:p(35,22),control2:p(36,18))
        path.addCurve(to:p(21,49),control1:p(47,36),control2:p(36,49))
        path.closeSubpath()
        return path
    }
}
private extension Color {
    init(rgb:Int) {
        self.init(red:Double(rgb>>16 & 255)/255,green:Double(rgb>>8 & 255)/255,blue:Double(rgb & 255)/255)
    }
}
private struct Palette {
    let back, ink, soft, dot, trained, trophy: Int
    static let light = Palette(back:0xffffff,ink:0x111113,soft:0x6b6b72,dot:0xe6e6ea,trained:0x111113,trophy:0x111113)
    static let dark = Palette(back:0x111113,ink:0xffffff,soft:0xa0a0a8,dot:0x2c2c31,trained:0xffffff,trophy:0xffffff)
}
struct MonthView: View {
    @Environment(\.widgetFamily) private var family
    @Environment(\.widgetRenderingMode) private var mode
    // A tinted or clear Home Screen keeps only the opacity of each colour, so there the difference has to be opacity and shape.
    private var plain: Bool { mode != .fullColor }
    let entry: CalendarEntry
    private var look: Palette { entry.dark ? .dark : .light }
    private var day: Int { Civil.day(entry.date) }
    private var weeks: Int { entry.snapshot?.streak(on:day) ?? 0 }
    private var colors: (Int,Int) {
        switch weeks {
        case 0: return (0x969a9d,0x969a9d)
        case 1...2: return (0xf5ba52,0xfff4ba)
        case 3...5: return (0xff8044,0xffdf77)
        case 6...9: return (0xfc5775,0xffc3a0)
        case 10...15: return (0xb28bff,0xe1d3ff)
        default: return (0x52c9ff,0xcdfff3)
        }
    }

    private func mark(_ scale:CGFloat) -> some View {
        let length: CGFloat = (weeks == 0 ? 23 : 30 + min(20,CGFloat(weeks)*1.7))*scale
        return ZStack(alignment:.bottom) {
            Flame().fill(Color(rgb:colors.0)).opacity(plain && weeks > 0 ? 0.45 : 1).frame(width:length*0.84,height:length)
            if weeks > 0 { Flame().fill(Color(rgb:colors.1)).frame(width:length*0.41,height:length*0.54)
                .padding(.bottom,length*0.02) }
        }
    }

    private func counter(_ size:CGFloat) -> some View {
        Text(verbatim:"V.\(weeks)").font(.system(size:size,weight:.bold,design:.rounded))
            .foregroundStyle(Color(rgb:look.ink)).lineLimit(1).minimumScaleFactor(0.55)
    }

    private func trophies(_ size: CGFloat) -> some View {
        HStack(spacing: size*0.25) {
            Image(systemName: "trophy.fill").foregroundStyle(Color(rgb: look.trophy))
            Text(verbatim: "\(entry.snapshot?.prs ?? 0)").foregroundStyle(Color(rgb: look.ink))
        }
        .font(.system(size: size, weight: .bold, design: .rounded))
        .lineLimit(1).minimumScaleFactor(0.55)
    }

    private var dots: some View {
        let month = Civil.month(day)
        let offset = month.first-Civil.monday(month.first)
        let rows = (offset+month.length+6)/7
        let small = family == .systemSmall, large = family == .systemLarge
        let side: CGFloat = small ? 17 : large ? 30 : 22
        let header: CGFloat = small ? 11 : large ? 20 : 14
        let weekFont: CGFloat = small ? 7 : large ? 11 : 8.5
        return GeometryReader { geo in
            let step = min((geo.size.width-side)/7,(geo.size.height-header)/CGFloat(rows))
            let diameter = step*0.55
            let left = (geo.size.width-side-step*7)/2
            let top = (geo.size.height-header-step*CGFloat(rows))/2
            ZStack {
                Text(verbatim: Civil.monthName(day))
                    .font(.system(size: small ? 9 : large ? 15 : 11, weight: .semibold, design: .rounded))
                    .foregroundStyle(Color(rgb: look.soft).opacity(plain ? 0.75 : 1))
                    .frame(width: 44, alignment: .leading)
                    .position(x: left+22, y: top+header/2)
                ForEach(0..<rows, id: \.self) { row in
                    Text(verbatim: "v.\(Civil.week(month.first+max(0,row*7-offset)))")
                        .font(.system(size: weekFont, design: .rounded))
                        .foregroundStyle(Color(rgb: look.soft).opacity(plain ? 0.75 : 1))
                        .lineLimit(1).minimumScaleFactor(0.7)
                        .frame(width: side, alignment: .leading)
                        .position(x: left+side/2, y: top+header+(CGFloat(row)+0.5)*step)
                }
                ForEach(0..<month.length,id:\.self) { i in
                    let index = i+offset
                    let on = month.first+i <= day && entry.snapshot?.trained(on:month.first+i) == true
                    let now = month.first+i == day
                    ZStack {
                        Circle().fill(Color(rgb:on ? (now ? 0xff3b30 : look.trained) : look.dot))
                            .opacity(plain && !on ? 0.22 : 1)
                        if now && !on { Circle().strokeBorder(Color(rgb:0xff3b30),lineWidth:max(1,diameter*0.16)) }
                        if now && on && plain { Circle().stroke(Color(rgb:0xff3b30),lineWidth:max(1,diameter*0.1)).padding(-diameter*0.2) }
                    }
                        .frame(width:diameter,height:diameter)
                        .position(x:left+side+(CGFloat(index%7)+0.5)*step,
                                  y:top+header+(CGFloat(index/7)+0.5)*step)
                }
            }
        }
    }

    var body: some View {
        Group {
            if entry.loading {
                VStack(spacing:8) {
                    Text("Laddar …").font(.caption).foregroundStyle(Color(rgb:look.ink))
                    dots
                }.padding(14)
            } else if entry.snapshot == nil {
                VStack(spacing:5) {
                    Image(systemName:"calendar")
                    Text("Öppna Setlog").font(.headline)
                    Text("Inställningar → Hemskärm").font(.caption2)
                }.multilineTextAlignment(.center).foregroundStyle(Color(rgb:look.ink))
            } else if family == .systemMedium {
                HStack(spacing:8) {
                    VStack(spacing:4) { mark(1);counter(27);trophies(17) }.frame(maxWidth:82)
                    dots
                }.padding(.horizontal,16).padding(.vertical,14)
            } else {
                let small = family == .systemSmall
                VStack(spacing:small ? 5 : 10) {
                    HStack(spacing:6) {
                        mark(small ? 0.57 : 1.15)
                        counter(small ? 18 : 30)
                        Spacer(minLength:4)
                        trophies(small ? 16 : 27)
                    }
                    dots
                }.padding(small ? 12 : 21)
            }
        }
        .containerBackground(for:.widget) { Color(rgb:look.back) }
        .widgetURL(URL(string:"setlog://today"))
        .accessibilityElement(children:.ignore)
        .accessibilityLabel(entry.snapshot == nil ? "Öppna inställningarna i Setlog" : "Setlog, \(weeks) veckor i rad, \(entry.snapshot?.prs ?? 0) PR")
    }
}

private extension WidgetConfiguration {
    func setlogStyle(_ name: String, _ info: String) -> some WidgetConfiguration {
        configurationDisplayName(name)
            .description(info)
            .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
            .contentMarginsDisabled()
    }
}

struct AutomaticWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "SetlogCalendar", provider: AutomaticProvider()) { MonthView(entry: $0) }
            .setlogStyle("Setlog", "Månadens pass, veckostreak och antal PR.")
    }
}

struct CodeWidget: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind: "SetlogMonth", intent: CalendarOptions.self, provider: CodeProvider()) { MonthView(entry: $0) }
            .setlogStyle("Setlog med kod", "Reserv om den vanliga widgeten inte får kontakt med appen.")
    }
}

@main
struct SetlogWidgets: WidgetBundle {
    var body: some Widget {
        AutomaticWidget()
        CodeWidget()
    }
}
