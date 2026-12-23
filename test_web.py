import os, unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


class Web(unittest.TestCase):
    def test_controls(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.getenv("CHROME_BIN"))
            for w, h in [(390, 844), (1080, 720)]:
                page = browser.new_page(viewport=dict(width=w, height=h))
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(Path(__file__).with_name("index.html").as_uri())
                self.assertTrue(
                    page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                )
                for color in ["green", "blue", "red"]:
                    page.click("#move")
                    page.fill("#phrase", "click " + color)
                    page.click("#go")
                    expect(page.locator("#readout")).to_contain_text("Clicked " + color)
                page.evaluate(
                    "run('click blue');document.getElementById('move').click()"
                )
                page.wait_for_timeout(100)
                expect(page.locator("#recent")).to_contain_text("Total · 3")
                page.evaluate("run('delete files')")
                expect(page.locator("#readout")).to_contain_text("No action")
                image = page.locator("canvas").screenshot()
                page.click("summary")
                page.set_input_files(
                    "#upload",
                    dict(name="surface.png", mimeType="image/png", buffer=image),
                )
                expect(page.locator("#readout")).to_contain_text("Screenshot preview")
                page.evaluate("run('click red')")
                expect(page.locator("#readout")).to_contain_text("Preview only")
                page.click("#closeView")
                self.assertEqual(errors, [])
                page.close()
            browser.close()
