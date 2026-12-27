from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
errors=[]
page.on('pageerror',lambda e:errors.append(str(e)))
page.set_default_timeout(3000)
page.goto(Path('App/index.html').resolve().as_uri())
ev=page.evaluate
def click(t):page.get_by_text(t,exact=True).first.click()
assert ev("moves.list.length")>=120
assert ev("new Set(moves.list.map(m=>m.name.toLowerCase())).size===moves.list.length")
assert ev("moves.list.filter(m=>!labels[m.g]||m.how.length<15||m.tip.length<10||infer(m.name)[0]!==m.g).map(m=>m.name)")==[]
assert ev("[preset].flatMap(()=>db.plan.flatMap(d=>d?.ex||[])).every(e=>moveFor(e.name))")
assert ev("db.extra.flatMap(d=>d.ex).filter(e=>!moveFor(e.name)).map(e=>e.name)")==[]
assert ev("moveFor('Leg press').name")=='45° Leg Press'
assert ev("moveFor('Smalt Seated Cable Row').name")=='Seated Cable Row'
assert ev("!moveFor('Min maskin') && !moveFor('Press')")
assert ev("[...shares('Triceps Kickback').keys()].join()==='tri' && shares('Upright Row').get('sh')===1 && !shares('Upright Row').has('lat')")
ev('pick(0)')
page.locator('.sortRow .item').first.click()
assert page.locator('#sheetTitle').inner_text()=='Incline Smith Machine Press'
assert page.locator('dialog .bodymap').count()==1
assert 'Tänk på:' in page.locator('dialog').inner_text()
assert 'Huvudmuskel' in page.locator('.muscleCard').inner_text() and 'Bröst' in page.locator('.muscleCard').inner_text()
page.get_by_role('button',name='Stäng').click()
click('Schema')
click('Vecka')
click('Övningsguide')
page.fill('#findMove','curl')
count=page.locator('#results .item').count()
assert count>8
page.locator('#results .item').nth(2).click()
assert page.locator('dialog .how').count()==1
click('Tillbaka')
assert page.input_value('#findMove')=='curl' and page.locator('#results .item').count()==count
page.get_by_role('button',name='Stäng').click()
ev("start();db.active.ex[0].name='Min egen';db.active.ex[0].groups=['ch'];render()")
page.locator('.moveName').first.click()
assert 'ingen beskrivning' in page.locator('dialog').inner_text()
page.get_by_role('button',name='Stäng').click()
click('＋ Lägg till övning')
page.locator('.showMove').first.click()
assert page.locator('dialog .how').count()==1
click('Tillbaka')
page.locator('#results button').first.click()
assert ev("db.active.ex.at(-1).name")=='Bench Press'
assert 'none' in ev("(s=>[s.userSelect,s.webkitUserSelect])(getComputedStyle(document.querySelector('h2')))")
assert 'text' in ev("(s=>[s.userSelect,s.webkitUserSelect])(getComputedStyle(document.querySelector('.sets input')))")
assert not errors,errors
print('Exercise guide passed')
b.close()
