import UIKit
import UserNotifications
import WebKit
import WidgetKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        return true
    }
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler done: @escaping (UNNotificationPresentationOptions) -> Void) {
        done([.banner, .sound])
    }
}

@objc(LogScene)
final class LogScene: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?
    private var screen: LogController?
    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        let controller = LogController()
        let w = UIWindow(windowScene: scene)
        w.overrideUserInterfaceStyle = .light
        screen = controller
        w.rootViewController = controller
        window = w
        w.makeKeyAndVisible()
    }
    func sceneDidBecomeActive(_ scene: UIScene) {
        screen?.refreshCalendar()
    }
}

final class MessageRelay: NSObject, WKScriptMessageHandler {
    weak var owner: LogController?
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, message.frameInfo.request.url?.isFileURL == true,
              let data = message.body as? [String:Any] else { return }
        owner?.receive(data)
    }
}

final class LogController: UIViewController, WKNavigationDelegate {
    private var web: WKWebView!
    private var lastDays: [String]?
    private var lastPRs = 0
    private var notices: [[String: Any]] = []
    private var snapshot: MonthSnapshot?
    private let defaults = UserDefaults.standard

    override func loadView() {
        let config = WKWebViewConfiguration()
        config.ignoresViewportScaleLimits = false
        let relay = MessageRelay()
        relay.owner = self
        config.userContentController.add(relay, name:"setlog")
        web = WKWebView(frame:.zero,configuration:config)
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.scrollView.pinchGestureRecognizer?.isEnabled = false
        web.scrollView.bouncesZoom = false
        web.isOpaque = false
        web.navigationDelegate = self
        view = web
        applyTheme()
        loadDiary()
    }
    private var dark: Bool { defaults.string(forKey:"theme") == "dark" }
    override var preferredStatusBarStyle: UIStatusBarStyle { dark ? .lightContent : .darkContent }
    private func applyTheme() {
        web.backgroundColor = dark ? UIColor(red:0.043,green:0.043,blue:0.047,alpha:1)
            : .white
        setNeedsStatusBarAppearanceUpdate()
    }
    private func loadDiary() {
        let content = web.configuration.userContentController
        content.removeAllUserScripts()
        if let saved = defaults.string(forKey:"diary") {
            let code = Data(saved.utf8).base64EncodedString()
            content.addUserScript(WKUserScript(source:"window.setlogInitial='\(code)';",injectionTime:.atDocumentStart,forMainFrameOnly:true))
        }
        guard let url = Bundle.main.url(forResource:"index",withExtension:"html") else { return }
        web.loadFileURL(url,allowingReadAccessTo:url)
    }
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { loadDiary() }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { decisionHandler(.cancel); return }
        if url.isFileURL { decisionHandler(.allow); return }
        decisionHandler(.cancel)
        if action.navigationType == .linkActivated, url.scheme == "https",
           let host = url.host, ["pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov", "doi.org"].contains(host) {
            UIApplication.shared.open(url)
        }
    }

    func receive(_ data:[String:Any]) {
        if let text = data["save"] as? String { defaults.set(text,forKey:"diary") }
        if let theme = data["theme"] as? String, ["light", "dark"].contains(theme) {
            defaults.set(theme,forKey:"theme")
            applyTheme()
            if SharedStore.read(SharedStore.theme).first != theme {
                SharedStore.write(theme, to: SharedStore.theme)
                WidgetCenter.shared.reloadAllTimelines()
            }
        }
        if let days = data["calendar"] as? [String] {
            lastDays = days
            lastPRs = data["prs"] as? Int ?? 0
            refreshCalendar(force:true)
        }
        if let items = data["notices"] as? [[String: Any]] { schedule(items) }
        if data["openSettings"] as? Bool == true, let url = URL(string: UIApplication.openSettingsURLString) {
            UIApplication.shared.open(url)
        }
        if data["checkWidget"] as? Bool == true { checkWidget() }
        if let s = data["share"] as? String { share(s) }
        if let text = data["file"] as? String, let name = data["name"] as? String { shareFile(text, name: name) }
        if data["copyMonth"] as? Bool == true, let code = snapshot?.code {
            UIPasteboard.general.setItems([["public.utf8-plain-text":code]],
                options:[.localOnly:true,.expirationDate:Date().addingTimeInterval(300)])
            web.evaluateJavaScript("toast('Kalenderkoden är kopierad')",completionHandler:nil)
        }
    }

    private func schedule(_ items: [[String: Any]]) {
        notices = items
        let center = UNUserNotificationCenter.current()
        guard !items.isEmpty else { center.removeAllPendingNotificationRequests(); return }
        center.requestAuthorization(options: [.alert, .sound]) { [weak self] granted, _ in
            DispatchQueue.main.async {
                guard let self else { return }
                self.web.evaluateJavaScript("window.setNoticeState?.('\(granted ? "granted" : "denied")')", completionHandler: nil)
                center.removeAllPendingNotificationRequests()
                guard granted else { return }
                for (index, item) in self.notices.prefix(60).enumerated() {
                    guard let at = (item["at"] as? NSNumber)?.doubleValue else { continue }
                    let content = UNMutableNotificationContent()
                    content.title = item["title"] as? String ?? "Setlog"
                    content.body = item["body"] as? String ?? ""
                    content.sound = .default
                    let parts = Calendar.current.dateComponents([.year, .month, .day, .hour, .minute],
                                                                from: Date(timeIntervalSince1970: at / 1000))
                    let trigger = UNCalendarNotificationTrigger(dateMatching: parts, repeats: false)
                    center.add(UNNotificationRequest(identifier: "rest-\(index)", content: content, trigger: trigger))
                }
            }
        }
    }

    private func shareFile(_ text: String, name: String) {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent((name as NSString).lastPathComponent)
        do {
            try Data(text.utf8).write(to: url, options: .atomic)
            share(url)
        } catch {
            web.evaluateJavaScript("toast('Filen kunde inte skapas')", completionHandler: nil)
        }
    }

    private func share(_ item: Any) {
        let sheet = UIActivityViewController(activityItems: [item], applicationActivities: nil)
        sheet.popoverPresentationController?.sourceView = view
        present(sheet,animated:true)
    }

    func refreshCalendar(force: Bool = false) {
        guard let lastDays else { return }
        let today = Civil.day(Date())
        let saved = SharedStore.snapshot()
        var next = MonthSnapshot(days: lastDays, today: today, prs: lastPRs)
        if let saved, saved.sameContent(as: next) {
            next = saved
        } else {
            let stamp = max(Int(Date().timeIntervalSince1970), (saved?.stamp ?? 0) + 1)
            next = MonthSnapshot(days: lastDays, today: today, prs: lastPRs, stamp: stamp)
        }
        if force || next != snapshot {
            SharedStore.write(next.code, to: SharedStore.month)
            WidgetCenter.shared.reloadAllTimelines()
        }
        snapshot = next
        checkWidget()
    }

    private func checkWidget() {
        reportWidget()
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in self?.reportWidget() }
    }

    private func reportWidget() {
        guard let snapshot else { return }
        let plugin = Bundle.main.builtInPlugInsURL?.appendingPathComponent("SetlogWidget.appex")
        let seen = SharedStore.read(SharedStore.seen).compactMap { Int($0) }.max()
        let state: String
        if plugin.map({ FileManager.default.fileExists(atPath: $0.path) }) != true {
            state = "removed"
        } else if let seen {
            state = seen >= snapshot.stamp ? "ready" : "waiting"
        } else {
            state = SharedStore.hasGroup ? "unseen" : "missing"
        }
        web.evaluateJavaScript("window.setCalendarState?.('\(state)')", completionHandler: nil)
    }
}
