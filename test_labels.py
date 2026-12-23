import unittest
from labels import command, find, read_lines
from PIL import Image, ImageDraw, ImageFont


def screen(items):
    im = Image.new("RGB", (960, 640), "white")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 36)
    for x, y, label in items:
        d.text((x, y), label, font=font, fill="black")
    return im


class Labels(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(command("Click the New Project button."), "new project")
        for phrase in (
            "stop",
            "click open then save",
            "click search or settings",
            "click https://test",
            "click save and close",
        ):
            self.assertIsNone(command(phrase))

    def test_unique(self):
        for x, y in ((100, 70), (530, 400)):
            im = screen([(x, y, "New Project"), (300, 230, "Settings")])
            lines = read_lines(im)
            a, b = find(lines, "new project", im.size)
            self.assertTrue(x < a * 960 < x + 260 and y < b * 640 < y + 60)
            self.assertIsNone(find(lines, "project", im.size))

    def test_conflict(self):
        im = screen([(120, 110, "Search"), (530, 390, "Search")])
        lines = read_lines(im)
        self.assertEqual(len(lines), 2)
        self.assertIsNone(find(lines, "search", im.size))
        self.assertIsNone(find([[("save", 22, 1, 1, 9, 10)]], "save", im.size))
