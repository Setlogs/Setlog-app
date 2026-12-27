import Foundation
import Security

enum SharedStore {
    static let month = "setlog-month-v4"
    static let seen = "setlog-seen-v4"
    static let theme = "setlog-theme-v1"

    private static let entitlements: [String: Any] = {
        let url = Bundle.main.bundleURL.appendingPathComponent("embedded.mobileprovision")
        guard let data = try? Data(contentsOf: url),
              let start = data.range(of: Data("<?xml".utf8)),
              let end = data.range(of: Data("</plist>".utf8), in: start.lowerBound..<data.endIndex),
              let plist = try? PropertyListSerialization.propertyList(
                from: data.subdata(in: start.lowerBound..<end.upperBound), format: nil) as? [String: Any]
        else { return [:] }
        return plist["Entitlements"] as? [String: Any] ?? [:]
    }()

    // Signing services may rename the app group, so the profile's groups are tried as well.
    private static let folders: [URL] = {
        let configured = Bundle.main.object(forInfoDictionaryKey: "SetlogGroup") as? String
        let signed = entitlements["com.apple.security.application-groups"] as? [String] ?? []
        return Set(signed + [configured].compactMap { $0 }).sorted().compactMap {
            FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: $0)
        }
    }()
    static var hasGroup: Bool { !folders.isEmpty }

    private static func item(_ name: String) -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: "setlog.widget",
         kSecAttrAccount as String: name]
    }

    static func write(_ text: String, to name: String) {
        let data = Data(text.utf8)
        for folder in folders {
            try? data.write(to: folder.appendingPathComponent(name),
                            options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
        }
        SecItemDelete(item(name) as CFDictionary)
        var entry = item(name)
        entry[kSecValueData as String] = data
        entry[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly
        SecItemAdd(entry as CFDictionary, nil)
        let groups = entitlements["keychain-access-groups"] as? [String] ?? []
        for group in groups where !group.hasPrefix("com.apple.") {
            entry[kSecAttrAccessGroup as String] = group
            SecItemAdd(entry as CFDictionary, nil)
        }
    }

    static func read(_ name: String) -> [String] {
        let files = folders.compactMap {
            try? String(contentsOf: $0.appendingPathComponent(name), encoding: .utf8)
        }
        var query = item(name)
        query[kSecReturnData as String] = true
        query[kSecMatchLimit as String] = kSecMatchLimitAll
        var result: CFTypeRef?
        guard SecItemCopyMatching(query as CFDictionary, &result) == errSecSuccess else { return files }
        return files + (result as? [Data] ?? []).compactMap { String(data: $0, encoding: .utf8) }
    }

    static func snapshot(fallback: String? = nil) -> MonthSnapshot? {
        MonthSnapshot.newest(read(month) + [fallback].compactMap { $0 })
    }
}
