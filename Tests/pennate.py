"""A split copied from Pennate can be pasted, and its exercises keep the names, muscles and history of Setlog."""
from pathlib import Path
from playwright.sync_api import sync_playwright
text=Path('Tests/pennate.txt').read_text()
with sync_playwright() as p:
    page=p.webkit.launch().new_page(locale='sv-SE');page.set_default_timeout(8000);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)));page.goto(Path('App/index.html').resolve().as_uri());ev=page.evaluate
    ev("""()=>{db.log=[{day:nowKey(),name:'Push A',start:Date.now()-9e6,end:Date.now()-5e6,note:'',ex:[{name:'Incline Smith Machine Press',groups:['ch'],sets:[{kg:'60',reps:'8',ok:true}]}]}];save();go('plan');planMenu()}""")
    page.get_by_text('Importera split').click();page.locator('#src').fill(text)
    page.get_by_text('Förhandsgranska').click();page.get_by_text('Spara schema').click()
    assert ev('db.plan.map((d,i)=>d?tag(i):null)')==['Push A','Pull A','Legs+abs A','Push B','Pull B','Legs+abs B',None]
    assert ev('db.plan.map(d=>d?.ex.length??0)')==[7,10,7,7,9,7,0]
    assert ev("db.plan[0].ex[0]")|{'groups':0}=={'name':'Incline Smith Machine Press','n':1,'max':1,'target':'8','groups':0}
    unknown=ev("db.plan.flatMap(d=>d?.ex??[]).map(e=>e.name).filter(n=>!moves.list.some(m=>m.name===n))");assert unknown==[],unknown
    assert ev("groups(db.plan[0].ex[3])[0]")=='sh'
    assert ev("histEx(db.plan[0].ex[0].name)[0].sets[0].kg")=='60'
    assert ev('JSON.stringify(parse(exportPlan(db.plan)).map(d=>d?.ex.map(e=>[e.name,e.n,e.target])))===JSON.stringify(db.plan.map(d=>d?.ex.map(e=>[e.name,e.n,e.target])))')
    # Ranges, rest days, numbered days and unknown exercises
    assert ev("""parse('Day 1 — Upper\\n- Odd Move, Slow (Wide): 3×8–12 @ 0-1 RIR\\n\\nDay 2 — Rest\\n\\nDay 3 — Lower\\n- Squat: 4x5')""")==[{'name':'Upper','ex':[{'name':'Odd Move Slow (Wide)','n':3,'max':3,'target':'8-12'}]},None,{'name':'Lower','ex':[{'name':'Squat','n':4,'max':4,'target':'5'}]}]+[None]*4
    for bad in ('- Squat: 3x8','Monday — A\\n- Squat: 0x8','Monday — A\\n- Squat: 3x8\\n- Bench','Monday — A\\n- Squat: 3x8\\nMonday — B\\n- Squat: 3x8'):
        assert ev("t=>{try{parse(t);return ''}catch(e){return e.message}}",bad.replace('\\n','\n')),bad
    assert ev("parse('Push: Bench Press 3x8')[0].name")=='Push' and not errors,errors
