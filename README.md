# Setlog 3.2 · WidgetKit

Detta är källkod för iOS 17 eller senare. Setlog och kalenderwidgeten byggs tillsammans. Ingen extra widgetapp krävs. Projektet innehåller en Swift-värd för den tidigare lokala träningsloggen, en SwiftUI-widget och ett arbetsflöde för GitHub Actions.

## Bygg på Bazzite

Kör `bash Tools/bazzite.sh` från den uppackade projektmappen. Du behöver Git och GitHub CLI (gh). Skriptet använder GitHubs egen inloggning och frågar innan det skapar ett nytt privat repo och skickar källfilerna. GitHub Actions måste vara tillåtet och ha tillgängliga macOS-minuter. Om GitHub nekar ändring av arbetsflödet, kontrollera behörigheten för workflow med `gh auth status`. Lämna aldrig ut inloggningsuppgifter eller signeringscertifikat i chatten. Byggfilen laddas ner till aktuell mapp. Inga träningsloggar från telefonen ingår.

Om du redan använder ett privat GitHub-repo, lägg projektets innehåll inklusive .github/workflows/ios.yml i roten på grenen main. Pusha till main eller välj Actions → Build Setlog → Run workflow. Hämta Setlog-iPhone under Artifacts och packa upp zip-filen. Byggen från grenen setlog-widget läggs också ut som en IPA-fil under Releases → Setlog för iPhone.

På en Mac med Xcode 16 eller senare kör du `bash Tools/build.sh`. Resultatet blir build/Setlog-3.2.ipa. Tools/project.py återskapar det inkluderade Xcode-projektet om du ändrar projektstrukturen.

## Installation och signering

Byggskriptet ger appen och tillägget en lokal ad hoc-signatur för omsignering. Det ger ingen signeringsprofil för din iPhone. Vid omsignering måste huvudappen och PlugIns/SetlogWidget.appex båda finnas kvar och signeras korrekt. Automatisk delning kräver att appen och tillägget har en gemensam appgrupp eller nyckelringsgrupp. Det är inte verifierat vilka inställningar Signulous bevarar.

För egen Apple-signering kan du öppna Setlog.xcodeproj och välja team för båda målen. Sätt SETLOG_ID och SETLOG_GROUP till dina registrerade värden i projektets Build Settings. Standard är se.setlog.diary och group.se.setlog.diary. Kontrollera App Groups under Signing & Capabilities för båda målen. Vid användning av byggskriptet kan samma värden sättas med miljövariabler.

Behåll tidigare app-ID och signeringsteam vid en uppdatering om möjligt. Exportera din befintliga historik och ditt schema innan du uppdaterar. Radera inte den gamla appen först. Omsignering med annan identitet kan ge en separat installation. CSV är en läsbar kopia, ingen automatisk återställning.

## Lägg till widgeten

1. Öppna appen en gång. Ta bort widgetar från äldre versioner och lägg till **Setlog** i liten, mellan eller stor storlek.
2. Under Inställningar → Hemskärm står det om widgeten har hämtat dina senaste pass. Appen provar appgruppen i byggets inställningar, grupperna i signeringsprofilen och nyckelringen. Minst en av dem måste vara gemensam för appen och tillägget efter signeringen.
3. Om appen inte når widgeten lägger du till **Setlog med kod**, kopierar reservkoden i Inställningar → Hemskärm, håller in widgeten, väljer Redigera widget och klistrar in den. Koden är en ögonblicksbild, så kopiera en ny efter varje pass. Den är inte krypterad och innehåller bara kalenderprickar och veckosammanställning. Om tillägget togs bort vid signeringen hjälper ingen kod.

## Funktioner och integritet

Under **Vad körde du idag?** på startsidan loggar du dagens pass med ett tryck. Tryck på Ångra om det blev fel. Välj **Annat** för andra träningsformer eller för att ange tid och känsla. Under **Kalender → Lägg in gammalt pass** väljer du datum och fyller i övning, set, reps och vikt. Sparade pass kan rättas med **Redigera pass**. **Byt pass** frångår dagens förslag och innehåller även Fritt pass. Import, textredigering och delning av schemat finns under **Schema → Mer**. Muskelkartan visar uppskattade muskelgrupper och kan ändras per övning.

