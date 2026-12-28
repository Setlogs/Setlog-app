"""The CSV has one block per day, one row per exercise and one column per set."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    page=p.webkit.launch().new_page(locale='sv-SE');page.set_default_timeout(8000)
    page.goto(Path('App/index.html').resolve().as_uri())
    page.evaluate("""()=>{const at=(d,h)=>new Date(d+'T'+h).getTime(),set=(kg,reps)=>({kg,reps,ok:true});db.log=[
     {day:'2026-12-23',name:'Snabb',start:at('2026-12-23','12:00'),end:at('2026-12-23','12:30'),minutes:30,quick:true,note:'',ex:[]},
     {day:'2026-12-22',name:'Pull',start:at('2026-12-22','18:00'),end:at('2026-12-22','19:00'),note:'',ex:[{name:'Pull-Up',sets:[set('','9')]}]},
     {day:'2026-12-21',name:'Push',start:at('2026-12-21','18:00'),end:at('2026-12-21','19:00'),note:'Bra "pass"',ex:[{name:'Bench Press',sets:[set('60','8'),set('62.5','6')]},{name:'=Dips',sets:[set('10','8')]}]}];
     window.shareFile=(n,t)=>{window.out=[n,t]};exportLog()}""")
    name,text=page.evaluate('out');rows=[r.split(';') for r in text.lstrip('\ufeff').split('\n')]
    print(text)
    assert name.endswith('.csv')
    assert rows[0]==['"Datum"','"Dag"','"Pass"','"Övning"','"Set 1"','"Set 2"','"Volym kg"','"Anteckning"']
    assert rows[1]==['"2026-12-21"','"måndag"','"Push"','"Bench Press"','"60 kg × 8"','"62,5 kg × 6"','"855"','"Bra ""pass"""']
    assert rows[2][3]=='"\'=Dips"' and rows[2][-1]=='""'
    assert rows[3]==[''] and rows[4][0]=='"2026-12-22"' and rows[4][4]=='"9 reps"'
    assert rows[5]==[''] and rows[6][0]=='"2026-12-23"' and rows[6][-1]=='"30 min"' and len(rows)==7
