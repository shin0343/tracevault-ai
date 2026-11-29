"""Optional browser test against a running loopback dashboard (Playwright)."""
from pathlib import Path
import argparse
import os
from playwright.sync_api import sync_playwright, expect

parser=argparse.ArgumentParser()
parser.add_argument('artifacts',type=Path)
parser.add_argument('--port',type=int,default=8877)
args=parser.parse_args()
args.artifacts.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("CHROME_BIN"))
    page=b.new_page(viewport={'width':1100,'height':840})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{args.port}')
    page.get_by_text('Start capture',exact=True).click()
    expect(page.locator('#phase')).to_have_text('recording')
    page.locator('#inject').click()
    expect(page.locator('#phase')).to_have_text('complete',timeout=45000)
    page.locator('#filter').select_option(label='Triggers')
    expect(page.locator('#detail')).to_contain_text('Raw duration')
    page.screenshot(path=args.artifacts/'host-console.png')
    state=page.evaluate("fetch('/state').then(r=>r.json())")
    assert any(e[3]=='raw' and e[4][0]>=2000000 for e in state['archive'])
    assert not errors,errors
    print(state['session'],len(state['archive']),page.locator('#summary').inner_text())
    b.close()
