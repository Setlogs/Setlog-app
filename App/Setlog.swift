import UIKit
import WebKit
import WidgetKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {}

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
    private var previousCode = ""
    private var previousState = ""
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
        web.backgroundColor = UIColor(red:0.969,green:0.965,blue:0.945,alpha:1)
        web.navigationDelegate = self
        view = web
        loadDiary()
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

    // Open only intentional taps on cited papers in the external browser.
    // The local training log and its script bridge stay on the bundled page.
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
        if let days = data["calendar"] as? [String] {
            lastDays = days
            refreshCalendar(force:true)
        }
        if let s = data["share"] as? String { share(s) }
        if data["copyMonth"] as? Bool == true, let code = snapshot?.code {
            UIPasteboard.general.setItems([["public.utf8-plain-text":code]],
                options:[.localOnly:true,.expirationDate:Date().addingTimeInterval(300)])
            web.evaluateJavaScript("toast('Kalenderkoden är kopierad')",completionHandler:nil)
        }
    }

    private func share(_ text:String) {
        let sheet = UIActivityViewController(activityItems:[text], applicationActivities:nil)
        sheet.popoverPresentationController?.sourceView = view
        present(sheet,animated:true)
    }

    func refreshCalendar(force:Bool = false) {
        guard let lastDays else { return }
        let next = MonthSnapshot(days:lastDays,today:Civil.day(Date()))
        snapshot = next
        let code = next.code
        let state: String
        if let file = SetlogGroup.file {
            do {
                if SetlogGroup.read() != next {
                    try Data(code.utf8).write(to:file,options:[.atomic,.completeFileProtectionUntilFirstUserAuthentication])
                    WidgetCenter.shared.reloadTimelines(ofKind:SetlogGroup.kind)
                }
                state = "ready"
            } catch { state = "failed" }
        } else { state = "missing" }
        if force || state != previousState || code != previousCode {
            web.evaluateJavaScript("window.setCalendarState?.('\(state)')",completionHandler:nil)
            previousState = state
            previousCode = code
        }
    }
}

