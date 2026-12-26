import Foundation

@main
struct Tests {
    static func main() {
        let d = { (s: String) in Civil.parse(s)! }
        let december = d("2026-12-01")
        let jan = d("2027-01-01")
        precondition(december - Civil.monday(december) == 1)
        precondition(jan - Civil.monday(jan) == 4)
        precondition(Civil.month(d("2028-02-29")).length == 29)
        precondition(Civil.month(d("2027-02-10")).length == 28)
        precondition(Civil.parse("2026-02-31") == nil)
        for (key, week) in [("2026-12-26",52),("2026-12-28",53),("2027-01-03",53),("2027-01-04",1),("2025-12-29",1),("2024-12-30",1),("2026-06-15",25)] {
            precondition(Civil.week(d(key)) == week)
        }
        precondition(Civil.monthName(december) == "dec" && Civil.monthName(jan) == "jan" && Civil.monthName(d("2026-05-31")) == "maj")
        let history = ["2026-12-07","2026-12-14","2026-12-21","2026-12-22","2026-12-31","2026-12-31","2027-02-01"]
        let s = MonthSnapshot(days:history, today:jan-1)
        precondition(s.trained(on:jan-1))
        precondition(!s.trained(on:jan))
        precondition(s.streak(on:jan) == 4)
        precondition(s.streak(on:d("2027-01-10")) == 4)
        precondition(s.streak(on:d("2027-01-11")) == 0)
        precondition(MonthSnapshot(code:s.code) == s)
        precondition(MonthSnapshot(code:"bad.code") == nil)
        let old = MonthSnapshot(days:history, today:jan-1, stamp:100)
        let fresh = MonthSnapshot(days:["2026-12-31"], today:jan-1, stamp:1_800_000_000)
        precondition(MonthSnapshot(code:fresh.code) == fresh)
        precondition(MonthSnapshot.newest([old.code,"skräp",fresh.code]) == fresh)
        precondition(MonthSnapshot.newest([fresh.code,old.code]) == fresh)
        precondition(MonthSnapshot.newest([]) == nil)
        let trophies = MonthSnapshot(days:history, today:jan-1, prs:37, stamp:100)
        precondition(MonthSnapshot(code:trophies.code)!.prs == 37)
        precondition(!trophies.sameContent(as:old))
        precondition(MonthSnapshot(code:old.code.components(separatedBy:".").prefix(5).joined(separator:"."))! == old)
        precondition(MonthSnapshot(code:s.code.components(separatedBy:".").prefix(4).joined(separator:"."))!.sameContent(as:s))
        precondition(old.sameContent(as:s) && !fresh.sameContent(as:s))
        let next = MonthSnapshot(days:history+["2027-01-01"], today:jan)
        precondition(next.bits == 1 && next.weeks == 4)
        let m = MonthSnapshot(days:["2026-03-22","2026-03-29","2026-03-30"], today:d("2026-03-30"))
        precondition(m.weeks == 3)
        let local = Civil.day(ISO8601DateFormatter().date(from:"2026-12-31T23:10:00Z")!,zone:TimeZone(identifier:"Europe/Stockholm")!)
        precondition(local == jan)
        for year in 2024...2034 {
            for month in 1...12 {
                let key = String(format: "%04d-%02d-01",year,month)
                let start = d(key)
                let count = Civil.month(start).length
                let full = MonthSnapshot(days:(1...count).map { String(format:"%04d-%02d-%02d",year,month,$0) },today:start+count-1)
                precondition(MonthSnapshot(code:full.code) == full)
                precondition(full.bits.nonzeroBitCount == count)
                precondition(!full.trained(on:start+count))
                precondition(start - Civil.monday(start) + count <= 42)
            }
        }
        print("PASS: 132 months, rollover, daylight saving, deduplication, streaks and fallback codes.")
    }
}

