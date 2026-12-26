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
}

struct Provider: AppIntentTimelineProvider {
    typealias Entry = CalendarEntry
    typealias Intent = CalendarOptions

    private func sample() -> CalendarEntry {
        let now = Date()
        let today = Civil.day(now)
        let days = [0,3,7,10,14,17,21].map { offset -> String in
            let date = Date(timeIntervalSince1970:Double(today-offset)*86400)
            let c = Civil.utc.dateComponents([.year,.month,.day],from:date)
            return String(format:"%04d-%02d-%02d",c.year!,c.month!,c.day!)
        }
        return CalendarEntry(date:now,snapshot:MonthSnapshot(days:days,today:today))
    }
    private func load(_ intent:CalendarOptions) -> MonthSnapshot? {
        SetlogGroup.read() ?? intent.fallback.flatMap { MonthSnapshot(code:$0) }
    }
    func placeholder(in context:Context) -> CalendarEntry { sample() }
    func snapshot(for configuration:Intent,in context:Context) async -> CalendarEntry {
        if context.isPreview { return sample() }
        return CalendarEntry(date:Date(),snapshot:load(configuration))
    }
    func timeline(for configuration:Intent,in context:Context) async -> Timeline<CalendarEntry> {
        let cal = Calendar(identifier:.gregorian)
        let now = Date()
        let start = cal.startOfDay(for:now)
        let data = load(configuration)
        var entries = [CalendarEntry(date:now,snapshot:data)]
        // Prepare midnight entries in advance, including a possible month or week change.
        for n in 1...8 {
            if let date = cal.date(byAdding:.day,value:n,to:start) {
                entries.append(CalendarEntry(date:date,snapshot:data))
            }
        }
        return Timeline(entries:entries,policy:.after(cal.date(byAdding:.day,value:1,to:start) ?? now.addingTimeInterval(86400)))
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
struct MonthView: View {
    @Environment(\.widgetFamily) private var family
    let entry: CalendarEntry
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
            Flame().fill(Color(rgb:colors.0)).frame(width:length*0.84,height:length)
            if weeks > 0 { Flame().fill(Color(rgb:colors.1)).frame(width:length*0.41,height:length*0.54)
                .padding(.bottom,length*0.02) }
        }
    }

    private func counter(_ size:CGFloat) -> some View {
        Text(verbatim:"x\(weeks)").font(.system(size:size,weight:.bold,design:.rounded))
            .foregroundStyle(Color(rgb:0xfffefa)).lineLimit(1).minimumScaleFactor(0.55)
    }

    private var dots: some View {
        let month = Civil.month(day)
        let offset = month.first-Civil.monday(month.first)
        let rows = (offset+month.length+6)/7
        return GeometryReader { geo in
            let step = min(geo.size.width/7,geo.size.height/CGFloat(rows))
            let diameter = step*0.55
            ZStack {
                ForEach(0..<month.length,id:\.self) { i in
                    let index = i+offset
                    let on = month.first+i <= day && entry.snapshot?.trained(on:month.first+i) == true
                    Circle().fill(Color(rgb:on ? 0xa6f5c9 : 0x477c74))
                        .frame(width:diameter,height:diameter)
                        .position(x:geo.size.width/2+CGFloat(index%7-3)*step,
                                  y:geo.size.height/2+(CGFloat(index/7)-CGFloat(rows-1)/2)*step)
                }
            }
        }
    }

    var body: some View {
        Group {
            if entry.snapshot == nil {
                VStack(spacing:5) {
                    Image(systemName:"calendar")
                    Text("Öppna Setlog").font(.headline)
                    Text("Inställningar → Hemskärm").font(.caption2)
                }.multilineTextAlignment(.center).foregroundStyle(.white)
            } else if family == .systemMedium {
                HStack(spacing:8) {
                    VStack(spacing:4) { mark(1);counter(29) }.frame(maxWidth:82)
                    dots
                }.padding(.horizontal,16).padding(.vertical,14)
            } else {
                let small = family == .systemSmall
                VStack(spacing:small ? 5 : 10) {
                    HStack(spacing:6) { mark(small ? 0.57 : 1.15);counter(small ? 18 : 30) }
                    dots
                }.padding(small ? 12 : 21)
            }
        }
        .containerBackground(for:.widget) { Color(rgb:0x084f47) }
        .widgetURL(URL(string:"setlog://today"))
        .accessibilityElement(children:.ignore)
        .accessibilityLabel(entry.snapshot == nil ? "Öppna inställningarna i Setlog" : "Setlog, \(weeks) veckor i rad")
    }
}

@main
struct SetlogCalendarWidget: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind:SetlogGroup.kind,intent:CalendarOptions.self,provider:Provider()) { entry in
            MonthView(entry:entry)
        }
        .configurationDisplayName("Setlog")
        .description("Månadens pass och veckostreak.")
        .supportedFamilies([.systemSmall,.systemMedium,.systemLarge])
        .contentMarginsDisabled()
    }
}

