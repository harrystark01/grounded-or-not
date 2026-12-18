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
        page.get_by_text('JSON',exact=True).click()
        assert 'CONTRADICTED' in page.locator('pre').inner_text()
        page.get_by_text('Omissions',exact=True).click()
        assert 'Receipts' in page.locator('#list').inner_text()
        page.locator('#theme').click()
        page.locator('#answer').fill('Receipts are required.')
        page.locator('#check').click()
        page.wait_for_selector('summary')
        assert 'Supported' in page.locator('summary').inner_text()
        print(name, w, 'keyboard, evidence, width, JSON, omissions, edit: PASS')
        page.close()
    browser.close()
print('browser errors:',errors)
assert not errors
