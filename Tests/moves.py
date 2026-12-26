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
ev("loadFilm()")
def click(t):page.get_by_text(t,exact=True).first.click()
assert ev("moves.list.length")>=120
assert ev("new Set(moves.list.map(m=>m.name.toLowerCase())).size===moves.list.length")
assert ev("""moves.list.filter(m=>!m.motion||!labels[m.g]||m.how.length<15||m.tip.length<10||infer(m.name)[0]!==m.g||
 [0,.25,.5,.75,1].some(t=>moves.scene(m.motion,t,moves.build(m.motion).trail).items.concat([[0,[...moves.scene(m.motion,t,[]).bones]]]).some(p=>p.slice(1,6).flat().some(n=>!Number.isFinite(n))))).map(m=>m.name)""")==[]
assert ev("[preset].flatMap(()=>db.plan.flatMap(d=>d?.ex||[])).every(e=>moveFor(e.name))")
assert ev("db.extra.flatMap(d=>d.ex).filter(e=>!moveFor(e.name)).map(e=>e.name)")==[]
assert ev("moveFor('Leg press').name")=='45° Leg Press'
assert ev("moveFor('Smalt Seated Cable Row').name")=='Seated Cable Row'
assert ev("!moveFor('Min maskin') && !moveFor('Press')")
assert ev("[...shares('Triceps Kickback').keys()].join()==='tri' && shares('Upright Row').get('sh')===1 && !shares('Upright Row').has('lat')")
ev('pick(0)')
page.locator('.sortRow .item').first.click()
assert page.locator('#sheetTitle').inner_text()=='Incline Smith Machine Press'
page.wait_for_function('demo!==null')
ink="(()=>{paintDemo();const c=document.createElement('canvas');c.width=c.height=60;const g=c.getContext('2d');g.drawImage(film.canvas,0,0,60,60);const d=g.getImageData(0,0,60,60).data;let white=0,red=0;for(let i=0;i<d.length;i+=4){if(d[i]>250&&d[i+1]>250&&d[i+2]>250)white++;if(d[i]>140&&d[i+1]<110&&d[i+2]<100)red++}return [white,red]})()"
white,red=ev(ink)
assert 1000<white<3500 and red>3,(white,red)
before=ev('demo.at')
page.wait_for_timeout(500)
assert ev('demo.at')>before
page.locator('#demoButton').click()
still=ev('demo.at')
page.wait_for_timeout(200)
assert ev('demo.at')==still
click('Bakifrån')
page.wait_for_timeout(1500)
assert ev('demo.yaw')==-90
box=page.locator('#demo canvas').bounding_box()
page.mouse.move(box['x']+100,box['y']+100);page.mouse.down();page.mouse.move(box['x']+200,box['y']+100,steps=4);page.mouse.up()
assert abs(ev('demo.yaw')+160)<1
assert ev("demoPhase(100,{}).text")=='Lyft' and ev("demoPhase(100,{low:1}).text")=='Sänk långsamt'
assert 'Huvudmuskel' in page.locator('.muscleCard').inner_text() and 'Bröst' in page.locator('.muscleCard').inner_text()
page.get_by_role('button',name='Stäng').click()
page.wait_for_timeout(100)
assert ev('demo===null')
click('Schema')
click('Övningsguide')
page.fill('#findMove','curl')
count=page.locator('#results .item').count()
assert count>8
page.locator('#results .item').nth(2).click()
assert page.locator('#demo').count()==1
click('Tillbaka')
assert page.input_value('#findMove')=='curl' and page.locator('#results .item').count()==count
page.get_by_role('button',name='Stäng').click()
ev("start();db.active.ex[0].name='Min egen';db.active.ex[0].groups=['ch'];render()")
page.locator('.moveName').first.click()
assert 'ingen animation' in page.locator('dialog').inner_text()
page.get_by_role('button',name='Stäng').click()
click('＋ Lägg till övning')
page.locator('.showMove').first.click()
assert page.locator('#demo').count()==1
click('Tillbaka')
page.locator('#results button').first.click()
assert ev("db.active.ex.at(-1).name")=='Bench Press'
assert ev("getComputedStyle(document.querySelector('h2')).userSelect")=='none'
assert ev("getComputedStyle(document.querySelector('.sets input')).userSelect")=='text'
assert not errors,errors
print('Exercise guide passed')
b.close()
