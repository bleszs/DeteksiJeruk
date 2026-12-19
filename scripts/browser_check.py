"""Bounded UI check. Captures actual app states; no synthetic project predictions."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'data/verification'
OUT.mkdir(parents=True,exist_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--base-url',default='http://127.0.0.1:8000')
    args=parser.parse_args()
    base=args.base_url.rstrip('/')
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
        reports=[]
        for name,viewport in [('desktop',{'width':1440,'height':1080}),('mobile',{'width':390,'height':844})]:
            context=browser.new_context(viewport=viewport,device_scale_factor=1)
            page=context.new_page();errors=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto(base,wait_until='networkidle')
            model_ready=context.request.get(base+'/api/health').json()['model']['ready']
            page.locator('#auth-open').click()
            page.locator('#pair-form button').click()
            page.locator('#pairing-panel').wait_for(state='hidden')
            expect(page.locator('#server-status')).to_have_text('Terhubung ke laptop')
            initial=context.request.get(base+'/api/status').json()
            for category,count in initial['summary']['counts'].items():
                if category!='tolak':expect(page.locator('#count-'+category)).to_have_text(str(count))
            if initial['cloud']['status']=='synced':
                expect(page.locator('#cloud-footer')).to_contain_text('Blynk tersinkron')
            page.evaluate('document.fonts.ready')
            page.screenshot(path=str(OUT/f'{name}-measurement.png'),full_page=True)
            assert page.locator('#result-class').inner_text()=='Belum ada hasil'
            expect(page.locator('#model-badge')).to_have_text('YOLO11n siap' if model_ready else 'Model belum siap')
            if name=='desktop':
                page.locator('#start-camera').click()
                expect(page.locator('#camera-status')).to_have_text('Kamera aktif')
                page.locator('#stop-camera').click()
                expect(page.locator('#camera-status')).to_have_text('Kamera dihentikan')
            page.locator('#image-file').set_input_files(str(ROOT/'data/research/buah-jeruk-ufe2l/preview_1.jpg'))
            page.locator('#analyze-button').click()
            if model_ready:
                expect(page.locator('#result-class')).not_to_have_text('Belum ada hasil')
            else:
                expect(page.locator('#result-class')).to_have_text('Model belum siap')
                assert page.locator('#commit-button').is_disabled()
            # Keyboard-accessible native file action and coordinate alternative.
            page.locator('#choose-file').focus()
            with page.expect_file_chooser():
                page.keyboard.press('Enter')
            page.locator('.calibration summary').click()
            for field,value in [('reference-x1','10'),('reference-y1','10'),('reference-x2','50'),('reference-y2','10')]:
                page.locator('#'+field).fill(value)
            page.locator('#apply-reference').focus();page.keyboard.press('Enter')
            expect(page.locator('#reference-status')).to_have_text('Acuan terpilih: 40.0 piksel.')
            page.locator('[data-view="history"]').click()
            if initial['summary']['total']==0:
                expect(page.locator('#history-body')).to_contain_text('Belum ada hasil')
            else:
                expect(page.locator('#history-body tr')).to_have_count(min(20,initial['summary']['total']))
            page.locator('[data-view="dataset"]').click()
            assert page.locator('#capture-class option').count()==3
            page.locator('[data-view="guide"]').click()
            assert page.locator('#view-guide').is_visible()
            overflow=page.evaluate('document.documentElement.scrollWidth > innerWidth')
            assert not overflow, f'{name}: horizontal overflow'
            assert not errors, errors
            final=context.request.get(base+'/api/status').json()
            assert final['summary']['total']==initial['summary']['total'],'Browser check must not commit records'
            reports.append({'viewport':name,'width':viewport['width'],'page_errors':errors,'horizontal_overflow':overflow,
                            'pairing':'passed','upload_analysis':'passed','model_ready_at_check':model_ready,'navigation':'passed',
                            'keyboard_file_picker':'passed','keyboard_reference_coordinates':'passed',
                            'camera_lifecycle':'browser test source only; not physical camera',
                            'physical_android_camera':'not tested','ledger_total_unchanged':True,
                            'displayed_counts_match_api':True,'existing_records':initial['summary']['total']})
            context.close()
        browser.close()
    (OUT/'browser-report.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
    print(json.dumps(reports,indent=2))