Båda kartorna finns under **Muskler**. De visar alla 15 muskelgrupper oavsett vilket pass du valt. Varje sparat set ger varje markerad muskelgrupp reps × (1 + kg / 10) XP. Tre set med 8 reps och 20 kg ger 72 XP. Utan angiven vikt räknas en poäng per rep. Seten summeras över hela loggen innan poängen avrundas nedåt till ett heltal. Snabbloggar utan set påverkar kalendern och kan påverka vilan, men ger ingen XP. Spelnivån beskriver loggad träningsvolym och mäter inte muskeltillväxt.

Vila visar tiden per muskelgrupp. På startsidan visas återstående tid för den muskel som har längst tid kvar i det valda passet.

Övningar kan bara flyttas och bytas efter att du tryckt på **Redigera**. Dra i de sex prickarna eller tryck på dem och välj plats. Veckodagar och mallar flyttas på samma sätt under Schema. **Byt** visar alternativ för samma primära muskelgrupp. Under pågående pass ligger ifyllda set kvar på den gamla övningen och tomma set går till den nya. Ändringar i ett pågående pass påverkar bara det passet. Ändringar i ett sparat pass gäller när du trycker på Spara.

Vilan beror på hur mycket muskeln har tränats. Den primära muskeln i en övning får hela set och hjälpande muskler en andel, till exempel 20 % för baksida lår i 45° Back Extension. Lätt pass räknas som 0,75, lagom som 1 och tungt som 1,25. Vid sex hela set eller mer gäller full vila, annars full vila × (set ÷ 6)^0,8. Den längsta kvarvarande vilan gäller, så ett lätt pass förkortar inte vilan från ett hårt. Snabbloggar räknar med antalet planerade set, eller tre om det saknas. Andelarna och formeln är Setlogs egna uppskattningar.

