import threading,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from grounded.server import Handler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
Handler.log_message=lambda *a: None
threading.Thread(target=server.serve_forever,daemon=True).start()
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    for name,w,h in [('light',1280,1050),('dark',1280,1050),('mobile',390,844)]:
        page=browser.new_page(viewport=dict(width=w,height=h),color_scheme='dark' if name=='dark' else 'light',reduced_motion='reduce')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.goto('http://127.0.0.1:'+str(server.server_port))
        page.wait_for_selector('.warn',timeout=5000)
        row=page.locator('summary').nth(1)
        row.focus()
        page.keyboard.press('Enter')
        assert page.locator('details[open]').count()==1
        assert page.locator('#policyPaint .hot u').count()
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        page.evaluate('scrollTo(0,0)')
        page.screenshot(path='docs/'+name+'.png',full_page=True)
        def select(label):
            button = page.locator(f'#filters button[data-verdict="{label}"]')
            button.focus()
            page.keyboard.press('Space')
            assert button.get_attribute('aria-pressed') == 'true'

        assert page.locator('summary').count() == 4
        original = page.locator('#stats').inner_text()
        select('CONTRADICTED')
        assert page.locator('summary').count() == 1
        assert 'Gift cards' in page.locator('summary').inner_text()
        page.locator('summary').focus()
        assert page.locator('#policyPaint .hot').inner_text() == 'Gift cards are not refundable'
        select('UNSUPPORTED')
        assert 'Refunds include postage' in page.locator('summary').inner_text()
        assert page.locator('#stats').inner_text() == original
        page.get_by_text('JSON',exact=True).click()
        assert not page.locator('#filters').is_visible()
        assert 'CONTRADICTED' in page.locator('pre').inner_text()
        page.get_by_text('Omissions',exact=True).click()
        assert 'Receipts' in page.locator('#list').inner_text()
        page.get_by_text('Results',exact=True).click()
        assert page.locator('summary').count()==1
        select('ALL')
        assert page.locator('summary').count()==4
        page.locator('#theme').click()
        page.locator('#answer').fill('Receipts are required.')
        page.locator('#check').click()
        page.wait_for_selector('summary')
        assert 'Supported' in page.locator('summary').inner_text()
        select('UNSUPPORTED')
        assert page.locator('#list').inner_text() == 'No unsupported claims.'
        page.locator('#answer').fill('Gift cards are refundable. Refunds include postage. ' * 16)
        page.locator('#check').click()
        page.wait_for_selector('.warn')
        assert page.locator('summary').count()==32
        page.evaluate('scrollTo(0,document.body.scrollHeight)')
        page.wait_for_selector('#summaryBar:visible',timeout=3000)
        assert page.locator('#riskText').inner_text() == '16 contradicted'
        assert page.locator('#scoreText').inner_text() == '0% grounded'
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        assert abs(page.locator('header').bounding_box()['y'])<1
        assert abs(page.locator('#filters').bounding_box()['y']-56)<1
        page.locator('#filters [data-verdict=UNSUPPORTED]').click()
        assert page.locator('summary').count()==16
        assert page.locator('summary').first.bounding_box()['y']>=page.locator('#filters').bounding_box()['height']+55
        page.evaluate('scrollTo(0,0)')
        page.wait_for_selector('#summaryBar',state='hidden')
        print(name, w, 'keyboard, evidence, width, JSON, omissions, edit, sticky summary, filters: PASS')
        page.close()
    browser.close()
print('browser errors:',errors)
assert not errors
