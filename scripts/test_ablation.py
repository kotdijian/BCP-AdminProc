"""Check the rule switches and independently reproduce effects from CSV."""
import unittest
from itertools import permutations
from ablation import OUT, FEATURES, read, ablation_rules


class TestAblation(unittest.TestCase):
    def test_isolation(self):
        probes = {r['feature']:r['text'] for r in read('Analysis/validation/probes_input.csv')}
        for bit, name in [(1,'有無確認の協議'),(2,None),(4,'事業条件記述'),
                          (8,'保存の推奨と照会依頼'),(16,'自己確認の言い換え')]:
            texts = [probes[name]] if name else ['開発を計画する場合。','担当課に照会してください。']
            ps = [dict(kind='excerpt',text=t,source_id='a') for t in texts]
            def run(m):
                return ablation_rules.predict('00000',ps,m)
            with self.subTest(bit=bit):
                self.assertEqual([b for b in FEATURES if run(b)!=run(0)],[bit])
                if bit==2:
                    ps[-1]['source_id']='b'
                    self.assertEqual(run(bit),run(0))

    def test_orders(self):
        def key(r):
            return r['sample'],r['scope'],r['axis']
        data = {}
        for r in read(OUT/'scores.csv'):
            data.setdefault(key(r),{})[int(r['mask'])] = r
        self.assertEqual(len(data),20)
        effects = read(OUT/'effects.csv')
        self.assertEqual(len(effects),100)
        for r in effects:
            bit = int(r['bit'])
            rows = data[key(r)]
            self.assertEqual(len(rows),32)
            for field, expected in [('accuracy','shapley_pp'),('weighted','weighted_shapley_pp')]:
                total = 0
                for order in permutations(FEATURES):
                    start = sum(order[:order.index(bit)])
                    total += float(rows[start+bit][field])-float(rows[start][field])
                self.assertAlmostEqual(total/120,float(r[expected]),delta=.000002)
            for k,m in [('alone',0),('last',31-bit)]:
                self.assertEqual(int(rows[m+bit]['correct'])-int(rows[m]['correct']),
                                 int(r[k+'_gain'])-int(r[k+'_loss']))


if __name__=='__main__':
    unittest.main()
