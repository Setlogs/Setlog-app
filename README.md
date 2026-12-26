# Setlog 3.0 · WidgetKit

Detta är källkod för iOS 17 eller senare. Setlog och kalenderwidgeten byggs tillsammans. Ingen extra widgetapp krävs. Projektet innehåller en Swift-värd för den tidigare lokala träningsloggen, en SwiftUI-widget och ett arbetsflöde för GitHub Actions.

## Bygg på Bazzite

Kör `bash Tools/bazzite.sh` från den uppackade projektmappen. Du behöver Git och GitHub CLI (gh). Skriptet använder GitHubs egen inloggning och frågar innan det skapar ett nytt privat repo och skickar källfilerna. GitHub Actions måste vara tillåtet och ha tillgängliga macOS-minuter. Om GitHub nekar ändring av arbetsflödet, kontrollera behörigheten för workflow med `gh auth status`. Lämna aldrig ut inloggningsuppgifter eller signeringscertifikat i chatten. Byggfilen laddas ner till aktuell mapp. Inga träningsloggar från telefonen ingår.

Om du redan använder ett privat GitHub-repo, lägg projektets innehåll inklusive .github/workflows/ios.yml i roten på grenen main. Pusha till main eller välj Actions → Build Setlog → Run workflow. Hämta Setlog-iPhone under Artifacts och packa upp zip-filen.

På en Mac med Xcode 16 eller senare kör du `bash Tools/build.sh`. Resultatet blir build/Setlog-3.0.ipa. Tools/project.py återskapar det inkluderade Xcode-projektet om du ändrar projektstrukturen.

## Installation och signering

Byggskriptet ger appen och tillägget en lokal ad hoc-signatur för omsignering. Det ger ingen signeringsprofil för din iPhone. Vid omsignering måste huvudappen och PlugIns/SetlogWidget.appex båda finnas kvar och signeras korrekt. Automatisk delning kräver att samma appgrupp är godkänd i båda profilerna. Det är inte verifierat vilka inställningar Signulous bevarar.

För egen Apple-signering kan du öppna Setlog.xcodeproj och välja team för båda målen. Sätt SETLOG_ID och SETLOG_GROUP till dina registrerade värden i projektets Build Settings. Standard är se.setlog.diary och group.se.setlog.diary. Kontrollera App Groups under Signing & Capabilities för båda målen. Vid användning av byggskriptet kan samma värden sättas med miljövariabler.

Behåll tidigare app-ID och signeringsteam vid en uppdatering om möjligt. Exportera din befintliga historik och ditt schema innan du uppdaterar. Radera inte den gamla appen först. Omsignering med annan identitet kan ge en separat installation. CSV är en läsbar kopia, ingen automatisk återställning.

## Lägg till widgeten

1. Öppna den installerade appen en gång. Öppna sedan iPhones widgetmeny och välj Setlog i liten, mellan eller stor storlek.
2. Lämna Kalenderkod tom vid fungerande delning. När du lägger till eller tar bort ett pass uppdateras den delade datan. iOS bestämmer när widgeten ritas om.
3. Om widgeten visar ”Öppna Setlog”, gå till Inställningar → Hemskärm → Reservkod i Setlog. Kopiera koden, håll in widgeten, välj Redigera widget och klistra in koden. Den manuella koden är en ögonblicksbild. Kopiera en ny efter ändringar eller vid ny månad. Koden innehåller bara kalenderprickar och veckosammanställning. Den är inte krypterad. Om tillägget helt har tagits bort vid signeringen kan ingen kod återställa det.

## Funktioner och integritet

Tryck på Byt pass för att frångå dagens förslag, Fritt pass för att välja övningar eller Idag körde jag … för att logga i efterhand. Din tidigare PPL och textimport finns kvar. Muskelkartan visar uppskattade muskelgrupper och kan ändras per övning.

Kalendern visar enbart aktuell månad med måndag i vänstra kolumnen. Ljusgrönt är en dag med minst ett sparat pass. Alla andra dagar är grågröna. Ingen vilologg krävs. Veckor räknas måndag–söndag. Pågående vecka utan pass bryter inte följden förrän veckan har tagit slut. Lågans storlek och färg styrs av veckor. Historiken, vikterna och anteckningarna lagras i själva appen. Widgeten får månadens bitmönster och uppgifter för veckoräkningen.

## Tester

- `swiftc -parse-as-library Shared/Month.swift Tests/MonthTests.swift -o /tmp/setlog-check && /tmp/setlog-check`
- Med Python, Playwright och WebKit installerade, kör `python3 Tests/test.py` samt `python3 Tests/flows.py`.
- Byggskriptet kör även kalenderproven på macOS, verifierar appens tillägg, plattform, appgruppsinställning, binärformat, paketering och lokala signaturer. De kontrollerna ersätter inte en fysisk installation.

