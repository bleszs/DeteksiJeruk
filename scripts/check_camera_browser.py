"""Exercise camera controls with Chromium's synthetic camera; no login or result writes."""
import argparse
import json

from playwright.sync_api import expect, sync_playwright


def check(url: str) -> list[dict]:
    reports = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'],
        )
        for name, width, height in [('desktop', 1440, 900), ('mobile', 390, 844)]:
            context = browser.new_context(viewport={'width': width, 'height': height})
            context.grant_permissions(['camera'], origin=url)
            page = context.new_page()
            errors, writes = [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda request: writes.append(request.url)
                    if request.method == 'POST' and '/api/' in request.url else None)
            page.goto(url, wait_until='domcontentloaded')
            expect(page.locator('#start-camera')).to_be_enabled()
            expect(page.locator('#analyze-button')).to_be_disabled()
            page.locator('#start-camera').click()
            expect(page.locator('#camera-status')).to_have_text('Kamera aktif', timeout=15000)
            assert page.locator('#video').evaluate(
                'video => video.videoWidth > 0 && video.srcObject.getVideoTracks()[0].readyState === "live"'
            )
            page.locator('#calibration-shortcut').click()
            expect(page.locator('#calibration-panel')).to_have_attribute('open', '')
            page.locator('#stop-camera').click()
            expect(page.locator('#camera-status')).to_have_text('Kamera dihentikan')
            assert page.locator('#video').evaluate('video => video.srcObject === null')
            assert not writes, 'Camera preview must not send frames before login.'
            assert not errors, 'Browser JavaScript failed.'
            reports.append({'viewport': name, 'synthetic_camera': 'started_and_stopped',
                            'calibration_link': 'opened', 'server_writes': 0,
                            'physical_camera': 'not tested'})
            context.close()
        browser.close()
    return reports


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:4174')
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.url), indent=2))
    except Exception as error:
        raise SystemExit(f'Camera browser check failed: {type(error).__name__}: {error}') from None
