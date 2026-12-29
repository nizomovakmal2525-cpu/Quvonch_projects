import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'renderlab'))
from max_frames import inventory,gaps,choose,image_bytes
from make_exp import scene

class MaxTests(unittest.TestCase):
    def test_holes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            data=b'\xff\xd8'+bytes(4096)+b'\xff\xd9'
            for n in (0,1,4,7):(folder/f'{n:04}.jpg').write_bytes(data)
            (folder/'0003.jpg').write_bytes(data[:-2])
            done=inventory(folder,9)
            self.assertEqual(list(gaps(done,9)),[(2,3),(5,6),(8,8)])
            self.assertEqual(next(folder.glob('0003.partial-*')).read_bytes(),data[:-2])
            self.assertEqual(inventory(folder,9),done)
            for n in done:self.assertEqual((folder/f'{n:04}.jpg').read_bytes(),data)
            self.assertFalse(list(gaps(done,2)))

    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'shot.jpg'
            def sample(comment,scan):
                path.write_bytes(b'\xff\xd8\xff\xfe\x00\x03'+comment+b'\xff\xda\x00\x02'+scan+b'\xff\xd9')
                return image_bytes(path)
            self.assertEqual(sample(b'a',b'x'),sample(b'b',b'x'))
            self.assertNotEqual(sample(b'a',b'x'),sample(b'a',b'y'))

    def test_no_quality_trade(self):
        control=dict(mode='original',normal=True,identical=True,mean=1,median=1)
        candidate=dict(control,mode='cache',mean=.9,median=.8)
        self.assertEqual(choose([control,candidate]),'cache')
        for issue in [dict(normal=False),dict(identical=False),dict(mean=.98),dict(median=.98)]:
            self.assertEqual(choose([control,{**candidate,**issue}]),'original')

    def test_package(self):
        import os
        before=os.getcwd()
        try:
            os.chdir(Path(__file__).resolve().parents[1]/'renderlab')
            source=scene()
            compile(source,'saturn_scene.py','exec')
            for token in ('(1920,1080)','else 12','denoising_use_gpu=True','use_persistent_data=True','use_overwrite=False'):
                self.assertIn(token,source)
        finally:os.chdir(before)

if __name__=='__main__':unittest.main()
