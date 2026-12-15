import base64
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/cutglance/scripts'))
import cut
import publish
import scan


class Export(unittest.TestCase):
    def test_wait_and_zoom(self):
        notes = [dict(kind='problem', at=20, end=35),
                 dict(kind='pick', at=35, transition=False),
                 dict(kind='pick', at=66, transition=True)]
        frames = [dict(at=t, box=[10, 50, 25, 60]) for t in (35, 66)]
        cut.plan(notes, dict(frames=frames, duration=110, findings=[]))
        self.assertEqual(notes[1]['start'], 35)
        self.assertIn('crop', notes[1])
        self.assertNotIn('crop', notes[2])
        self.assertEqual(sum(n['stop']-n['start'] for n in notes[1:]), 45)

    def test_silent_portable_report(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(scan, 'LIMIT', 2):
            root = Path(folder)
            source = root/'Portrait 2026.mp4'
            scan.ff('-f', 'lavfi', '-i', 'color=navy:s=180x320:r=15:d=4', source)
            work = scan.scan(source)
            notes = [dict(kind='pick', at=0, caption="It's 100% ready",
                          evidence='Blue panel shows 123 </script>', reason='New item')]
            (work/'notes.json').write_text(json.dumps(notes))
            publish.publish(work)
            page = (root/'report.html').read_text()
            self.assertIn('First 5 minutes only', page)
            self.assertIn('First 5 minutes only', (root/'notes.md').read_text())
            self.assertNotIn('123 </script>', page)
            payload = re.search('base64,([^"]+)', page).group(1)
            self.assertEqual(base64.b64decode(payload), (work/'preview.mp4').read_bytes())
            seconds, streams = scan.probe(root/'cut.mp4')
            self.assertAlmostEqual(seconds, 2, delta=.1)
            self.assertEqual(streams, {'video'})
            with self.assertRaises(FileExistsError):
                publish.publish(work)
