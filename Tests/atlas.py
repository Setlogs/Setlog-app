from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e: (print('ERROR',e),errors.append(str(e))))
page.set_default_timeout(2000)
page.clock.install(time='2026-12-26T14:00:00')
page.goto(Path("App/index.html").resolve().as_uri())
ev=page.evaluate
ev("""()=>{
  for(let i=0;i<24;i++){
   let start=Date.now()-i*7*86400000-3600000;
   const ex=Object.keys(labels).filter((k,j)=>i<([16,6,3,10,1,6,10,3,1,3,6,3,1,1,1][j])).map(k=>({name:'Test',groups:[k],sets:[{kg:'10',reps:'7',ok:true}]}))
   db.log.push({day:keyDay(start),name:'Push A',start,end:start,ex,effort:'Lagom'})
  }
  db.log[0].ex=db.log[0].ex.slice(0,5)
  db.log[1].end=Date.now()-28*3600000
  db.log[1].ex=db.log[1].ex.filter(e=>['abs','lat','tr'].includes(e.groups[0]))
  db.log[1].day=keyDay(db.log[1].end)
  pick(0)
}""")
def click(t):page.get_by_text(t,exact=True).first.click()
page.screenshot(path='/tmp/atlas-home.png')
click('Muskler')
page.screenshot(path='/tmp/atlas.png')
assert ev("new Set([...document.querySelectorAll('[data-area]')].map(e=>e.dataset.area)).size")==15
page.locator('[data-area=ch]').first.click()
assert page.locator('#sheetTitle').inner_text()=='Bröst'
page.screenshot(path='/tmp/atlas-part.png')
page.get_by_role('button',name='Stäng').click()
click('Vila')
page.screenshot(path='/tmp/atlas-rest.png')
assert ev("muscleStats().ch.break[0]")==1
assert ev("muscleStats().abs.break[0]")==2
assert ev("muscleStats().ham.break[0]")==3
assert '71 h' in page.locator('.readout b').inner_text()
assert ev("Object.keys(labels).every(k=>[48,60,72].includes(muscleHours[k]))")
click('Så räknas vilan')
assert page.locator('dialog button').count()==1
page.get_by_role('button',name='Stäng').click()
page.locator('[data-area=ch]').first.click()
assert 'Ditt snitt mellan pass' in page.locator('dialog').inner_text()
click('Vad säger forskningen?')
page.screenshot(path='/tmp/atlas-time.png')
assert '28029681' in page.locator('dialog a').get_attribute('href')
assert ev("Object.keys(labels).every(k=>evidence[k][1].startsWith('https://') && evidence[k][0].length>50)")
assert ev("Object.isFrozen(muscleHours)")
assert ev("muscleStats().ch.hours===72 && muscleStats().abs.hours===48 && muscleStats().q.hours===60")
assert ev("muscleStats().ch.until===db.log[0].end+72*hour")
assert ev("muscleStats().abs.until===db.log[1].end+48*hour")
page.get_by_role('button',name='Stäng').click()
assert ev('''()=>{
 const start=Date.now()-hour*160;
 const logs=[0,48,120].map(t=>({name:'Test',start:start+t*hour,end:start+(t+1)*hour,ex:[{groups:['bi'],name:'Test',sets:[]}]}));
 logs.push({name:'Simning',start:Date.now(),ex:[],regions:['bi'],quick:true});
 const s=muscleStats(Date.now(),logs).bi;
 return averageGap(s.history).hours===59 && s.last===start+121*hour && s.break[0]===2
}''')
assert ev("muscleStats(db.log[0].end+muscleHours.ch*hour).ch.break[0]")==3
assert ev("muscleStats(db.log[0].end+(muscleHours.ch-24)*hour).ch.break[0]")==2
assert ev("muscleStats(db.log[0].end+(muscleHours.ch-24)*hour-1).ch.break[0]")==1
for w in [320,375,430]:
 page.set_viewport_size(dict(width=w,height=760))
 for v in ['home','atlas','plan','settings','history','chart']:
  ev('go("'+v+'")')
  assert ev('document.documentElement.scrollWidth<=innerWidth'),v
ev("db.log=[];go('atlas')")
assert ev("muscleStats().abs.break[0]")==0
assert ev("muscleStats().abs.tier[0]")==0
assert ev("flame(0).includes('#959a9c')")
ev("go('home')")
click('Idag körde jag …')
page.locator('dialog .item').first.click()
click('Lagom')
click('Spara pass')
assert ev("db.log[0].effort==='Lagom'")
assert ev("muscleStats().ch.tier[1]")== 'Bronze'
assert ev("muscleStats().ch.sets")==0
assert ev("muscleStats().ch.weeks.size")==1
ev("db.log.push(db.log[0])")
assert ev("muscleStats().ch.weeks.size")==1
assert not errors,errors
print('Muscle areas, time estimates, rank, modal, effort, navigation, responsive layouts passed')
b.close()
