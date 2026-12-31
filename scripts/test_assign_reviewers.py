import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from assign_reviewers import (FIELDS, CONSENT, OPTIONS, HEADER, run, csvrows, save, records, initial,
                              profiles, random)
from unittest.mock import patch
from assign_reviewers import attach_roster, audit, participant_id


class AssignmentTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        from compare_llm import sample, read, D
        from llm_packets import packets
        data=[x for x in read(D/'comparison.csv') if x['status']=='active']
        sample(data,packets()[0],self.folder)
        self.items,self.population=records(self.folder)
        self.people=[['参加同意',*FIELDS]]
        for j in range(15):
            self.people.append([CONSENT,f'P{j+1:02}',OPTIONS[0][j%4],OPTIONS[1][j%5],
                                OPTIONS[2][j%3],OPTIONS[3][j%2],OPTIONS[4][j%8],self.items[j][2]])
        self.src=self.folder/'responses.csv'
        self.roster=self.folder/'roster.csv'
        save(self.roster,[['協力者ID','機関ID','属性群']]+
             [[r[1],r[1],'A'] for r in self.people[1:]])

    def test_packets(self):
        save(self.src,self.people)
        out=self.folder/'output'
        stats=run(self.folder,self.src,out,roster=self.roster)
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
            run(self.folder,self.src,out,steps=0,roster=self.roster)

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
            initial(self.items,attach_roster(profiles(self.src,self.population),self.roster,self.population),random.Random(0))


class VariableTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        self.data=[(f'R{i+1:03}', '原文'*(20+i), f'{i:05}',
                    'agree_A' if i<30 else 'other') for i in range(100)]
        self.pop={r[2] for r in self.data}
        self.people=[['参加同意',*FIELDS]]
        self.groups=[['協力者ID','機関ID','属性群','除外自治体コード']]
        for i in range(31):
            pid=f'P{i+1:02}'
            self.people.append([CONSENT,pid,'なし','なし','なし','なし','中部',f'{i:05}'])
            org=0 if i<3 else 3 if i<5 else i
            self.groups.append([pid,f'O{org}','A' if i<22 else 'D',f'{i+40:05}'])
        self.src=self.folder/'responses.csv'
        self.roster=self.folder/'roster.csv'

    def test_loads(self):
        save(self.roster,self.groups)
        for n in (15,16,19,23,30,31):
            with self.subTest(n=n):
                src=self.folder/f'{n}.csv'
                save(src,self.people[:n+1])
                persons=attach_roster(profiles(src,self.pop),self.roster,self.pop)
                teams=initial(self.data,persons,random.Random(1))
                stats=audit(self.data,persons,teams)
                self.assertEqual(stats['reviews'],300)
                self.assertEqual(stats['cases_below_two_experts'],0)
                if n==30:
                    self.assertEqual(stats['expert_counts'],{2:80,3:20})
                    self.assertEqual(teams,initial(self.data,persons,random.Random(1)))

    def test_individual(self):
        save(self.roster,self.groups)
        save(self.src,self.people[:31])
        out=self.folder/'out'
        with patch('assign_reviewers.records',return_value=(self.data,self.pop)):
            result=run(self.folder,self.src,out,steps=3000,roster=self.roster)
        self.assertEqual(result['after']['expert_counts'],{2:80,3:20})
        for j in range(30):
            rows=csvrows(out/'individual'/f'P{j+1:02}.csv')
            ids={r['判定ID'] for r in rows}
            self.assertEqual(len(ids),10)
            self.assertEqual(sum(i<='R030' for i in ids),3)
            self.assertFalse(ids & {self.data[j][0],self.data[j+40][0]})
            self.assertTrue(all(list(r)==HEADER and not any(list(r.values())[2:]) for r in rows))

    def test_invalid(self):
        self.assertEqual(participant_id(' ｐ０３１ '),'P31')
        for v in ('P00','../P01','', 'abc'):
            with self.assertRaises(ValueError):
                participant_id(v)
        save(self.src,self.people)
        persons=profiles(self.src,self.pop)
        save(self.roster,self.groups[:-1])
        with self.assertRaises(ValueError):
            attach_roster(persons,self.roster,self.pop)
        other=self.folder/'same.csv'
        save(other,[self.groups[0]]+[[r[0],'same','A',''] for r in self.groups[1:]])
        with self.assertRaises(ValueError):
            initial(self.data,attach_roster(persons,other,self.pop),random.Random(3))

    def test_expert_shortage(self):
        save(self.src,self.people[:31])
        for row in self.groups[20:]:
            row[2]='C'
        save(self.roster,self.groups)
        persons=attach_roster(profiles(self.src,self.pop),self.roster,self.pop)
        teams=initial(self.data,persons,random.Random(3))
        # 57 expert reviews in agreement, 133 in disagreement: 28 + 66 pairs.
        self.assertEqual(audit(self.data,persons,teams)['cases_below_two_experts'],6)


if __name__=='__main__':
    unittest.main()
