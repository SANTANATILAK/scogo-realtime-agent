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

    def test_named_controls(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.getenv("CHROME_BIN"))
            page = browser.new_page(viewport=dict(width=390, height=844))
            page.goto(Path(__file__).with_name("index.html").as_uri())
            for phrase, result in [
                ("next", "Trial 2"),
                ("settings", "Timing preferences"),
                ("reports", "Trial 2"),
                ("back", "Trial 1"),
            ]:
                page.fill("#phrase", "click " + phrase)
                page.click("#go")
                expect(page.locator("#counter")).to_contain_text(result)
            page.evaluate("run('click next');document.querySelector('#stop').click()")
            page.wait_for_timeout(100)
            expect(page.locator("#counter")).to_contain_text("Trial 1")
            page.evaluate(
                """window.SpeechRecognition=class{start(){window.pending=this.onresult} abort(){}}; true"""
            )
            page.click("#mic")
            page.fill("#phrase", "click blue")
            page.evaluate(
                """window.pending({resultIndex:0,results:[{0:{transcript:'click next'},isFinal:true}]})"""
            )
            page.wait_for_timeout(100)
            expect(page.locator("#counter")).to_contain_text("Trial 1")
            expect(page.locator("#phrase")).to_have_value("click blue")
            self.assertTrue(
                page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            )
            browser.close()

    def test_notes_and_microphone(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=os.getenv("CHROME_BIN"),
                args=[
                    "--use-fake-device-for-media-stream",
                    "--use-fake-ui-for-media-stream",
                ],
            )
            page = browser.new_page(viewport=dict(width=390, height=844))
            page.goto(Path(__file__).with_name("index.html").as_uri())
            for text in (
                "type Project update",
                "new line",
                "type Tested",
                "undo",
                "type Ready",
            ):
                page.fill("#phrase", text)
                page.click("#go")
            expect(page.locator("#pad")).to_have_value("Project update\nReady")
            with page.expect_download() as info:
                page.click("#save")
            self.assertEqual(info.value.path().read_text(), "Project update\nReady")
            page.click("#testMic")
            expect(page.locator("#micStatus")).to_contain_text(
                "Audio detected", timeout=12000
            )
            page.click("#testMic")
            page.click("#stop")
            expect(page.locator("#micStatus")).to_have_text("Check stopped")
            self.assertTrue(
                page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            )
            browser.close()
