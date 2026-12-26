# Setlog

Setlog är en träningslogg för iPhone med schema, animerad övningsguide, muskelkarta, PR-troféer och en widget för hemskärmen. Allt sparas i telefonen. Appen har inget konto och ingen server.

<p>
<img src="docs/idag.png" width="240" alt="Startsidan med dagens pass">
<img src="docs/pass.png" width="240" alt="Ett pågående pass med set, reps och vikt">
<img src="docs/ovning.png" width="240" alt="Animerad figur som visar en övning">
<img src="docs/utveckling.png" width="240" alt="Utveckling för hela kroppen">
<img src="docs/muskler.png" width="240" alt="Muskelkartan med vila per muskel">
</p>

**[Ladda ner senaste Setlog (.ipa)](https://github.com/Setlogs/Setlog-app/releases/latest)**

## Installera

Du behöver en iPhone med iOS 17 eller senare. Setlog finns inte i App Store. IPA-filen måste därför signeras för din telefon med en signeringstjänst eller ett eget Apple-konto.

1. Ladda ner `Setlog-3.2.ipa` från [senaste versionen](https://github.com/Setlogs/Setlog-app/releases/latest), eller kopiera länken om din signeringstjänst kan hämta appar via länk:

   ```
   https://github.com/Setlogs/Setlog-app/releases/download/latest/Setlog-3.2.ipa
   ```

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
| **Idag** | Startar dagens pass, byter pass eller loggar passet med ett tryck under *Vad körde du idag?* |
| **Schema** | Bygger veckan och egna mallar. Under *Mer* kan du importera, redigera som text och dela. Här finns också *Övningsguiden*. |
| **Muskler** | Ser nivå och kvarvarande vila för 15 muskelgrupper. |
| **Kalender** | Ser månaden och alla pass. Här lägger du också in gamla pass. |
| **Utveckling** | Ser hur hela kroppen har blivit starkare per dag, vecka eller månad. Tryck på en muskel för detaljer. |

**Under ett pass** fyller du i kg och reps och bockar av varje set. Då startar vilotimern. Tryck på *Redigera* för att flytta, byta eller ändra övningar. Ett pass som du glömt att avsluta får sluttiden från det sista avbockade setet.

**Övningsguiden** visar hur 125 övningar görs, med en 3D-figur, maskiner, kablar och rörelsens bana. Dra för att vrida på vyn. Rött är huvudmuskeln, orange jobbar mycket och gult hjälper till. Där står också en kort förklaring. Tryck på ett övningsnamn under ett pass för att öppna den.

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
- **Styrka i Utveckling:** Uppskattas från ditt bästa set som vikt × (1 + reps ÷ 30), med högst 30 reps. Procenten jämför med styrkan när den valda tiden börjar: 14 dagar, 12 veckor eller 12 månader. Övningar där muskeln bara hjälper till räknas mindre.
- **Vila:** Beror på antalet set, hur mycket muskeln hjälper till och hur passet kändes. Tiderna är uppskattningar, inte medicinska råd. [Läs hur vilan räknas och vilka studier som ligger bakom](docs/vila.md).

Gamla, ändrade och raderade pass räknas alltid om.

## Dina data

Pass, vikter och anteckningar ligger bara i telefonen. Appen skickar ingenting vidare. Länkarna till studier öppnas i webbläsaren först när du trycker på dem.

- **Säkerhetskopia** (`.json`) innehåller allt och kan läsas in igen. Filen är inte krypterad.
- **CSV** är för Excel och liknande. Den kan inte läsas in i Setlog.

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

**Bygg:** GitHub Actions bygger varje PR mot `main`. När något mergas till `main` läggs en ny IPA ut under Releases. På en Mac med Xcode 16 eller senare kör du `bash Tools/build.sh`. Sätt `SETLOG_ID` och `SETLOG_GROUP` om du använder egna ID:n. Kör `python3 Tools/project.py` om du lägger till filer eller ändrar versionen.

**Kroppen i 3D** bygger på [Human Male Base Mesh with armature](https://www.blendswap.com/blends/view/91879) från Blend Swap (nr 91879, licens CC0). Själva grundformen är skulpterad av Nick Zuccarello. Muskelområdena och hur huden följer skelettet är överförda från appens tidigare kropp, som kom från [MakeHuman](https://github.com/makehumancommunity/makehuman) (CC0). Fibrerna och rörelserna är Setlogs egna.

Skripten i `Tools/body/rig` skapar modellen i en egen arbetsmapp utanför repot. Blender-filen ligger inte i repot. Kör `reduce.py` och `unwrap.py` i Blender och därefter `old.py`, `patches.py`, `hand.py`, `joints.py`, `register.py`, `stage1.py`, `stage2.py` och `../embed.py out/body.json`. `check.py` mäter alla övningar i 17 lägen (krockar, fötter, leder och mjukhet) och `shots.py` gör bildark från tre håll.

**Testa:** Webbtesterna behöver Python, Playwright och WebKit.

```
pip install playwright
playwright install webkit
for test in Tests/*.py; do python3 "$test"; done
```
