import csv
import math
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import vault

WORKLOAD = Path(sys.argv.pop()).resolve()
class VaultTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        def capture(seed, scenario):
            p = self.root / str(seed)
            with p.open('w') as out:
                subprocess.run([WORKLOAD,'100',str(seed),scenario,'capture'],stdout=out,check=True)
            return p
        self.model = vault.fit(capture(1,'normal'), capture(2,'normal'))
        self.events = capture(3,'delay')
        self.db = self.root/'vault.db'

    def test_context_and_integrity(self):
        vault.retain(self.events,self.db,self.model,'adaptive',3200)
        records = list(vault.timeline(self.db))
        self.assertEqual(len(records),100)
        self.assertTrue(all(r[3]=='raw' for r in records[47:58]))
        self.assertTrue(any(first<=47 and last>=57 for first,last in vault.incidents(self.db)))
        self.assertEqual(list(vault.timeline(self.db, first_id=49, last_id=51)), records[49:52])
        self.assertEqual(list(vault.timeline(self.db, start_ns=records[49][1], end_ns=records[51][1])),
                         records[49:52])
        event = list(vault.read(self.events))[50]
        self.assertEqual(records[50][4],event[2:])
        self.assertTrue(any(r[3]=='pc1' for r in records))
        with sqlite3.connect(self.db) as db:
            db.execute("update events set payload=x'00' where id=50")
        with self.assertRaisesRegex(ValueError,'checksum'):
            list(vault.timeline(self.db))

    def test_budget_and_retry(self):
        vault.retain(self.events,self.db,self.model,'adaptive',0)
        self.assertTrue(all(r[3]=='lost' for r in vault.timeline(self.db)))
        with self.assertRaises(FileExistsError):
            vault.retain(self.events,self.db,self.model,'raw',400)
    def test_schema_rollback(self):
        with self.events.open('a') as f:
            f.write('100,999999999,0,nan,0,1\n')
        with self.assertRaises(ValueError):
            vault.retain(self.events,self.db,self.model,'adaptive',1000)
        self.assertFalse(self.db.exists())
    def test_metadata_checksum_and_source_gaps(self):
        rows = [r for r in vault.read(self.events) if r[0] in (1,4,5)]
        vault.retain(rows,self.db,self.model,'adaptive',100,expected=8)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(list(db.execute('select * from gaps')),[(0,0),(2,3),(6,7)])
            db.execute('update events set time_ns=time_ns+1 where id=4')
        with self.assertRaisesRegex(ValueError,'checksum'):
            list(vault.timeline(self.db))
    def test_inference(self):
        import re
        header = (Path(__file__).resolve().parents[1]/'src/weights.hpp').read_text()
        w = list(map(float,re.search(r'\{(.*?)\}',header)[1].split(',')))
        for _,_,_,x,y,p in vault.read(self.events):
            self.assertAlmostEqual(p,1/(1+math.exp(-sum(a*b for a,b in zip(w,(x,y,1))))),places=13)
if __name__ == '__main__':
    unittest.main()
