from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e:errors.append(str(e)))
page.set_default_timeout(2000)
page.clock.install(time='2026-12-26T14:00:00')
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
ev("""()=>{
 window.pass=(name,n,effort='',ago=1,g)=>{const t=Date.now()-ago*hour;return {day:keyDay(t),name:'Pass',start:t,end:t,note:'',effort,ex:[{name,groups:g||infer(name),sets:Array.from({length:n},()=>({kg:'20',reps:'8',ok:true}))}]}};
 window.h=(...l)=>muscleStats(Date.now(),l);
}""")
back=ev("(()=>{const s=h(pass('45° Back Extension',3));return [s.low.hours,s.gl.hours,s.ham.hours]})()")
print('45° Back Extension 3 set: ländrygg, säte, baksida lår =',back)
assert back[0]>25 and back[2]<=12 and back[2]<back[1]<back[0]
assert ev("h(pass('Lying Leg Curl',6)).ham.hours")==72
assert ev("h(pass('Lying Leg Curl',12,'Tungt')).ham.hours")==72
assert ev("h(pass('Lying Leg Curl',2)).ham.hours<h(pass('Lying Leg Curl',4)).ham.hours")
assert ev("h(pass('Lying Leg Curl',3,'Lätt')).ham.hours<h(pass('Lying Leg Curl',3)).ham.hours && h(pass('Lying Leg Curl',3)).ham.hours<h(pass('Lying Leg Curl',3,'Tungt')).ham.hours")
assert ev("(()=>{const s=h(pass('45° Back Extension',3,'',1),pass('Lying Leg Curl',6,'',20)).ham;return s.hours===72 && Math.abs(s.until-Date.now()-52*hour)<5000 && Math.abs(s.last-Date.now()+hour)<5000})()")
assert ev("h(pass('UwU Curl',6,'',1,['fo'])).fo.hours")==48
assert ev("infer('45° Back Extension').join()")=='low,gl,ham'
assert ev("Object.values(shares('Deadlift')).length===0 && shares('Deadlift').get('low')===1")
ev("db.plan.forEach((d,i)=>{if(d)logToday(i)})")
assert ev("db.log[0].ex.every(e=>e.n>0)")
ev("db.log=[pass('45° Back Extension',3)];mapMode='rest';go('atlas')")
page.locator('.parts .item',has_text='Baksida lår').click()
assert 'motsvarar 0,6 hela set' in page.locator('dialog').inner_text()
page.screenshot(path='/tmp/rest.png')
for d in ['Push','Pull','Legs']:
 print(d,ev("n=>{const p=db.plan.find(d=>d?.name===n),t=Date.now();const s=muscleStats(t,[{day:nowKey(),name:n,start:t,end:t,ex:p.ex.map(e=>({name:e.name,groups:groups(e),n:e.n,sets:[]}))}]);return Object.values(s).filter(x=>x.last).map(x=>labels[x.g]+' '+x.hours).join(', ')}",d))
assert not errors,errors
print('Rest follows training load')
b.close()