De fulla vilotiderna 48, 60 och 72 timmar är appens planeringsvärden. [ACSM:s vägledning för unga](https://acsm.org/wp-content/uploads/2025/02/NYSHSI-Youth-Resistance-Training-PDF.pdf#page=2) ger ett allmänt intervall. [Översikten om återhämtning mellan styrkepass](https://pubmed.ncbi.nlm.nih.gov/38689583/) beskriver hur träningsvolym och val av övningar kan påverka tiden. Fördelningen per muskel är en uppskattning. Under en muskel visas också ditt eget genomsnitt från slutet av ett styrkepass till början av nästa med samma muskel. Pass utan känd start- och sluttid utelämnas från snittet.

Kalendern visar enbart aktuell månad med måndag i vänstra kolumnen. Ljusgrönt är en dag med minst ett sparat pass. Alla andra dagar är grågröna. Ingen vilologg krävs. Veckor räknas måndag–söndag. Pågående vecka utan pass bryter inte följden förrän veckan har tagit slut. Lågans storlek och färg styrs av veckor. Historiken, vikterna och anteckningarna lagras i själva appen. Widgeten får månadens bitmönster, uppgifter för veckoräkningen och antalet PR.

Ett PR räknas när den högsta vikten i en övning är högre än i alla tidigare pass med samma övning. Första passet med vikt är utgångsläget. Varje övning kan ge högst ett PR per pass. Antalet räknas fram ur loggen, så gamla, ändrade och raderade pass räknas om.

## Underlag per muskelgrupp

Timmarna är avrundade planeringsvärden som Setlog använder, inte genomsnitt från studierna. 60 timmar är mitten av det allmänna intervallet. Flera av studierna gäller vuxna och ovanligt krävande träningspass. En enskild mätning av muskelstyrka, ömhet eller svullnad kan inte avgöra när du är återhämtad. Tabellen visar full vila efter hård träning.

| Muskelgrupp | Setlog | Vad forskarna undersökte |
|---|---|---|
| Bröst | 72 h | Efter åtta set bänkpress till utmattning var bröstmusklernas maximala kraft fortfarande nedsatt vid 72 timmar. Ett vanligt pass kan ge ett annat resultat. [Studie](https://pubmed.ncbi.nlm.nih.gov/28029681/) |
| Axlar | 60 h | En studie av styrkelyftare följde tryckömhet i främre delen av axeln i 48 timmar. Den säger mindre om sidan och baksidan av axeln. [Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC8152222/) |
| Biceps | 60 h | Efter preacher curls var styrkan fortfarande nedsatt efter 24 timmar. Efter rodd var den tillbaka på utgångsnivån vid samma mätning. [Studie](https://pubmed.ncbi.nlm.nih.gov/25807025/) |
| Triceps | 60 h | Efter ett tungt bänkpass var triceps arbetskapacitet lägre vid 48 timmar, trots att maximal kraft kom tillbaka tidigare. Studien visade ingen säker skillnad i återhämtning mellan bröst och triceps. [Studie](https://pubmed.ncbi.nlm.nih.gov/28029681/) |
| Underarmar | 48 h | Efter bromsande handledsövningar var styrkan lägre vid 24 timmar. Vissa uppgifter kändes fortfarande jobbigare efter 48 timmar. [Studie](https://pubmed.ncbi.nlm.nih.gov/20145740/) |
| Mage | 48 h | I en studie av nio muskelgrupper gav samma bromsande träning mindre påverkan andra gången. Studien ger ingen exakt vilotid för vanliga crunches. [Studie](https://pubmed.ncbi.nlm.nih.gov/30663816/) |
| Övre rygg | 60 h | Olika delar av övre kappmuskeln reagerade olika efter bromsande träning. Forskarna mätte bland annat stelhet efter 24 timmar, vilket inte visar när all styrka är tillbaka. [Studie](https://pubmed.ncbi.nlm.nih.gov/29395631/) |
| Lats | 60 h | Efter träning med svänghjul var breda ryggmuskeln ömmare både efter 24 och 48 timmar. Ömhet och nedsatt styrka är olika mått. [Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC13343284/) |
| Ländrygg | 60 h | Efter ryggövningar som gav träningsvärk var ryggsträckarnas styrka lägre vid mätningen 24–36 timmar senare. [Studie](https://pubmed.ncbi.nlm.nih.gov/30859320/) |
| Säte | 72 h | En studie mätte hur stora sätesmuskeln arbetade under knäböj dagen efter ett benpass. Den fastställde ingen sluttid för återhämtning. Setlog använder ett längre riktmärke för tunga flerledsövningar. [Studie](https://pubmed.ncbi.nlm.nih.gov/31156751/) |
| Framsida lår | 60 h | I ett försök var maximal kraft tillbaka efter 24 timmar för benspark och 48 timmar för benpress. Svullnaden i en del av muskeln varade längre. [Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC10286608/) |
| Baksida lår | 72 h | Efter en krävande kombination av hopp och lårcurl var styrkan som mest påverkad efter 24–48 timmar. Vissa mått tog mer än tre dygn att återställa. [Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC3772585/) |
| Insida lår | 48 h | I en studie av unga fotbollsspelare var styrkan i ett test tillbaka efter 24 timmar. Det går inte att direkt överföra resultatet till höftadduktion i maskin. [Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC13215229/) |
| Utsida höft | 48 h | Efter löpintervaller hade en grupp löpare fortfarande nedsatt styrka utåt i höften nästa dag. Studien gällde löpning, så underlaget för höftabduktion i maskin är indirekt. [Studie](https://doi.org/10.3389/fspor.2022.830278) |
| Vader | 60 h | Efter gång baklänges i nedförsbacke var vadmuskelns passiva spänning som högst vid 24 timmar och lägre vid 48 timmar. Det visar inte exakt när du kan göra tåhävningar igen. [Studie](https://pubmed.ncbi.nlm.nih.gov/17468585/) |

## Tester

- `swiftc -parse-as-library Shared/Month.swift Tests/MonthTests.swift -o /tmp/setlog-check && /tmp/setlog-check`
- Med Python, Playwright och WebKit installerade, kör `python3 Tests/test.py`, `python3 Tests/flows.py`, `python3 Tests/atlas.py`, `python3 Tests/reorder.py`, `python3 Tests/past.py`, `python3 Tests/records.py`, `python3 Tests/rest.py` och `python3 Tests/today.py`.
- Byggskriptet kör även kalenderproven på macOS, verifierar appens tillägg, plattform, appgruppsinställning, binärformat, paketering och lokala signaturer. De kontrollerna ersätter inte en fysisk installation.

