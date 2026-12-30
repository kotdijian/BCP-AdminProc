import unittest
import classify_scope as candidate
import classify_text as baseline
from pathlib import Path


class ScopeTests(unittest.TestCase):
    def test_only_scope_changed(self):
        def stripped(module):
            s=Path(module.__file__).read_text().replace(module.RULESET,'BASE')
            return (s[:s.index('def resolve_scope') if 'def resolve_scope' in s else s.index('def sentence')].rstrip(),
                    s[s.index('def sentence'):s.index("    if re.search('該当する場合|包蔵地内で")],
                    s[s.index('    if not codes:return'):])
        self.assertEqual(stripped(candidate),stripped(baseline))

    def test_priority(self):
        for text,codes in [
            ('工事前にご照会ください','A2'),
            ('工事と不動産売買に際し照会してください','A2 B5'),
            ('不動産売買を目的とする開発の際は照会してください','B5'),
            ('工事予定地が遺跡内やその隣接地に該当していないか照会してください','A2'),
            ('遺跡内やその隣接地で工事をする場合は照会してください','B1 B2'),
            ('範囲内外境界付近は照会してください','B2'),
            ('内外を問わず工事前に照会してください','A1'),
            ('範囲外でも大規模開発の場合は照会してください','B4'),
            ('掘削を伴う工事の場合はご照会ください','B4'),
            ('土木工事(住宅、太陽光発電など)の場合は照会してください','A2'),
            ('判断しづらい場合は照会してください','B3'),
            ('ご照会ください','D')]:
            with self.subTest(text=text):
                self.assertEqual([r['code'] for r in candidate.sentence(text)],codes.split())


if __name__=='__main__':
    unittest.main()
