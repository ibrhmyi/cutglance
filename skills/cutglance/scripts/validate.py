"""Filter editorial notes against the frames the host actually received."""
import argparse
import json
import math
from pathlib import Path
import re


def words(value):
    return set(re.findall(r'[^\W_]+', value.lower()))


def clean(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        return ''
    return ' '.join(value.split())


def evidence_ok(text):
    vague = words('a an the and is or in on it to of for at with this that appears '
                  'user can see hear audio video screen shown shows demo looks good great '
                  'nice moment there here change changed text too confusing clear unclear '
                  'something happens product feature button gets viewer loading slow '
                  'more faster make better keep drop should very interface ui')
    anchors = words('pointer cursor spinner bar bars chart panel card left right top bottom '
                    'above below under beside behind over middle corner header footer '
                    'sidebar dialog rows button link menu logo heading title field panel '
                    'terminal window table tab red green blue orange white black yellow '
                    'purple gray amber pink icon label file counter timer graph '
                    'narrator narration voice music loudness silence speech volume')
    tokens = words(text)
    has_detail = re.search(r'\d|[“"‘][^”"’]{2,}[”"’]', text) or tokens & anchors
    return bool(has_detail) and len(text) >= 16 and len(tokens - vague) >= 2


def valid_time(t, duration):
    return type(t) in (int, float) and 0 <= t < duration and math.isfinite(t)


def validate(data, review):
    if not isinstance(data, list):
        raise ValueError('Expected a JSON array')
    frames = {frame['at'] for frame in review['frames']}
    times = frames | {item['at'] for item in review['findings']}
    notes = []
    seen = set()
    for raw in data:
        if not isinstance(raw, dict):
            continue
        at, kind = raw.get('at'), raw.get('kind')
        if kind not in ('pick', 'problem') or not valid_time(at, review['duration']):
            continue
        if at not in times or (kind, at) in seen:
            continue
        evidence = clean(raw.get('evidence'), 360)
        reason = clean(raw.get('reason'), 360)
        if not evidence_ok(evidence) or not reason:
            continue
        note = dict(kind=kind, at=at, evidence=evidence, reason=reason)
        if kind == 'pick':
            caption = clean(raw.get('caption'), 52)
            if not caption or at not in frames:
                continue
            note['caption'] = caption
            note['transition'] = raw.get('transition') is True
        elif valid_time(raw.get('end'), review['duration'] + .001) and at < raw['end']:
            note['end'] = raw['end']
        seen.add((kind, at))
        notes.append(note)
    return sorted(notes, key=lambda x: x['at'])


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def check(work):
    review = read(work/'review.json')
    raw = read(work/'notes.json')
    notes = validate(raw, review)
    (work/'accepted.json').write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding='utf8')
    print(f"{len(notes)} accepted, {len(raw)-len(notes)} dropped")
    return review, notes


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('work', type=Path)
    check(parser.parse_args().work)
