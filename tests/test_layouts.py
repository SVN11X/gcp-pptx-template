"""Run every case script in tests/cases as one unittest suite: python -m unittest discover -s tests"""
import runpy
import unittest
from pathlib import Path

CASES = sorted((Path(__file__).resolve().parent / "cases").glob("case_*.py"))


class LearningTypeCases(unittest.TestCase):
    def test_cases(self) -> None:
        self.assertTrue(CASES, "no case scripts found in tests/cases")
        for case in CASES:
            with self.subTest(case=case.name):
                runpy.run_path(str(case), run_name="__main__")


if __name__ == "__main__":
    unittest.main()
