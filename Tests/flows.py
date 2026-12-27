from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e: (print('ERROR',e),errors.append(str(e))))
page.set_default_timeout(2000)
page.clock.install(time='2026-12-26T14:00:00')
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
def click(t):page.get_by_text(t,exact=True).first.click()
def el(x):page.locator(x).first.click()
baseline=ev('JSON.stringify(db.plan)')
print('catalog', ev('catalog.length'))
assert ev("monthDays('2028-02-01').length")==29
assert ev("monthDays('2027-02-01').length")==28
assert ev("monthDays('2027-01-01').at(0)")=='2027-01-01'
for end,n in [('2026-12-24',1),('2026-12-31',2),('2027-01-03',2),('2027-01-10',2),('2027-01-11',0)]:
 assert ev("chain('"+end+"',[{day:'2026-12-21'},{day:'2026-12-23'},{day:'2026-12-28'}])")==n
ev('pick(0)')
click('Byt pass')
el('dialog .item:nth-of-type(2)')
assert ev('picked().name')=='Pull'
click('Annat')
el('dialog .item')
el('#qex .item')
click('45')
click('Spara pass')
assert ev('db.log[0].ex.length')==7
assert ev('db.log[0].minutes')==45
assert ev('chain()')==1
assert page.locator('.grid7 .gym').count()==1
assert page.locator('.grid7 button').count()==31
page.locator('.grid7 button').last.click()
assert not page.get_by_text('＋ Logga pass').count() and 'lanerat' in page.locator('#app').inner_text()
ev('focusDay=nowKey();render()')
assert page.locator('.month > small').inner_text()=='Dec'
assert page.locator('.grid7 > small').all_inner_texts()==['v.49','v.50','v.51','v.52','v.53']
el('.grid7 button')
click('＋ Logga pass')
click('Simning')
click('Spara pass')
assert ev('db.log[1].day')=='2026-12-01'
assert baseline==ev('JSON.stringify(db.plan)')
click('Schema')
click('Vecka')
el('#card0')
el('.editRow .item')
page.locator('dialog select').nth(1).select_option('150')
click('Spara ändringar')
click('＋ Lägg till övning')
page.fill('#findMove','Seated Calf Raise')
el('#results button')
assert ev('db.plan[0].ex.length')==9
assert ev('db.plan[0].ex[0].rest')==150
ev('pick(0)')
click('Starta pass')
click('Redigera')
el('button[aria-label="Redigera övning"]')
page.locator('dialog').get_by_text('Byt',exact=True).click()
click('Sök bland alla övningar')
page.fill('#findMove','Press')
el('#results button')
assert ev('db.active.ex[0].name')=='Bench Press'
assert ev('db.plan[0].ex[0].name')!='Bench Press'
click('＋ Lägg till övning')
page.fill('#findMove','Mitt test')
click('Skapa egen övning')
click('Mage')
click('Spara ändringar')
assert ev('db.active.ex.at(-1).groups.includes("abs")')
click('Kasta pass')
click('Kasta')
click('Byt pass')
click('＋ Fritt pass')
el('#results button')
assert ev('db.active.ex.length')==1
assert not errors,errors
print('Quick log & editing passed')
ev("go('history')")
page.clock.fast_forward(6*86400000)
ev('tick()')
assert ev('nowKey()')=='2027-01-01'
assert page.locator('.grid7 .gym').count()==0
assert page.locator('.grid7 > .gap').count()==4
assert ev('chain()')==1
prev=b.new_page()
prev.add_init_script("""localStorage.setItem('setlog.v1',JSON.stringify({plan:Array(7).fill(null),log:[{name:'Previous',start:Date.now(),end:Date.now(),ex:[]}],updated:1,active:null,rest:90}))""")
prev.goto(Path('App/index.html').resolve().as_uri())
assert prev.evaluate('db.log[0].day===nowKey()')
assert prev.evaluate('chain()===1')
print("Calendar and migration passed")
b.close()
