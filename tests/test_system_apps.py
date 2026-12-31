# SPDX-License-Identifier: Apache-2.0
"""Tests for the !System and !Scrap files, using a small model of *Obey.

The model covers only what the files use: | comments, *Set, *If ... Then and
*IconSprites. Any other command is an error. It follows the RISC OS 3 PRMs;
it is not a substitute for a run on RISC OS.
"""
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))
import system_icons as icons

HERE = os.path.join(REPO, "src/ArcLibre/system")
FILES = [(a, f) for a in ("System", "Scrap") for f in ("!Boot", "!Run")]


def read(app, name):
    with open(os.path.join(HERE, app, name), "rb") as handle:
        return handle.read().decode("ascii")


class ObeyError(Exception):
    pass


class Machine:
    def __init__(self, sprites_present=True):
        self.variables = {}         # names ignore case, as on RISC OS
        self.sprites_present = sprites_present
        self.sprites_loaded = []

    def get(self, name):
        return self.variables.get(name.lower(), "")

    def gstrans(self, text):
        """Replace <name>; an unset variable gives an empty string."""
        return re.sub(r"<([^<>]+)>", lambda m: self.get(m.group(1)), text)

    def command(self, line):
        line = line.lstrip(" *")
        if not line or line.startswith("|"):
            return
        word, _, rest = line.partition(" ")
        word = word.lower()
        if word == "set":
            name, _, value = rest.lstrip().partition(" ")
            # *Set translates its value now; trailing spaces are kept.
            self.variables[name.lower()] = self.gstrans(value.lstrip())
        elif word == "if":
            match = re.fullmatch(r'"([^"]*)" = "([^"]*)" then (.*)', rest,
                                 re.IGNORECASE)
            if not match:
                raise ObeyError("Not modelled: " + line)
            left, right, then = match.groups()
            if self.gstrans(left) == self.gstrans(right):
                self.command(then)  # translated only when it is carried out
        elif word == "iconsprites":
            if not self.sprites_present:
                raise ObeyError("File not found")
            self.sprites_loaded.append(self.gstrans(rest))
        else:
            raise ObeyError("Not modelled: " + line)

    def obey(self, app, name, directory):
        self.variables["obey$dir"] = directory
        for line in read(app, name).split("\n"):
            self.command(line)

    def values(self):
        return {k: v for k, v in self.variables.items() if k != "obey$dir"}


ONE = "ADFS::HardDisc4.$.Apps."
TWO = "Net#1.254::Server.$."


def expected(app, where):
    base = where + "!" + app
    if app == "System":
        return {"system$dir": base, "system$path": base + "."}
    return {"wimp$scrapdir": base + ".ScrapDir",
            "wimp$scrap": base + ".ScrapDir.ScrapFile"}


class ObeyFiles(unittest.TestCase):
    def each(self):
        for app in ("System", "Scrap"):
            with self.subTest(app=app):
                yield app, Machine()

    def test_first_copy_seen_wins(self):
        for app, m in self.each():
            m.obey(app, "!Boot", ONE + "!" + app)
            self.assertEqual(m.values(), expected(app, ONE))
            m.obey(app, "!Boot", TWO + "!" + app)
            self.assertEqual(m.values(), expected(app, ONE))

    def test_run_always_wins(self):
        for app, m in self.each():
            m.obey(app, "!Boot", ONE + "!" + app)
            m.obey(app, "!Run", TWO + "!" + app)
            self.assertEqual(m.values(), expected(app, TWO))
            m.obey(app, "!Boot", ONE + "!" + app)
            self.assertEqual(m.values(), expected(app, TWO))

    def test_run_without_boot(self):
        for app, m in self.each():
            m.obey(app, "!Run", ONE + "!" + app)
            self.assertEqual(m.values(), expected(app, ONE))

    def test_repeated_runs_are_harmless(self):
        for app, m in self.each():
            for name in ("!Boot", "!Boot", "!Run", "!Run", "!Boot"):
                m.obey(app, name, ONE + "!" + app)
                self.assertEqual(m.values(), expected(app, ONE))

    def test_values_survive_a_change_of_obey_dir(self):
        for app, m in self.each():
            m.obey(app, "!Boot", ONE + "!" + app)
            m.command("Set Obey$Dir RAM::0.$.Elsewhere")
            self.assertEqual(m.values(), expected(app, ONE))
            self.assertFalse([v for v in m.values().values() if "<" in v])

    def test_boot_never_overrides_a_variable_already_set(self):
        for app, _ in self.each():
            for name in expected(app, ONE):
                m = Machine()
                m.command("Set %s Mine" % name)
                m.obey(app, "!Boot", ONE + "!" + app)
                self.assertEqual(m.get(name), "Mine")
                self.assertTrue(all(m.values().values()))

    def test_only_a_missing_second_variable_follows_the_first(self):
        m = Machine()
        m.command("Set System$Dir Mine")
        m.obey("System", "!Boot", ONE + "!System")
        self.assertEqual(m.get("System$Path"), "Mine.")
        m.command("Set Wimp$ScrapDir Mine")
        m.obey("Scrap", "!Boot", ONE + "!Scrap")
        self.assertEqual(m.get("Wimp$Scrap"), "Mine.ScrapFile")

    def test_icons_come_from_the_copy_being_run(self):
        for app, name in FILES:
            m = Machine()
            m.obey(app, name, ONE + "!" + app)
            self.assertEqual(m.sprites_loaded, [ONE + "!%s.!Sprites" % app])

    def test_variables_are_set_even_if_the_icons_fail(self):
        for app, name in FILES:
            m = Machine(sprites_present=False)
            with self.assertRaises(ObeyError):
                m.obey(app, name, ONE + "!" + app)
            self.assertEqual(m.values(), expected(app, ONE))


class FileFormat(unittest.TestCase):
    def test_obey_files(self):
        for app, name in FILES:
            text = read(app, name)
            lines = text.split("\n")
            self.assertTrue(lines[0].startswith("| "))
            self.assertIn("| SPDX-License-Identifier: Apache-2.0", lines)
            self.assertTrue(text.endswith("\n"))
            self.assertNotIn("\r", text)
            for line in lines:      # *Set would keep a trailing space
                self.assertEqual(line, line.rstrip())

    def test_help(self):
        for app in ("System", "Scrap"):
            text = read(app, "!Help")
            self.assertTrue(text.strip() and text.endswith("\n"))
            self.assertNotIn("\r", text)
            lines = text.splitlines()
            self.assertLessEqual(len(lines), 25)
            self.assertLessEqual(max(map(len, lines)), 70)


class Icons(unittest.TestCase):
    def test_icons(self):
        for icon in (icons.system_icon, icons.scrap_icon):
            rows = [[icon(x, y) for x in range(34)] for y in range(34)]
            for row in rows:
                for cell in row:
                    self.assertIsInstance(cell, str)
                    self.assertEqual(len(cell), 1)
                    self.assertIn(cell, "0123456789abcdef.")
            everything = {c for row in rows for c in row}
            even = {c for row in rows[::2] for c in row}
            self.assertGreater(len(everything - {"."}), 2)
            self.assertEqual(even, everything)  # no colour lost at low res
            self.assertTrue(any(c != "." for c in rows[0]))
            self.assertTrue(any(c != "." for c in rows[33]))

    def test_icons_differ(self):
        cells = [(x, y) for x in range(34) for y in range(34)]
        same = sum(icons.system_icon(*c) == icons.scrap_icon(*c)
                   for c in cells)
        self.assertLess(same, len(cells) // 2)


if __name__ == "__main__":
    unittest.main()
