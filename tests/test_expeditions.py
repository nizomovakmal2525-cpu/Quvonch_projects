import json
import sys
import unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'animation'),str(root/'youtube')]
import saturn_import as library

class ImportTests(unittest.TestCase):
    def test_sources(self):
        self.assertEqual(library.split_source(b'mp4'),(library.SOURCE,b'mp4'))
        expected=['28398876','24e0d248','e3140372','abb6ed79','a98ff08f']
        for i,prefix in enumerate(expected,1):
            header=json.dumps(dict(expedition=i)).encode()
            source,data=library.split_source(b'QVP2'+len(header).to_bytes(4,'big')+header+b'mp4')
            self.assertEqual((source[:8],data),(prefix,b'mp4'))

    def test_invalid_source(self):
        for i in (False,True,0,6,'2',None):
            header=json.dumps(dict(expedition=i)).encode()
            with self.assertRaises(ValueError):
                library.split_source(b'QVP2'+len(header).to_bytes(4,'big')+header+b'mp4')

if __name__=='__main__':unittest.main()
