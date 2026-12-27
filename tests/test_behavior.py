"""Exposed behavior controls using the standard library alone."""
import unittest
from behavior import toy, challenge
from behavior.core import methods, observe, same, evaluate
from behavior.predictor import learn, predict, find_witness
from behavior.validate import validate


class Behavior(unittest.TestCase):
    def test_methods_and_budget(self):
        self.assertEqual(methods(toy.Bit), {'flip': 0, 'read': 0})
        self.assertFalse(same((1,), (True,)))
        model = learn(toy.Bit, toy.dev)
        self.assertEqual(model.actions, 24)
        self.assertEqual(tuple(predict(model, t) for t in toy.panel), tuple(map(toy.truth, toy.panel)))
        self.assertIsNone(find_witness(model, toy.Drop, toy.panel, 7)['witness'])
        self.assertIsNone(find_witness(model, toy.Alternative, toy.panel, 64)['witness'])

    def test_verified_extension(self):
        model = learn(toy.Bit, toy.dev)
        selection = find_witness(model, toy.Drop, toy.panel, 8)
        result = validate(model, toy.Drop, toy.Alternative, toy.truth, selection)
        self.assertEqual(result['status'], 'VERIFIED')
        self.assertTrue(result['rollback'])
        self.assertEqual(result['candidate'][:-1], model.development)
        self.assertTrue(evaluate(toy.Alternative, result['candidate']))
        self.assertTrue(evaluate(toy.Drop, model.development))
        self.assertFalse(evaluate(toy.Drop, result['candidate']))
        self.assertEqual(toy.compare()['direct']['actions'], 16)
        self.assertEqual(validate(model, toy.Drop, toy.Alternative, None, selection)['status'], 'ABSTAIN')

    def test_alias(self):
        model = learn(challenge.Hidden, challenge.words(2))
        alarm = find_witness(model, challenge.Hidden, challenge.words(3), 24)
        self.assertEqual(alarm['decision'], 'CANDIDATE')
        self.assertEqual(alarm['observed'], challenge.spec(challenge.Hidden, alarm['witness']))
        self.assertNotEqual(alarm['expected'], alarm['observed'])
        self.assertFalse(challenge.check(challenge.Hidden, 2)['promoted'])
        self.assertEqual(challenge.check(challenge.Hidden, 3)['learned']['abstain'], 14)

    def test_correct_hidden_state_alarm(self):
        class Cycle:
            def __init__(self): self.s=0
            def flip(self): self.s=(self.s+1)%3
            def read(self): return self.s==1
        class Log(toy.Alternative):
            def read(self): return self.count%3==1
        def reference(t):
            return tuple(None if a==('flip',) else t[:i].count(('flip',))%3==1
                         for i,a in enumerate(t))
        model = learn(Cycle, toy.dev)
        alarm = find_witness(model, Cycle, toy.panel, 64)
        self.assertEqual(alarm['decision'], 'CANDIDATE')
        self.assertEqual(alarm['observed'], observe(Log,alarm['witness']))
        result = validate(model, Cycle, Log, reference, alarm)
        self.assertEqual((result['status'],result['reason']), ('ABSTAIN','truth disputes witness'))


if __name__ == '__main__':
    unittest.main()
