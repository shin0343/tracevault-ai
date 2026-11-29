"""Optional browser test against a running loopback dashboard (Playwright)."""
from pathlib import Path
import argparse
import os
from playwright.sync_api import sync_playwright, expect

parser=argparse.ArgumentParser()
parser.add_argument('artifacts',type=Path)
parser.add_argument('--port',type=int,default=8877)
parser.add_argument('--target', action='store_true', help='expect a QNX workload and comparison')
args=parser.parse_args()
artifact_prefix = 'qnx' if args.target else 'host'
args.artifacts.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("CHROME_BIN"))
    context=b.new_context(viewport={'width':1100,'height':840},record_video_dir=args.artifacts,record_video_size={'width':1100,'height':840})
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{args.port}')
    page.wait_for_function("!['Connecting','Disconnected'].includes(document.querySelector('#phase').textContent)")
    if page.locator('#exampleButton').is_enabled():
        page.locator('#exampleButton').click()
    expect(page.locator('#phase')).to_have_text('imported' if args.target else 'Recorded example')
    expect(page.locator('#detail')).to_contain_text('Raw duration')
    page.screenshot(path=args.artifacts/f'{artifact_prefix}-example.png')
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({'width':1100,'height':840})
    page.get_by_text('Start capture',exact=True).click()
    expect(page.locator('#phase')).to_have_text('recording')
    page.wait_for_timeout(1400)
    page.locator('#inject').click()
    expect(page.locator('#phase')).to_have_text('complete',timeout=45000)
    page.locator('#filter').select_option(label='Triggers')
    expect(page.locator('#detail')).to_contain_text('Raw duration')
    page.screenshot(path=args.artifacts/f'{artifact_prefix}-console.png')
    state=page.evaluate("fetch('/state').then(r=>r.json())")
    if args.target:
        assert state['source'].startswith('QNX '), state['source']
        expect(page.locator('#origin')).to_contain_text('QNX')
    assert any(e[3]=='raw' and e[4][0]>=2000000 for e in state['archive'])
    assert not errors,errors
    print(state['session'],len(state['archive']),page.locator('#summary').inner_text())
    page.locator('summary').click()
    expect(page.locator('#results tr')).to_have_count(4 if args.target else 6)
    page.locator('.compare').scroll_into_view_if_needed()
    page.wait_for_timeout(1500)
    video=page.video
    context.close()
    Path(video.path()).replace(args.artifacts/f'{artifact_prefix}-demo.webm')
    b.close()
