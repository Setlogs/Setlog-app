"""The export is plain text: one block per workout in the order of the schedule, one line per set."""
from pathlib import Path
from playwright.sync_api import sync_playwright
want='''Push A
Monday, Dec 21, 2026 at 5:10 PM

Bench Press
Set 1: 60 kg x 8
Set 2: 62.5 kg x 6

Lateral Raise
Set 1: 10 kg x 14

Note: Bra pass

Pull A
Tuesday, Dec 22, 2026

Pull-Up
Set 1: 9 reps

Legs A
Wednesday, Dec 23, 2026 at 11:20 AM

Squat

Rest
Sunday, Dec 27, 2026
'''
with sync_playwright() as p:
    page=p.webkit.launch().new_page(locale='sv-SE');page.set_default_timeout(8000)
    page.goto(Path('App/index.html').resolve().as_uri())
    page.evaluate("""()=>{const at=(d,h)=>new Date(d+'T'+h).getTime(),set=(kg,reps)=>({kg,reps,ok:true});db.log=[
     {day:'2026-12-23',name:'Legs A',start:at('2026-12-23','11:20'),end:at('2026-12-23','12:30'),quick:true,note:'',ex:[{name:'Squat',sets:[]}]},
     {day:'2026-12-22',name:'Pull A',start:at('2026-12-22','12:00'),end:at('2026-12-22','12:00'),past:true,note:'',ex:[{name:'Pull-Up',sets:[set('','9')]}]},
     {day:'2026-12-21',name:'Push A',start:at('2026-12-21','17:10'),end:at('2026-12-21','18:10'),note:'Bra pass',ex:[{name:'Bench Press',sets:[set('60','8'),set('62.5','6')]},{name:'Lateral Raise',sets:[set('10','14')]}]}];
     window.shareFile=(n,t)=>{window.out=[n,t]};exportLog()}""")
    name,text=page.evaluate('out');print(text)
    assert name.endswith('.txt') and text==want
    # Logged in the wrong order, and all on one day in the second week
    text=page.evaluate('''()=>{const l=(day,name,h)=>({day,name,start:atNoon(day)+h,end:atNoon(day)+h,past:true,note:'',ex:[]});
      db.log=[l('2026-12-07','Pull A',0),l('2026-12-08','Push A',0),l('2026-12-09','Push B',0),l('2026-12-10','Legs A',0),l('2026-12-11','Legs B',0),l('2026-12-12','Pull B',0),
        ...['Legs','Pull','Push','Yoga'].map((n,i)=>l('2026-12-14',n,i))];return logText()}''')
    heads=[b.split('\n')[0] for b in text.split('\n\n')];print(heads)
    assert heads==['Push A','Pull A','Legs A','Push B','Pull B','Legs B','Rest','Push','Yoga','Pull','Legs','Rest'],heads
    assert 'Rest\nSunday, Dec 13, 2026' in text
