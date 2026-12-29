import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'renderlab'))
import resources as limits

class ThermalTests(unittest.TestCase):
    def test_hysteresis(self):
        for mode in (limits.BALANCED,limits.ULTRA):
            self.assertEqual(limits.thermal(mode,mode.warm-1,False),'normal')
            self.assertEqual(limits.thermal(mode,mode.warm,False),'slow')
            self.assertEqual(limits.thermal(mode,mode.stop,False),'cool')
            self.assertEqual(limits.thermal(mode,mode.resume+1,True),'cool')
            self.assertEqual(limits.thermal(mode,mode.resume,True),'normal')

    def test_sensor(self):
        result='Other GPU, 42, 0, 150\nNVIDIA GeForce RTX 3050 6GB Laptop GPU, 81, 99, 4240'
        with patch.object(limits.subprocess,'check_output',return_value=result):
            self.assertEqual(limits.sensor()['temp'],81)

    def test_signal_loss(self):
        with tempfile.TemporaryDirectory() as temp:
            m=limits.Monitor(Path(temp),limits.BALANCED)
            with patch.object(limits,'sensor',side_effect=[{'temp':80},{},{},{},{}]):
                for _ in range(4):
                    m.tick()
                    self.assertEqual(json.loads(m.path.read_text())['state'],'cool')
                self.assertEqual(m.pauses,1)
                with self.assertRaises(RuntimeError):m.tick()

    def test_threads(self):
        with patch.object(limits.os,'cpu_count',return_value=12):
            self.assertEqual(limits.BALANCED.threads(),4)
            self.assertEqual(limits.ULTRA.threads(),7)

if __name__=='__main__':unittest.main()
