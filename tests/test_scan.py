import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/cutglance/scripts'))
import scan


class Media(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.video = Path(tmp.name)/"customer's walkthrough.mp4"

    def test_audio_measurements_and_subtitles(self):
        srt = self.video.with_suffix('.srt')
        srt.write_text('1\n00:00:01,000 --> 00:00:02,000\nOpen the book\n')
        scan.ff('-f', 'lavfi', '-i', 'color=black:s=320x180:r=12:d=12',
                '-f', 'lavfi', '-i', 'sine=frequency=440:duration=4',
                '-i', srt, '-af', 'volume=4,apad=pad_dur=8',
                '-c:s', 'mov_text', self.video)
        work = scan.scan(self.video)
        review = json.loads((work/'review.json').read_text())
        self.assertIn('Open the book', review['transcript'])
        self.assertEqual({f['kind'] for f in review['findings']}, {'loud', 'silence', 'freeze'})
        self.assertTrue((work/'sheet-01.jpg').exists())
