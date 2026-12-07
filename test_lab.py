import importlib.util
import csv
import io
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).parent

def load(path):
    spec = importlib.util.spec_from_file_location(path.replace("/", "_"), ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

workflow = load("workflow.py")

class BusinessTests(unittest.TestCase):
    def test_sample_and_repeat(self):
        with sqlite3.connect(":memory:") as db:
            first = workflow.process(db, workflow.SAMPLE)
            self.assertEqual(len(first["accepted"]), 1)
            self.assertEqual(first["duplicate"], ["A1"])
            self.assertEqual(len(first["rejected"]), 1)
            self.assertEqual(workflow.process(db, workflow.SAMPLE)["accepted"], [])
    def test_collision(self):
        with sqlite3.connect(":memory:") as db:
            workflow.process(db, workflow.SAMPLE)
            self.assertEqual(workflow.process(db, [{"id":"A1","email":"other@example.com","category":"sales"}])["rejected"][0]["reason"], "id collision")
    def test_malformed(self):
        with sqlite3.connect(":memory:") as db:
            self.assertEqual(len(workflow.process(db,[None, {}, "bad"])["rejected"]),3)

