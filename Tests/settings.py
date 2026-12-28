"""Settings open on top of the current page, and closing them leads back to the same place."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    page=p.webkit.launch().new_page(viewport={'width':390,'height':760},locale='sv-SE');page.set_default_timeout(8000);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)));page.goto(Path('App/index.html').resolve().as_uri());ev=page.evaluate
    for start in ("go('home')","go('plan')","go('history')","go('atlas')","mapMode='rest';go('atlas')","go('chart')"):
        ev(start);ev('scrollTo(0,120)');before=ev('[view,planMode,mapMode,scrollY]')
        ev("document.querySelector('main [aria-label=\"Inställningar\"]').click()")
        assert page.locator('dialog #settings').is_visible() and page.locator('main > *').count()
        page.get_by_role('button',name='Mörkt').click();page.get_by_role('button',name='Ljust').click()
        page.get_by_label('Påminn').click();page.locator('#rest').select_option('120')
        assert page.locator('dialog #settings').is_visible()
        page.get_by_role('button',name='Stäng').click()
        assert ev('[view,planMode,mapMode,scrollY]')==before,start
        assert not ev("$('modal').open")
    assert ev('db.rest')==120
    # A tap outside closes, and messages are shown above the sheet
    ev("go('plan');go('settings');toast('Hej');toast('Hej')")
    assert ev("(()=>{const r=$('toast').getBoundingClientRect();$('toast').style.pointerEvents='auto';return $('toast').matches(':popover-open')&&r.width>20&&r.left>=0&&r.right<=innerWidth})()")
    page.mouse.click(5,5);assert not ev("$('modal').open") and ev('view')=='plan'
    # The export is under Mer
    ev("window.shareFile=(n,t)=>{window.out=n};logToday(0);planMode='week';go('plan')")
    page.get_by_role('button',name='Mer',exact=True).click();page.get_by_text('Exportera txt').click()
    assert ev('out').endswith('.txt') and not ev("$('modal').open") and not errors,errors
    ev("go('settings')");assert page.locator('.version').inner_text()=='Setlog '+Path('VERSION').read_text().strip()
    # The figure: the dark cat is chosen from the start, the others are one tap away, and every muscle can still be tapped
    ev("closePop();mapMode='levels';go('atlas')")
    spots='''()=>{const seen=new Set();for(const e of document.querySelectorAll('main .bodymap [data-area]')){const b=e.getBoundingClientRect();
      for(let i=1;i<24;i++)for(let j=1;j<24;j++){const t=document.elementFromPoint(b.x+b.width*i/24,b.y+b.height*j/24);if(t?.dataset?.area)seen.add(t.dataset.area)}}return seen.size}'''
    page.set_viewport_size({'width':390,'height':1000})
    for name,id in (('Klassisk','classic'),('Snö','snow'),('Midnatt','cat')):
        ev("go('settings')");page.get_by_role('button',name=name).click()
        assert page.get_by_role('button',name=name).get_attribute('aria-pressed')=='true'
        page.get_by_role('button',name='Stäng').click()
        for place in ('main .bodymap','#figure'):
            assert page.locator(place+' .snow').count()==(3 if id=='snow' else 0) and page.locator(place+' .cat').count()==(3 if id=='cat' else 0)
        ev('scrollTo(0,0)');assert ev(spots)==15
        assert ev("cleanData(JSON.parse(localStorage.getItem('setlog.v1'))).figure")==id
    assert ev("cleanData({log:[]}).figure")=='cat' and not errors,errors
