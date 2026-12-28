# Setlog

Setlog är en träningslogg för iPhone med schema, övningsguide, muskelkarta, PR-troféer och en widget för hemskärmen. Allt sparas i telefonen. Appen har inget konto och ingen server.

<p>
<img src="docs/idag.png" width="240" alt="Startsidan med dagens pass">
<img src="docs/pass.png" width="240" alt="Ett pågående pass med set, reps och vikt">
<img src="docs/ovning.png" width="240" alt="Övningsguiden med muskler och beskrivning">
<img src="docs/utveckling.png" width="240" alt="Utveckling för hela kroppen">
<img src="docs/muskler.png" width="240" alt="Muskelkartan med vila per muskel">
</p>

**[Ladda ner senaste Setlog (.ipa)](https://github.com/Setlogs/Setlog-app/releases/latest)**

## Installera

Du behöver en iPhone med iOS 17 eller senare. Setlog finns inte i App Store. IPA-filen måste därför signeras för din telefon med en signeringstjänst eller ett eget Apple-konto.

1. Ladda ner IPA-filen från [senaste versionen](https://github.com/Setlogs/Setlog-app/releases/latest). Om din signeringstjänst kan hämta appar via länk håller du in filen där och kopierar länken. Filnamnet har versionsnumret, så länken är ny för varje uppdatering.
2. Signera filen. **Behåll apptillägg (PlugIns)**, annars försvinner widgeten.
3. Installera appen. Om iPhone säger att utvecklaren inte är betrodd går du till Inställningar → Allmänt → VPN och enhetshantering och godkänner den.
4. Öppna Setlog en gång innan du lägger till widgeten.

### Uppdatera utan att förlora dina pass

1. Gå till Inställningar i Setlog och tryck på **Spara säkerhetskopia**.
2. Signera den nya versionen med samma konto och app-ID som förut.
3. Installera ovanpå den gamla appen. Ta inte bort den först, för då raderas dina pass.

Hamnade den nya versionen som en separat app? Öppna den och välj **Läs in säkerhetskopia**.

### Lägg till widgeten

Håll in hemskärmen, lägg till en widget och välj **Setlog**. Den visar månadens pass med veckonummer, veckostreaken (till exempel V.7 för sju veckor) och antalet PR.

Under Inställningar → Hemskärm i appen står det om widgeten har hämtat dina senaste pass. Om signeringen hindrar appen och widgeten från att dela data finns reserven **Setlog med kod**: kopiera koden i appen, håll in widgeten, välj Redigera widget och klistra in den. Koden måste kopieras på nytt efter varje pass.

## Så använder du appen

| Flik | Vad du gör där |
|---|---|
| **Hem** | Startar dagens pass, byter pass eller loggar passet med ett tryck under *Vad körde du idag?* |
| **Schema** | Har två delar. *Vecka* visar veckan och dina mallar: tryck på en dag för att ändra set, ordning och övningar direkt, utan att spara. *Kalender* visar månaden, planerade dagar och alla pass. Här lägger du också in gamla pass. Under *Mer* kan du importera, redigera som text och dela. |
| **Kropp** | Visar muskelgubben på tre sätt: *Nivå*, *Vila* och *Utveckling*. Tryck på en muskel för detaljer. |

**Under ett pass** fyller du i kg och reps och bockar av varje set. Då startar vilotimern. Tryck på *Redigera* för att flytta, byta eller ändra övningar. Ett pass som du glömt att avsluta får sluttiden från det sista avbockade setet.

**Övningsguiden** förklarar 125 övningar i text och visar på muskelgubben vilka muskler de tränar. Rött är huvudmuskeln, orange jobbar mycket och gult hjälper till. Tryck på ett övningsnamn under ett pass för att öppna den.

**Utseendet** är ljust eller mörkt och väljs under Inställningar. Widgeten följer valet.

**Daglig notis** kommer klockan 12:00 och berättar vilka muskler som är utvilade och när resten är klara. Tiden ändras under Inställningar, där du också kan stänga av den. Notiserna planeras 30 dagar framåt varje gång du öppnar appen.

**Schema som text** skrivs med en rad per pass:

```
Måndag - Push: Bench Press 3x8, Lateral Raise 3x10-12
Tisdag - Pull: Lat Pulldown 3x10, Hammer Curl 2x8-12
Onsdag: Vila
```

## Så räknar appen

- **PR:** Du får en trofé när din högsta vikt i en övning slår alla tidigare pass. Första passet med vikt är startvärdet, och varje övning ger högst en trofé per pass.
- **Veckostreak:** Räknar veckor i rad, måndag till söndag, med minst ett pass. En pågående vecka bryter inte streaken.
- **XP:** Varje set ger reps × (1 + kg ÷ 10) till alla muskler som övningen tränar. XP visar loggad träning, inte muskeltillväxt.
- **Styrka under Utveckling:** Uppskattas från ditt bästa set som vikt × (1 + reps ÷ 30), med högst 30 reps. Procenten jämför med styrkan när den valda tiden börjar: 14 dagar, 12 veckor eller 12 månader. Övningar där muskeln bara hjälper till räknas mindre.
- **Vila:** Beror på antalet set, hur mycket muskeln hjälper till och hur passet kändes. Tiderna är uppskattningar, inte medicinska råd. [Läs hur vilan räknas och vilka studier som ligger bakom](docs/vila.md).

Gamla, ändrade och raderade pass räknas alltid om.

## Dina data

Pass, vikter och anteckningar ligger bara i telefonen. Appen skickar ingenting vidare. Länkarna till studier öppnas i webbläsaren först när du trycker på dem.

- **Säkerhetskopia** (`.json`) innehåller allt och kan läsas in igen. Filen är inte krypterad.
- **Exportera txt** (`.txt`) visar varje pass för sig med datum, övningar och set. Äldsta veckan kommer först, passen står i schemats ordning och vilodagar står som Rest. Den kan inte läsas in i Setlog.

## Vanliga problem

| Problem | Lösning |
|---|---|
| Widgeten finns inte i listan | Öppna Setlog en gång. Finns den ändå inte togs PlugIns bort vid signeringen. Signera om. |
| Widgeten visar gamla pass | Öppna Setlog. Hjälper inte det tar du bort widgeten och lägger till den igen. |
| Appen går inte att öppna | Signeringen har troligen gått ut. Signera om och installera ovanpå. |
| ”Sparad data gick inte att läsa” | Läs in din senaste säkerhetskopia under Inställningar. |

## För utvecklare

Hela gränssnittet ligger i `App/index.html` och visas av en liten Swift-app. Widgeten är skriven i SwiftUI.

| Mapp | Innehåll |
|---|---|
| `App/` | Appen och Swift-koden runt den |
| `Widget/` | Hemskärmswidgeten |
| `Shared/` | Kalenderlogik och delning mellan app och widget |
| `Tests/` | Webbtester och kalendertest |
| `Tools/` | Byggskript och skript som skapar Xcode-projektet |

**Bygg:** GitHub Actions bygger varje PR mot `main`. När något mergas till `main` läggs en ny IPA ut under Releases. På en Mac med Xcode 16 eller senare kör du `bash Tools/build.sh`. Sätt `SETLOG_ID` och `SETLOG_GROUP` om du använder egna ID:n. Kör `python3 Tools/project.py` om du lägger till filer. Höj numret i `VERSION` vid varje uppdatering och kör samma skript.

**Muskelgubben** kommer från [js-rich-body-highlighter](https://github.com/crmapache/js-rich-body-highlighter) (MIT). Setlog färgar en form per muskelgrupp, och ovanpå ligger bilden som ett genomskinligt lager med skuggor och fibrer. Insida lår och utsida höft är Setlogs egna former. Den fungerar utan nät i både ljust och mörkt läge. De tre catboyarna, Midnatt, Snö och Godis, är byggda av fria CC0-modeller från VRoid Studio (HairSample_Male, HairSample_Female, Sakurada Fumiriya och Vita). De har fått egna poser, kläder och färger, och samma muskelteckning ligger på deras kroppar. Du byter mellan dem och den klassiska i inställningarna.

**Testa:** Webbtesterna behöver Python, Playwright och WebKit.

```
pip install playwright
playwright install webkit
for test in Tests/*.py; do python3 "$test"; done
```
