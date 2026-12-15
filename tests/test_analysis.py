import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/cutglance/scripts'))
import scan
import validate


class Analysis(unittest.TestCase):
    def test_change_geometry(self):
        empty = bytes(160*90)
        cursor = bytearray(empty)
        cursor[:24] = [255]*24
        self.assertIsNone(scan.difference(empty, cursor))
        card = bytearray(empty)
        for y in range(30, 45):
            card[y*160+12:y*160+40] = [255]*28
        self.assertEqual(scan.difference(empty, card)['box'], [12, 30, 40, 45])
        self.assertNotIn('box', scan.difference(empty, bytes([255])*len(empty)))

    def test_sample_limit(self):
        events = {i/2: {'change': i/601} for i in range(600)}
        frames = scan.sample(events, [], '', 300)
        self.assertLessEqual(len(frames), 60)
        self.assertEqual(frames[-1]['at'], 299.5)
        self.assertEqual(frames[0]['at'], 0)

    def test_open_interval_reaches_end(self):
        self.assertEqual(list(scan.intervals('silence_start: 5', 'silence', 20)), [(5, 20)])

    def test_bad_notes(self):
        review = dict(duration=10, frames=[{'at': 2}], findings=[])
        good = dict(kind='pick', at=2, reason='Shows recovered sales',
                    evidence='Revenue jumps to $516', caption='Find missing revenue')
        bad = [dict(good, at=t) for t in [-1, 0, 10, True, None, [], float('nan')]]
        bad += [dict(good, evidence=s) for s in ['', None, 'The screen looks great']]
        bad += [None, {}, dict(good, caption='x'*53), dict(good, kind=[])]
        self.assertEqual(validate.validate(bad, review), [])
        result = validate.validate([dict(good, box=[1, 2, 3, 4]), good], review)
        self.assertEqual(result, [dict(good, transition=False)])
