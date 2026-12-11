"""Bo test 12 ca cho may ban hang + kiem tra tuong duong Moore/Mealy.  Chay: python -m unittest -v"""
import itertools
import os
import unittest

from moore.machine import load_machine, validate
from moore.simulator import simulate
from moore.converter import moore_to_mealy_minimized, mealy_run

D = os.path.join(os.path.dirname(__file__), "..", "data")
V = load_machine(os.path.join(D, "vending_15k.json"))


def outs(word):
    return ",".join(simulate(V, word).outputs)


class TestVending(unittest.TestCase):
    def test_01_5_10(self):      self.assertEqual(outs(["5", "10"]), "WAIT,HAVE5,DISPENSE")
    def test_02_10_5(self):      self.assertEqual(outs(["10", "5"]), "WAIT,HAVE10,DISPENSE")
    def test_03_5_5_5(self):     self.assertEqual(outs(["5", "5", "5"]), "WAIT,HAVE5,HAVE10,DISPENSE")
    def test_04_change(self):    self.assertEqual(outs(["10", "10"]), "WAIT,HAVE10,DISPENSE+CHANGE5")
    def test_05_refund5(self):   self.assertEqual(outs(["5", "R"]), "WAIT,HAVE5,REFUND5")
    def test_06_refund10(self):  self.assertEqual(outs(["10", "R"]), "WAIT,HAVE10,REFUND10")
    def test_07_empty(self):     self.assertEqual(outs([]), "WAIT")
    def test_08_R(self):         self.assertEqual(outs(["R"]), "WAIT,WAIT")

    def test_09_many_transactions(self):
        self.assertEqual(outs(["5", "10", "10", "10", "R"]),
                         "WAIT,HAVE5,DISPENSE,HAVE10,DISPENSE+CHANGE5,WAIT")

    def test_10_long(self):
        r = simulate(V, ["5", "10"] * 1000)
        self.assertIsNone(r.error)
        self.assertEqual(len(r.rows), 2001)
        self.assertEqual(r.rows[-1].output, "DISPENSE")

    def test_11_bad_symbol(self):
        r = simulate(V, ["20"])
        self.assertIsNotNone(r.error)
        self.assertEqual(len(r.rows), 1)

    def test_12_broken_machine(self):
        self.assertGreaterEqual(len(validate(load_machine(os.path.join(D, "broken.json")))), 2)


class TestMealy(unittest.TestCase):
    def test_minimized_to_3_states(self):
        rows, _ = moore_to_mealy_minimized(V)
        self.assertEqual(len(rows), 3)

    def test_equivalence_up_to_length_7(self):
        rows, start = moore_to_mealy_minimized(V)
        for n in range(8):
            for w in itertools.product(V.alphabet, repeat=n):
                self.assertEqual(simulate(V, list(w)).outputs[1:], mealy_run(rows, start, w))


if __name__ == "__main__":
    unittest.main()
