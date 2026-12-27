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
def click(t):page.get_by_text(t,exact=True).first.click()
assert not page.get_by_text('Idag körde jag').count()
chips=page.locator('.todayChips button')
assert chips.count()==10
assert chips.first.inner_text()=='Legs B'
plan=ev('JSON.parse(JSON.stringify(db.plan))')
page.locator('.todayChips').get_by_text('Pull A',exact=True).click()
assert ev("view==='home' && db.log.length===1 && db.log[0].name==='Pull A' && db.log[0].day==='2026-12-26' && db.log[0].ex.length===8")
assert not chips.count()
page.get_by_role('button',name='Ångra').click()
assert ev('db.log.length')==0
assert chips.count()==10
chips.first.click()
page.reload()
assert ev("db.log.length===1 && db.log[0].name==='Legs B' && chain()===1")
assert page.get_by_text('Dagens pass',exact=True).count()==1
click('＋ Lägg till')
click('Simning')
click('Spara pass')
assert ev('logsAt(nowKey()).length')==2
assert plan==ev('JSON.parse(JSON.stringify(db.plan))')
ev("go('plan')")
click('Vecka')
click('Mer')
assert page.locator('dialog .item').count()==3
page.mouse.click(5,5)
assert not page.locator('dialog[open]').count()
ev('go("home");start()')
assert not page.locator('#app .grip,#app .swap').count()
click('Redigera')
assert page.locator('.grip').count()==page.locator('.swap').count()==ev('db.active.ex.length')
click('Klar')
assert not page.locator('#app .grip,#app .swap').count()
click('Redigera')
ev("go('home')")
assert not page.locator('#app .grip,#app .swap').count()
click('Fortsätt pass')
assert not page.locator('#app .grip,#app .swap').count()
assert not errors,errors
print('One-tap logging, undo, menus and edit mode passed')
b.close()
