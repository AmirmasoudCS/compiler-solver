import unittest
from compiler_solver.ocr import tidy, add_arrow
from compiler_solver.library import BUILT_IN
from compiler_solver.solution import solve, to_markdown
from compiler_solver.syntax.llk import check
from compiler_solver.syntax.regular import guess_dfa
from compiler_solver.syntax.grammar import load
from compiler_solver.syntax.ambiguity import find_ambiguous, resolve, sentences
from compiler_solver.syntax.report import LL1Solver
from compiler_solver.lexical.report import RegexSolver


class Basics(unittest.TestCase):
    def test_recovery(self):
        s = LL1Solver("E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id")
        self.assertEqual(s.trace(") id * + id").rows[-1][-1], "done, 2 error(s)")

    def test_descent(self):
        s = LL1Solver("E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id")
        self.assertEqual(s.descent_trace("id + id * id").rows[-1][-1], "accept")
        self.assertIn("error", s.descent_trace("id +").rows[-1][-1])

    def test_numbers_and_runs(self):
        s = LL1Solver("E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id", numbered=True)
        self.assertEqual(s.trace("id").rows[0][-1], "output 1")
        for t in RegexSolver("(a|b)*abb").simulations("abb"):
            self.assertEqual(t.rows[-1][-1], "accept")

    def test_regex_guess(self):
        brackets = load("S -> S ( S ) S | ε")
        self.assertIsNone(guess_dfa(brackets, "S"))
        self.assertIsNotNone(guess_dfa(load("S -> a S | S b | c"), "S"))
        self.assertIsNotNone(find_ambiguous(load("S -> aSbS | bSaS | ε"), "S"))

    def test_llk(self):
        last = lambda text: check(load(text), "S")[-1]
        self.assertEqual(last("S -> a S | b"), "This grammar is LL(1).")
        self.assertIn("Minimum k = 2", last("S -> a b | a c"))
        self.assertIn("Minimum k = 3", last("S -> a a b | a a c"))
        self.assertIn("left recursion", last("S -> S a | b"))
        # LL(2) but not strong LL(2)
        self.assertIn("Minimum k = 2", last("S -> a A a a | b A b a\nA -> b | ε"))

    def test_classes_and_steps(self):
        s = RegexSolver("letter=[a-z]; digit=[0-9]; id={letter}({letter}|{digit})*")
        self.assertTrue(s.accepts("x25"))
        self.assertFalse(s.accepts("2x"))
        self.assertTrue(s.steps()[1].rows)

    def test_library(self):
        for p in BUILT_IN:
            self.assertTrue(to_markdown(p, solve(p)), p["title"])

    def test_messages(self):
        for bad, part in (("S a b", "Line 1"), ("S -> a |", "empty alternative"),
                          ("S -> S a", "never produce")):
            with self.assertRaisesRegex(ValueError, part):
                LL1Solver(bad)
        self.assertIn("'B'", LL1Solver("S -> a B").warnings[0])
        with self.assertRaisesRegex(ValueError, "not defined"):
            RegexSolver("{x}+")

    def test_ocr_cleanup(self):
        self.assertEqual(tidy("1. E —> E + T\n| T\nF → ( E ) I id"),
                         "E -> E + T | T\nF -> ( E ) | id")

    def test_ocr_arrows(self):
        self.assertEqual(add_arrow("T > FT'", False), "T -> FT'")
        self.assertEqual(add_arrow("E’ +TE’|€", True), "E’ -> +TE’|€")

    def test_ocr_words(self):
        self.assertEqual(add_arrow("factor digit | ( expr)", True), "factor -> digit | ( expr)")
        self.assertEqual(tidy("expr -> expr + term | term\nferm -> term * d | ( expr)"),
                         "expr -> expr + term | term\nterm -> term * d | ( expr )")

    def test_stack_has_dollar_on_right(self):
        rows = LL1Solver("S -> a S | b").trace("a b").rows
        self.assertEqual(rows[0][0], "S $")
        self.assertEqual(rows[1][0], "a S $")

    def test_regex(self):
        s = RegexSolver("(a|b)*abb")
        self.assertTrue(s.accepts("aabb"))
        self.assertFalse(s.accepts("abab"))

    def test_ambiguity(self):
        for text in ("E -> E + E | E * E | ( E ) | id",
                     "S -> i b t S | i b t S e S | a", "S -> S S | a"):
            g = load(text)
            start = next(iter(g))
            self.assertIsNotNone(find_ambiguous(g, start))
            new = resolve(g)[0]
            self.assertIsNone(find_ambiguous(new, start), text)
            self.assertEqual(set(sentences(g, start)), set(sentences(new, start)))


if __name__ == "__main__":
    unittest.main()