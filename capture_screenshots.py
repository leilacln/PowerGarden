"""Optional browser review helper. Start launch.py --port 8501 first.
Install playwright and its Chromium browser in your own development environment.
This tool is not needed to play the game.
"""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
parser.add_argument('--url',default='http://127.0.0.1:8501/')
args=parser.parse_args()
out=Path(__file__).resolve().parent/'report'/'figures'
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':1440,'height':1100})
    page.goto(args.url)
    page.locator('#questCards button').first.wait_for()
    page.locator('#tutorial').wait_for(state='visible')
    page.screenshot(path=str(out/'tutorial.png'))
    page.locator('#tutorialClose').click()
    page.screenshot(path=str(out/'garden_desktop.png'),full_page=True)
    page.locator('#questSubmit').click()
    page.locator('#questResult').wait_for(state='visible')
    page.screenshot(path=str(out/'mission_retry.png'))
    page.locator('#questResultClose').click()
    page.locator('#quest-heat_kw').fill('700')
    page.locator('#quest-heat_kw').dispatch_event('input')
    page.locator('#questSubmit').click()
    page.locator('#questResult').wait_for(state='visible')
    page.screenshot(path=str(out/'mission_success.png'))
    page.locator('#questResultClose').click()
    page.locator('#weatherToggle').click()
    page.locator('#worldWindow').screenshot(path=str(out/'night.png'))
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path=str(out/'mobile.png'),full_page=True)
    browser.close()
print('Browser review images saved in report/figures.')
