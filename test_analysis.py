import unittest
from analysis import DEFAULT, read, score, sequence


class Checks(unittest.TestCase):
    def setUp(self):
        self.r = dict(attempts=100, blocked=20, fit=90, timing=80,
                      verified_intent=65, delivery_health=98, mailbox_active=1)

    def test_snapshot(self):
        rows = [sequence(r) for r in read("apollo_sequences_anonymized.csv",
                "sequence sent delivered open_pct interested_pct interested")]
        self.assertEqual(len(rows), 5)
        self.assertEqual([sum(r[k] for r in rows) for k in
                          ("sent","delivered","gap","interested")], [2557,2418,139,0])
        self.assertEqual(max(rows,key=lambda r:r["gap"])["sequence"], "92603")
        self.assertEqual(min(rows,key=lambda r:r["delivery_pct"])["sequence"], "94203")
        self.assertTrue(all(r["interested_pct"] == 0 for r in rows))

    def test_funnel(self):
        with self.assertRaises(ValueError):
            sequence(dict(sent=1,delivered=2,interested=0))

    def test_mailbox(self):
        self.assertEqual(score(dict(self.r,mailbox_active=0),DEFAULT),0)
        self.assertEqual(score(dict(self.r,blocked=100),DEFAULT),0)

    def test_repair(self):
        self.assertAlmostEqual(score(self.r,DEFAULT),66.56)
        self.assertAlmostEqual(score(self.r,DEFAULT,True),85.2)

    def test_weight_scaling(self):
        self.assertEqual(score(self.r,DEFAULT),score(self.r,{k:v*3 for k,v in DEFAULT.items()}))
        for x in (-1,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                score(self.r,dict(DEFAULT,fit=x))

    def test_invalid_attempts(self):
        with self.assertRaises(ValueError):
            score(dict(self.r,blocked=101),DEFAULT)
