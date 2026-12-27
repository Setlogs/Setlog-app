import json
from playwright.sync_api import sync_playwright
from pathlib import Path
p=sync_playwright().start()
b=p.webkit.launch()
url=Path('App/index.html').resolve().as_uri()
errors=[]
def new(script=''):
 page=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',is_mobile=True,has_touch=True)
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_default_timeout(3000)
 if script:page.add_init_script(script)
 return page
def click(page,t):page.get_by_text(t,exact=True).first.click()
good=json.dumps(dict(updated=5,log=[dict(name='Kvar',start=1766700000000,end=1766703600000,ex=[])]))
for script,count in [("window.setlogInitial='!!!'",0),("window.setlogInitial=btoa('{}')",0),
 ("localStorage.setItem('setlog.v1','{\\\"plan\\\":1}')",0),
 ("localStorage.setItem('setlog.v1',"+json.dumps(good)+");window.setlogInitial='!!!'",1)]:
 page=new(script);page.goto(url)
 assert page.locator('.hero').count()==1,script
 assert page.evaluate('db.log.length')==count
 assert page.locator('#toast').is_visible()
page=new();page.clock.install(time='2026-12-26T18:00:00');page.goto(url);ev=page.evaluate
ev("logToday(0);db.plan[0].ex[0].rest=150;db.plan[0].ex[0].groups=['ch'];db.custom.push({name:'Min maskin',g:'abs'});save();go('settings')")
with page.expect_download() as d:click(page,'Spara säkerhetskopia')
assert d.value.suggested_filename=='setlog-2026-12-26.json'
d.value.save_as('/tmp/setlog-backup.json')
state=lambda:json.loads(ev("JSON.stringify([db.plan,db.extra,db.custom,db.log])"))
before=state()
ev("db.log=[];db.plan[0]=null;db.custom=[];save();go('settings')")
page.locator('input[type=file]').set_input_files('/tmp/setlog-backup.json')
click(page,'Ersätt allt')
assert ev("db.log.length===1 && db.plan[0].ex[0].rest===150 && db.custom[0].name==='Min maskin'")
assert state()==before
ev("go('settings')")
page.locator('input[type=file]').set_input_files({'name':'x.json','mimeType':'application/json','buffer':b'hej'})
page.wait_for_function("document.querySelector('#toast').textContent.includes('inte en säkerhetskopia')")
bad=json.dumps(dict(log=[dict(name='<img src=x onerror=alert(1)>',day="2026-01-01');alert(1)//",start=1766700000000,minutes='<b>',ex=[dict(name='A',sets=[dict(kg='<b>1',reps='<i>')])]),dict(name='utan tid')],plan='x'))
page.locator('input[type=file]').set_input_files({'name':'y.json','mimeType':'application/json','buffer':bad.encode()})
click(page,'Ersätt allt')
assert ev("db.log.length===1 && /^\\d{4}-/.test(db.log[0].day) && db.log[0].ex[0].sets[0].kg===''")
for v in ['home','history','atlas','chart','plan']:ev("v=>go(v)",v)
ev("go('history');detail(0)")
assert not page.locator('main img,dialog img,dialog i i').count()
page.get_by_role('button',name='Stäng').click()
ev("db.plan=parse(preset);db.plan[0].ex[0].rest=150;db.plan[0].ex[0].groups=['ch'];save();editor(true)")
click(page,'Förhandsgranska');click(page,'Spara schema')
assert ev("db.plan[0].ex[0].rest===150 && db.plan[0].ex[0].groups.join()==='ch'")
ev("pick(0);start();db.active.ex[0].sets[0]={kg:'60',reps:'8',ok:false};render();toggle(0,0)")
page.clock.fast_forward(14*3600000)
click(page,'Avsluta pass');click(page,'Spara pass')
assert ev("db.log[0].end-db.log[0].start<60000")
ev("pick(0);buildPlan(0)")
page.get_by_label('Passnamn').fill('Ny: tt');page.keyboard.press('Tab')
assert ev("db.plan[0].name")=='Ny  tt'
page.get_by_label('Passnamn').fill(' ');page.keyboard.press('Tab')
assert ev("db.plan[0].name")=='Ny  tt'
page.locator('.editRow .item').first.click();click(page,'Ta bort')
gone=ev("db.plan[0].ex.length");click(page,'Ångra')
assert ev("db.plan[0].ex.length")==gone+1
page.locator('.editRow .item').first.click();click(page,'Flytta');page.locator('dialog .item').first.click()
assert ev("db.plan[0].ex.length")==gone and ev("db.plan[1].ex.at(-1).name")=='Incline Smith Machine Press'
click(page,'Ångra')
assert ev("db.plan[0].ex[0].name")=='Incline Smith Machine Press'
rest=ev("db.plan.findIndex(d=>!d)");page.locator(f'#card{rest}').click();click(page,'＋ Skapa nytt pass')
page.get_by_role('button',name='Stäng').click()
ev("go('home')")
assert ev("i=>db.plan[i]===null",rest)
extras=ev("db.extra.length");ev("go('plan')");click(page,'＋ Ny mall');page.locator('#results button').first.click()
assert ev("db.extra.length===%d && db.extra.at(-1).ex.length===1"%(extras+1))
assert ev("histEx('INCLINE smith machine press').length")==1
assert not errors,errors
print('Damaged data, backup, restore, text editing and forgotten workouts passed')
b.close()
