import unittest
from classify_text import classify
def testrow(text,**kw):
    return classify('01234',[dict(kind='excerpt',text=text,**kw)])
class TestRules(unittest.TestCase):
    def test_conditions(self):
        for s,c,n in [('包蔵地の内外を問わず必ず照会してください','A1',3),('工事を計画する場合は事前の照会をお勧めします','A2',1),('包蔵地内の場合は該否を照会してください','B1',2),('境界付近は必ずお問い合わせください','B2',3),('判断が難しい場合はご相談ください','B3',2),('面積500㎡以上では照会が必要です','B4',3),('不動産取引ではご照会ください','B5',2),('地図で自己確認できます','C',0),('照会を受け付けます','D',0),('包蔵地内での工事は届出が必要です','D','NA'),('工事の照会は不要です','D','NA')]:
            with self.subTest(s=s):
                x=testrow(s)['details'][0]
                self.assertEqual((x['code'],x['strength']),(c,n))
    def test_context(self):
        for flag in ('historical','context'):
            self.assertEqual(testrow('開発前に必ず照会',temporal_status=flag)['group'],'U')
        self.assertEqual(classify('01234',[dict(kind='note',text='開発前に必ず照会')])['group'],'U')
    def test_repeat(self):
        s='工事前の照会をお勧めします。境界付近は必ず照会してください。'
        a=testrow(s)
        self.assertEqual(a,testrow(s))
        self.assertEqual([(x['code'],x['strength']) for x in a['details']],[('A2',1),('B2',3)])
        self.assertTrue(all(s[x['start']:x['end']]==x['evidence'] for x in a['details']))
if __name__=='__main__':unittest.main()
