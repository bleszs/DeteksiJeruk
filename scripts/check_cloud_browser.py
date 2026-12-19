"""Cloud UI smoke test using private local configuration; never commits measurements."""
import argparse
import json
from pathlib import Path

from dotenv import dotenv_values
from playwright.sync_api import expect, sync_playwright

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--url',default='http://localhost:4173')
    args=parser.parse_args()
    values=dotenv_values(ROOT/'.env.cloud')
    reports=[];stage='start'
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            for name,width,height in [('desktop',1440,1080),('mobile',390,844)]:
                context=browser.new_context(viewport={'width':width,'height':height})
                page=context.new_page();errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                stage=name+':load';page.goto(args.url,wait_until='networkidle')
                stage=name+':login';expect(page.locator('#pair-code')).to_have_attribute('type','password')
                page.locator('#auth-open').click()
                page.locator('#pair-code').fill(values['JERUK_ACCESS_CODE']);page.locator('#pair-form button').click()
                expect(page.locator('#pairing-panel')).to_be_hidden(timeout=30000)
                expect(page.locator('#server-status')).to_have_text('Terhubung ke server',timeout=30000)
                stage=name+':status'
                status=context.request.get(args.url+'/api/status',timeout=30000).json()
                for category in ['mentah','setengah_matang','matang']:
                    expect(page.locator('#count-'+category)).to_have_text(str(status['summary']['counts'][category]))
                if status['cloud']['status']=='synced':
                    expect(page.locator('#cloud-footer')).to_contain_text('Blynk tersinkron',timeout=30000)
                page.evaluate('document.fonts.ready')
                page.screenshot(path=str(ROOT/'data/verification'/f'cloud-{name}.png'),full_page=True)
                stage=name+':navigation';page.locator('[data-view="dataset"]').click()
                expect(page.locator('#view-dataset')).to_contain_text('Koleksi cloud')
                page.locator('[data-view="guide"]').click()
                expect(page.locator('#view-guide')).to_contain_text('Deteksi cloud memerlukan internet')
                page.locator('[data-view="history"]').click()
                if status['summary']['total']:
                    expect(page.locator('#history-body .table-empty')).to_have_count(0,timeout=30000)
                else:
                    expect(page.locator('#history-body')).to_contain_text('Belum ada hasil')
                assert not errors
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
                assert context.request.get(args.url+'/api/status').json()['summary']['total']==status['summary']['total']
                reports.append({'viewport':name,'cloud_login':'passed','same_origin_cookie':'passed','cloud_copy':'passed',
                                'ledger_total':status['summary']['total'],'cloud_status':status['cloud']['status'],
                                'javascript_errors':errors,'overflow':False,'url_tested':args.url,
                                'event_commits_by_test':0,'physical_android_camera':'not tested'})
                context.close()
            browser.close()
        (ROOT/'data/verification/cloud-browser.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
        print(json.dumps(reports,indent=2))
    except Exception as error:
        # Playwright error strings can contain filled private form data; never print them.
        raise SystemExit(f'Cloud browser check failed at {stage}: {type(error).__name__}. Private inputs omitted.') from None
