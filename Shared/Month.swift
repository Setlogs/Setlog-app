import Foundation

// Local calendar days mapped to civil-day numbers. DST never changes the length of a week here.
enum Civil {
    static let utc: Calendar = {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(secondsFromGMT: 0)!
        return c
    }()
    static func number(_ components: DateComponents) -> Int {
        let c = DateComponents(year: components.year, month: components.month, day: components.day)
        return Int(utc.date(from: c)!.timeIntervalSince1970 / 86400)
    }
    static func day(_ date: Date, zone: TimeZone = .current) -> Int {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = zone
        return number(calendar.dateComponents([.year, .month, .day], from: date))
    }
    static func parse(_ key: String) -> Int? {
        let pieces = key.split(separator: "-").compactMap { Int($0) }
        guard key.utf8.count == 10, pieces.count == 3, (1900...9999).contains(pieces[0]),
              (1...12).contains(pieces[1]), (1...31).contains(pieces[2]) else { return nil }
        let c = DateComponents(year: pieces[0], month: pieces[1], day: pieces[2])
        guard c.isValidDate(in: utc) else { return nil }
        return number(c)
    }
    static func monday(_ day: Int) -> Int { day - ((day + 3) % 7 + 7) % 7 }
    static func month(_ day: Int) -> (first: Int, length: Int) {
        let d = Date(timeIntervalSince1970: Double(day) * 86400)
        let first = day - utc.component(.day, from: d) + 1
        return (first, utc.range(of: .day, in: .month, for: d)!.count)
    }
}

struct MonthSnapshot: Equatable {
    let first: Int
    let bits: Int
    let latest: Int
    let weeks: Int

    init(days: [String], today: Int) {
        let days = Set(days.compactMap(Civil.parse).filter { $0 <= today })
        let beginning = Civil.month(today).first
        first = beginning
        bits = days.filter { $0 >= beginning }.reduce(0) { $0 | (1 << ($1 - beginning)) }
        let logged = Set(days.map(Civil.monday))
        let current = Civil.monday(today)
        let last = logged.contains(current) ? current : current - 7
        var n = 0
        while logged.contains(last - 7*n) { n += 1 }
        latest = n == 0 ? 0 : last
        weeks = n
    }

    // Only the monthly bit mask and week summary are shared. No sets, weights or notes.
    var code: String {
        [first,bits,latest,weeks].map { String($0, radix: 36, uppercase: true) }.joined(separator: ".")
    }
    init?(code: String) {
        let parts = code.trimmingCharacters(in: .whitespacesAndNewlines).components(separatedBy: ".")
        let n = parts.compactMap { Int($0, radix: 36) }
        guard parts.count == 4, n.count == 4, (0...3000000).contains(n[0]),
              (0...2147483647).contains(n[1]), (0...3000000).contains(n[2]),
              (0...100000).contains(n[3]), Civil.month(n[0]).first == n[0] else { return nil }
        first = n[0]; bits = n[1]; latest = n[2]; weeks = n[3]
    }
    func streak(on day: Int) -> Int {
        let delta = Civil.monday(day) - latest
        return delta == 0 || delta == 7 ? weeks : 0
    }
    func trained(on day: Int) -> Bool {
        let index = day - first
        return (0..<31).contains(index) && Civil.month(day).first == first && bits & (1 << index) != 0
    }
}

enum SetlogGroup {
    static let kind = "SetlogMonth"
    #if os(iOS)
    static var file: URL? {
        guard let group = Bundle.main.object(forInfoDictionaryKey: "SetlogGroup") as? String else { return nil }
        return FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: group)?
            .appendingPathComponent("setlog-month-v3.txt")
    }
    static func read() -> MonthSnapshot? {
        guard let file, let value = try? String(contentsOf: file, encoding: .utf8) else { return nil }
        return MonthSnapshot(code: value)
    }
    #endif
}

