from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e:errors.append(str(e)))
page.set_default_timeout(3000)
page.add_init_script("window.posts=[];window.webkit={messageHandlers:{setlog:{postMessage(o){window.posts.push(o)}}}}")
page.clock.install(time='2026-12-26T10:00:00')
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
def click(t):page.get_by_text(t,exact=True).first.click()
ev("""()=>{window.add=(day,name,kg,reps=10,n=3,effort='')=>{const t=atNoon(day);db.log.push({day,name:'P',start:t,end:t,effort,note:'',ex:[{name,groups:infer(name),sets:Array.from({length:n},()=>({kg:String(kg),reps:String(reps),ok:true}))}]});db.log.sort((a,b)=>b.start-a.start);save()}}""")
assert ev("posts.filter(o=>o.notices).at(-1).notices.length")==0
ev("add('2026-11-02','Bench Press',50);add('2026-12-01','Bench Press',55);add('2026-12-22','Bench Press',60);add('2026-12-23','Leg Extension',40,10,6);add('2026-12-25','Leg Extension',36,10,6)")
near=lambda js,v:abs(ev(js)-v)<.01
assert near("progression('week').muscles.ch.values.at(-1).change",20)
assert near("progression('week').muscles.ch.values.at(-4).change",10)
assert near("progression('day').muscles.ch.values.at(-1).change",(60/55-1)*100)
assert near("progression('month').muscles.ch.values.at(-2).change",0)
assert near("progression('day').muscles.q.values.at(-1).change",-10)
assert ev("progression('week').muscles.ch.values.at(-1).sets")==3
assert ev("progression('week').muscles.calf.values.at(-1).change")is None
assert ev("['2026-12-26','2026-12-28','2027-01-03','2027-01-04','2025-12-29','2024-12-30'].map(weekNumber).join()")=='52,53,53,1,1,1'
click('Utveckling')
assert page.locator('#progressLabel').inner_text()=='v.52'
ev("loadFilm()");page.wait_for_function("document.querySelector('canvas.bodymap')?.dataset.done")
def tap(g):
 x,y=ev("g=>{for(let y=.05;y<.98;y+=.012)for(let x=.02;x<.98;x+=.012)if(areaAt(x,y)===g&&areaAt(x+.01,y)===g)return [x,y]}",g)
 page.locator('canvas.bodymap').first.click(position={k:v*page.locator('canvas.bodymap').first.bounding_box()[s] for k,v,s in (('x',x,'width'),('y',y,'height'))})
tap('ch')
text=page.locator('dialog').inner_text()
assert '+20 %' in text and '50 kg × 10 → 60 kg × 10' in text and 'v.52' in page.locator('#chartValue').inner_text()
page.locator('dialog .item',has_text='Bench Press').click()
assert ev("track==='Bench Press' && !document.querySelector('#modal').open")
page.locator('#progressRange').fill('0')
assert page.locator('#progressLabel').inner_text()=='v.41'
page.locator('#progressPlay').click()
page.clock.run_for(9000)
assert page.locator('#progressLabel').inner_text()=='v.52' and ev('progressPlay===null')
for m,label in [('Dagar','26 dec'),('Månader','dec')]:
 click(m)
 assert page.locator('#progressLabel').inner_text()==label
 for w in [320,390]:
  page.set_viewport_size(dict(width=w,height=844))
  assert ev('document.documentElement.scrollWidth<=innerWidth')
page.clock.run_for(2000)
plan=ev("posts.filter(o=>o.notices).at(-1).notices")
assert len(plan)==30
assert ev("t=>new Date(t).toTimeString().slice(0,5)",plan[0]['at'])=='12:00' and ev("t=>keyDay(t)",plan[0]['at'])=='2026-12-26'
assert 'Framsida lår' in plan[0]['body'] and 'Idag i schemat: Legs' in plan[0]['body'] and 'vilar' in plan[0]['title']
assert plan[-1]['title']=='Alla muskler är utvilade'
page.get_by_label('Inställningar').click()
page.get_by_label('Tid för notisen').fill('07:30')
assert ev("db.notice.time==='07:30' && new Date(posts.filter(o=>o.notices).at(-1).notices[0].at).toTimeString().slice(0,5)==='07:30'")
page.locator('#noticeOn').uncheck()
assert ev("posts.filter(o=>o.notices).at(-1).notices.length===0 && !db.notice.on")
page.locator('#noticeOn').check()
ev("setNoticeState('denied')")
click('Öppna iPhones inställningar')
assert ev("posts.at(-1).openSettings")
assert ev("cleanData({log:[]}).notice.time==='12:00' && cleanData({log:[],notice:{on:false,time:'99:99'}}).notice.on===false")
assert not errors,errors
print('Progression and daily notice passed')
b.close()
