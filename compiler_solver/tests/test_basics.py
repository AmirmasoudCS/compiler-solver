import unittest
from compiler_solver.syntax.report import LL1Solver
from compiler_solver.lexical.report import RegexSolver


class Basics(unittest.TestCase):
    def test_recovery(self):
        s = LL1Solver("E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id")
        self.assertEqual(s.trace(") id * + id").rows[-1][-1], "done, 2 error(s)")

    def test_regex(self):
        s = RegexSolver("(a|b)*abb")
        self.assertTrue(s.accepts("aabb"))
        self.assertFalse(s.accepts("abab"))


if __name__ == "__main__":
    unittest.main()