"""Read-only browser review of current counters/history; no image analysis or commits."""
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/verification'


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        reports = []
        for name, width, height in [('desktop', 1440, 1080), ('mobile', 390, 844)]:
            context = browser.new_context(viewport={'width': width, 'height': height})
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            base = 'http://127.0.0.1:8000'
            page.goto(base, wait_until='networkidle')
            page.locator('#pair-form button').click()
            expect(page.locator('#pairing-panel')).to_be_hidden()
            status = context.request.get(base + '/api/status').json()
            for category in ['mentah', 'setengah_matang', 'matang']:
                expect(page.locator('#count-' + category)).to_have_text(str(status['summary']['counts'][category]))
            if status['cloud']['status'] == 'synced':
                expect(page.locator('#cloud-footer')).to_contain_text('Blynk tersinkron')
            page.evaluate('document.fonts.ready')
            page.screenshot(path=str(OUT / (name + '-live-dashboard.png')), full_page=True)
            page.locator('[data-view="history"]').click()
            if status['summary']['total']:
                expect(page.locator('#history-body tr')).to_have_count(min(20, status['summary']['total']))
                if status['summary']['pending'] == 0:
                    expect(page.locator('#history-body')).to_contain_text('Tercakup snapshot')
            else:
                expect(page.locator('#history-body')).to_contain_text('Belum ada hasil')
            page.screenshot(path=str(OUT / (name + '-live-history.png')), full_page=True)
            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
            assert not errors, errors
            final = context.request.get(base + '/api/status').json()
            assert final['summary']['total'] == status['summary']['total'], 'Ledger changed during review; rerun while idle'
            reports.append({'viewport': name, 'width': width, 'actual_counts': status['summary']['counts'],
                            'local_total': status['summary']['total'], 'pending': status['summary']['pending'],
                            'cloud_status': status['cloud']['status'], 'javascript_errors': errors,
                            'horizontal_overflow': False, 'read_only_visual_check': True})
            context.close()
        browser.close()
    (OUT / 'live-dashboard-report.json').write_text(json.dumps(reports, indent=2), encoding='utf-8')
    print(json.dumps(reports, indent=2))
