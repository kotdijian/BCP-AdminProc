import unittest
from collections import Counter
from compare_llm import compare, sample, decode, D, read
from review_llm import convert


class Validation(unittest.TestCase):
    def test_packets(self):
        rows,texts=compare()
        self.assertEqual(len(rows),1362)
        self.assertEqual(len({(r['batch'],r['position']) for r in rows}),1357)
        self.assertEqual(Counter(r['comparison'] for r in rows),
                         Counter(agree=765,sub=26,strength=143,sub_strength=3,**{'class':425}))
        for r in rows:
            self.assertEqual(r['comparison']=='agree',all(r['py_'+k]==r['llm_'+k] for k in ('class','sub','strength')))
        blind=sample(rows,texts)
        self.assertEqual(len(blind),100)
        self.assertTrue(all(set(x)=={'id','text'} for x in blind))
        self.assertEqual(Counter(r['status'] for r in read(D/'comparison.csv')),
                         Counter(active=1362,held=18,no_excerpt=406,inactive_only=2))

    def test_codes(self):
        self.assertEqual(decode('B1243'),('B','B1|B2|B4','3'))
        self.assertEqual(decode('A12N'),('A','A1|A2','NA'))
        for answers,token in [
                (['要請','該当なし','B4','B1 B2','不可','3 必須'],'B1243'),
                (['要請','A2','B5','','不明','2 依頼'],'A22'),
                (['なし','該当なし','該当なし','','可','0 任意'],'C0'),
                (['不明','該当なし','該当なし','','不明','NA 判定不能'],'DN'),
                (['本文不足','該当なし','該当なし','','不明','NA 判定不能'],'UN')]:
            self.assertEqual(convert(answers),decode(token))
        with self.assertRaises(ValueError):
            convert(['']*6)


if __name__=='__main__':
    unittest.main()
