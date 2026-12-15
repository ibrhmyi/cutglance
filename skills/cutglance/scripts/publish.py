"""Produce the three portable review files beside the source."""
import argparse
import base64
import html
import json
import os
from pathlib import Path
import re
import tempfile

from cut import plan, render
from scan import fingerprint
from validate import check, read


MEASURES = {
    'freeze': ('Still screen', 'The picture stayed nearly identical.'),
    'silence': ('Silence', 'Audio stayed below −42 dB.'),
    'loud': ('Loud passage', 'Sustained level above −16 LUFS may mask speech.'),
}


def clock(time):
    minutes, seconds = divmod(round(time * 100), 6000)
    return f'{minutes:02}:{seconds/100:05.2f}'.rstrip('0').rstrip('.')


def summarize(source, review, notes):
    plan(notes, review)
    items = list(notes)
    for finding in review['findings']:
        title, reason = MEASURES[finding['kind']]
        span = finding['end'] - finding['at']
        items.append({**finding, 'caption': title, 'reason': reason,
                      'evidence': f'{span:.1f} seconds · measured by FFmpeg'})
    details = ['First 5 minutes only' if review['trimmed'] else 'Full video']
    details.append(clock(review['duration']))
    if not review['audio']:
        details.append('No audio')
    if review['transcript']:
        details.append('Timed transcript')
    elif review['audio']:
        details.append('No transcript')
    return dict(name=source.name, duration=review['duration'], status='  ·  '.join(details),
                items=sorted(items, key=lambda note: note['at']))


def escape(text):
    return re.sub(r'([\\*_\[\]#\x60])', r'\\\1', html.escape(text))


def markdown(data):
    lines = ['# ' + escape(data['name']), '', data['status'], '']
    for note in data['items']:
        title = escape(note.get('caption', 'Viewer issue'))
        label = clock(note['at'])
        if 'end' in note:
            label += '–' + clock(note['end'])
        if note['kind'] == 'pick':
            title = 'Keep · ' + title
        lines.extend([f'## {label} · {title}', '', escape(note['evidence']), '',
                      escape(note['reason']), ''])
        if 'start' in note:
            lines.extend([f"Cut from {clock(note['start'])} to {clock(note['stop'])}", ''])
    if not data['items']:
        lines.append('No supported observations.')
    return '\n'.join(lines)


def report(stage, work, data):
    template = Path(__file__).with_name('report.html').read_text(encoding='utf8')
    before, after = template.split('@@VIDEO@@')
    payload = json.dumps(data).replace('<', '\\u003c')
    with (stage/'report.html').open('wb') as out, (work/'preview.mp4').open('rb') as video:
        out.write(before.encode())
        while chunk := video.read(3*65536):
            out.write(base64.b64encode(chunk))
        out.write(after.replace('@@DATA@@', payload).encode())


def publish(work):
    review, notes = check(work)
    meta = read(work/'local.json')
    source = Path(meta['source'])
    if source.parent != work.parent or fingerprint(source) != meta['fingerprint']:
        raise ValueError('The source changed or moved. Scan it again.')
    data = summarize(source, review, notes)
    picks = [n for n in notes if n['kind'] == 'pick']
    names = ['report.html', 'notes.md']
    if picks:
        names.append('cut.mp4')
    else:
        print('No supported picks. Skipping cut.')
    for name in names:
        if (source.parent/name).exists():
            raise FileExistsError(f'Move the existing {name} before publishing.')
    # Finish encoding before publishing any files. Exclusive links prevent
    # concurrent runs from replacing one another or overwriting user data.
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        report(stage, work, data)
        (stage/'notes.md').write_text(markdown(data), encoding='utf8')
        if picks:
            render(source, stage, picks, review['audio'])
        created = []
        try:
            for name in names:
                dest = source.parent/name
                os.link(stage/name, dest)
                created.append(dest)
        except BaseException:
            for path in created:
                if path.exists() and path.samefile(stage/path.name):
                    path.unlink()
            raise
    print(data['status'])
    print(*names, sep='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('work', type=Path)
    publish(parser.parse_args().work.resolve(strict=True))
