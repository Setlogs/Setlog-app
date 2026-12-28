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
