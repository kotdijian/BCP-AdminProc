import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from assign_reviewers import (FIELDS, CONSENT, OPTIONS, HEADER, run, csvrows, save, records, initial,
                              profiles, random)
from compare_llm import sample, read, D
from llm_packets import packets


class AssignmentTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        data=[x for x in read(D/'comparison.csv') if x['status']=='active']
        sample(data,packets()[0],self.folder)
        self.items,self.population=records(self.folder)
        self.people=[['参加同意',*FIELDS]]
        for j in range(15):
            self.people.append([CONSENT,f'P{j+1:02}',OPTIONS[0][j%4],OPTIONS[1][j%5],
                                OPTIONS[2][j%3],OPTIONS[3][j%2],OPTIONS[4][j%8],self.items[j][2]])
        self.src=self.folder/'responses.csv'

    def test_packets(self):
        save(self.src,self.people)
        out=self.folder/'output'
        stats=run(self.folder,self.src,out)
        print('Simulated:',stats)
        self.assertEqual(stats['after']['reviews'],300)
        key=csvrows(out/'private_key.csv')
        for j in range(15):
            pid=f'P{j+1:02}'
            rows=csvrows(out/'individual'/(pid+'.csv'))
            self.assertEqual(len(rows),20)
            self.assertEqual(list(rows[0]),HEADER)
            self.assertTrue(all(not any(list(r.values())[2:]) for r in rows))
            self.assertEqual({x['判定ID'] for x in rows},
                             {r['id'] for r in key if pid in [r['p1'],r['p2'],r['p3']]})
            self.assertNotIn(self.items[j][0],{x['判定ID'] for x in rows})
        with self.assertRaises(FileExistsError):
            run(self.folder,self.src,out,steps=0)

    def test_reject_duplicate(self):
        self.people[-1][1]='P01'
        save(self.src,self.people)
        with self.assertRaises(ValueError):
            profiles(self.src,self.population)

    def test_infeasible(self):
        for row in self.people[1:14]:
            row[-1]=self.items[0][2]
        save(self.src,self.people)
        with self.assertRaises(ValueError):
            initial(self.items,profiles(self.src,self.population),random.Random(0))


if __name__=='__main__':
    unittest.main()
