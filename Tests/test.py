from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e: (print('ERROR',e),errors.append(str(e))))
page.set_default_timeout(2000)
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
assert ev("JSON.stringify(parse('Push: Lateral Raise 3xFailure, Triceps Extension 3 sets, Press 2x6-8')[0].ex.map(e=>e.n))")=='[3,3,2]'
assert ev("JSON.stringify(parse('Monday - Push: Press 3x8,\\n Curl 2x8')[0].ex.map(e=>e.n))")=='[3,2]'
assert 'Scriptable' not in page.content()
assert ev("parse('Push: <img src=x onerror=alert()> 1x8')[0].ex.length===1")
ev('pick(0)')
page.screenshot(path='/tmp/demo.png')
print(ev('db.plan.map(x=>x&&summary(x))'))
def click(t):page.get_by_text(t,exact=True).first.click()
def click_close():page.get_by_role('button',name='Stäng').click()
def check():
 assert not errors,errors
 assert ev('document.documentElement.scrollWidth<=innerWidth'),ev('view')
check()
assert ev('JSON.stringify(parse(exportPlan(db.plan)))===JSON.stringify(db.plan)')
ev("pick(2)")
page.locator('.item',has_text='Leg Press Calf Raise').first.click()
assert not page.locator('dialog .swap').count()
click_close()
click('Redigera')
page.locator('.editRow .item',has_text='Leg Press Calf Raise').click()
click('Byt')
click('Seated Calf Raise')
assert ev('db.plan[2].ex[5].name')=='Seated Calf Raise'
ev('pick(0)')
click('Starta pass')
page.locator('input').nth(0).fill('17,5')
page.locator('input').nth(1).fill('8')
page.locator('.tick').first.click()
page.screenshot(path='/tmp/live.png')
check()
click('＋ Lägg till set')
check()
page.reload()
click('Fortsätt pass')
assert ev('completed(db.active)')==1
page.locator('textarea').fill('Test')
click('Avsluta pass')
click('Spara pass')
check()
assert ev('db.log[0].ex[0].sets[0].kg')=='17.5'
click('Kropp')
click('Utveckling')
check()
page.screenshot(path='/tmp/chart.png')
ev('pick(0)')
click('Starta pass')
page.locator('.sets button').first.click()
assert ev('db.active.ex[0].sets[0].kg')=='17.5'
click('Kasta pass')
click('Kasta')
click('Schema')
click('Vecka')
check()
click('Mer')
click('Importera split')
page.locator('textarea').fill('Push: Bad input')
click('Förhandsgranska')
assert page.locator('#notice').inner_text()
page.locator('textarea').fill('Push: Bench Press 3x8, Lateral Raise 2-3x10-12\nPull: Machine Row 3 sets\nOnsdag - Ben: Leg press 2×10–15\nSunday: Rest')
click('Förhandsgranska')
click('Spara schema')
check()
assert ev('db.plan[1].ex[0].n')==3
assert ev('db.log.length')==1
for w in [320,375,430]:
 page.set_viewport_size(dict(width=w,height=760))
 for v in ['home','plan','settings','history','chart','editor']:
  ev('go("'+v+'")')
  check()
ev('pick(0);start()')
check()
print('Pass',ev('chain()'))
import base64
initial=base64.b64encode(ev('JSON.stringify(db)').encode()).decode()
second=b.new_page()
second.add_init_script("window.setlogInitial='"+initial+"';window.testShares=[];window.webkit={messageHandlers:{setlog:{postMessage(o){window.testShares.push(o)}}}}")
second.goto(Path("App/index.html").resolve().as_uri())
assert second.evaluate("db.active.name")=="Push"
assert second.evaluate("window.testShares.find(m=>m.calendar).calendar.length")==1
second.evaluate("save()")
assert second.evaluate("window.testShares.filter(o=>o.save).length")==1
second.evaluate("db.log=[];save()")
assert second.evaluate("window.testShares.filter(o=>o.calendar).at(-1).calendar.length")==0
second.evaluate("go('settings');setCalendarState('missing');copyCalendar()")
assert second.evaluate('window.testShares.at(-1).copyMonth')
assert 'reservkoden' in second.locator('#widgetState').inner_text()
assert second.evaluate('window.testShares.some(x=>x.checkWidget)')
for state in ['ready','waiting','unseen','missing','removed']:
 second.evaluate('s=>setCalendarState(s)',state)
 assert len(second.locator('#widgetState').inner_text())>20
print("Automatic calendar bridge and manual fallback passed")
b.close()
