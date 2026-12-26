from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e:errors.append(str(e)))
page.set_default_timeout(2000)
page.add_init_script("window.posts=[];window.webkit={messageHandlers:{setlog:{postMessage(o){window.posts.push(o)}}}}")
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
def click(t):page.get_by_text(t,exact=True).first.click()
ev("""()=>{
 window.add=(days,name,...kg)=>{const start=Date.now()-days*86400000;db.log.push({day:keyDay(start),name:'P',start,end:start,note:'',ex:[{name,groups:['ch'],sets:kg.map(k=>({kg:k,reps:'8',ok:true}))}]});db.log.sort((a,b)=>b.start-a.start);save();return records().length}
}""")
assert ev("add(20,'Bench Press','60')")==0
assert ev("add(15,'Bench Press','62.5','65')")==1
assert ev("add(10,'Bench Press','65','60')")==1
assert ev("add(9,'Bench Press','100')")==2
assert ev("add(8,'Curl','20')")==2
assert ev("add(7,'Push-Up','')")==2
assert ev("posts.filter(o=>o.calendar).at(-1).prs")==2
assert ev("add(12,'bench press ','110')")==2
assert ev("records().at(-1).kg")==110
ev("db.log=db.log.filter(l=>l.ex[0].name!=='bench press ');save();go('home')")
assert page.locator('.streak.trophy').inner_text()=='2'
page.screenshot(path='/tmp/pr-home.png')
page.locator('.streak.trophy').click()
assert page.locator('dialog .item').count()==2
assert '100 kg' in page.locator('dialog .item').first.inner_text()
page.screenshot(path='/tmp/pr-list.png')
page.get_by_role('button',name='Stäng').click()
ev("begin({name:'Test',ex:[{name:'Bench Press',n:2,max:2,target:'8'}]})")
for i,kg in enumerate(['100','102,5']):
 page.locator('input[aria-label^=kg]').nth(i).fill(kg)
 page.locator('input[aria-label^=reps]').nth(i).fill('5')
 page.locator('.tick').nth(i).click()
 assert page.locator('#toast').is_visible()==(i==1)
assert '102,5 kg' in page.locator('#toast').inner_text()
click('Avsluta pass')
click('Spara pass')
assert '1 nytt PR' in page.locator('#toast').inner_text()
assert ev("records().length===3 && posts.filter(o=>o.calendar).at(-1).prs===3")
for w in [320,375]:
 page.set_viewport_size(dict(width=w,height=760))
 ev("go('home')")
 assert ev('document.documentElement.scrollWidth<=innerWidth')
assert not errors,errors
print('PR counting, live notice, list and widget message passed')
b.close()
