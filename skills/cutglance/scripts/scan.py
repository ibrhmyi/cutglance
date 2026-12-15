"""Local video measurements. No network or model calls."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

LIMIT = 300
WIDTH, HEIGHT = 160, 90
CAP = 60


def ff(*args, log=False):
    cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-loglevel',
           'info' if log else 'error', '-y', *map(str, args)]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors='replace')[-1400:])
    return (result.stderr if log else result.stdout).decode(errors='replace')


def probe(path):
    data = subprocess.check_output(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file',
                                    '-show_streams', '-show_format', '-of', 'json', str(path)])
    info = json.loads(data)
    streams = info['streams']
    video = next((s for s in streams if s['codec_type'] == 'video'
                  and not s['disposition'].get('attached_pic')), None)
    if not video:
        raise ValueError('Expected a video track')
    duration = float(video.get('duration') or info['format'].get('duration', 0))
    if not math.isfinite(duration) or duration < 0.5:
        raise ValueError('Need at least half a second of seekable video')
    return duration, {s['codec_type'] for s in streams}


def fit(width, height):
    return (f'scale={width}:{height}:force_original_aspect_ratio=decrease,'
            f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1')


def difference(prev, frame):
    changed = [i for i, (a, b) in enumerate(zip(prev, frame)) if abs(a - b) > 16]
    ratio = len(changed) / len(frame)
    if ratio < .006:
        return None
    event = {'change': round(ratio, 4)}
    if ratio <= .5:
        # Discard isolated compression noise at the edges of the bounding box.
        xs = sorted(i % WIDTH for i in changed)
        ys = [i // WIDTH for i in changed]
        trim = len(xs) // 50
        box = [xs[trim], ys[trim], xs[-1-trim]+1, ys[-1-trim]+1]
        if (box[2]-box[0]) * (box[3]-box[1]) < WIDTH * HEIGHT * .55:
            event['box'] = box
    return event


def changes(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-an', '-vf',
           f'fps=2,scale={WIDTH}:{HEIGHT}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
    events = {0: {'change': 0}}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        prev = proc.stdout.read(WIDTH * HEIGHT)
        index = 1
        while frame := proc.stdout.read(WIDTH * HEIGHT):
            change = difference(prev, frame)
            if change:
                events[index / 2] = change
            prev = frame
            index += 1
        if proc.wait():
            raise ValueError('Cannot decode preview')
    return events


def intervals(log, name, duration):
    start = None
    for key, val in re.findall(name + r'_(start|end):\s*([\d.e+-]+)', log):
        if key == 'start':
            start = float(val)
        elif start is not None:
            yield start, min(duration, float(val))
            start = None
    if start is not None:
        yield start, duration


def loud_sections(log, duration):
    # EBU R128 momentary loudness, one reading every 100 ms.
    start = None
    readings = re.findall(r'\bt:\s*([\d.]+).*?\bM:\s*(-?[\d.]+)', log)
    for time, level in readings + [(duration, -100)]:
        t = min(float(time), duration)
        if float(level) >= -16:
            if start is None:
                start = max(0, t - .3)
        elif start is not None:
            if t - start >= 3:
                yield start, t
            start = None


def measure(path, duration, audio):
    args = ['-i', path, '-vf', 'freezedetect=n=-76dB:d=6']
    if audio:
        args.extend(['-af', 'silencedetect=n=-42dB:d=6,ebur128=framelog=info'])
    log = ff(*args, '-f', 'null', '-', log=True)
    findings = []
    for kind, spans in [('freeze', intervals(log, 'freeze', duration)),
                        ('silence', intervals(log, 'silence', duration)),
                        ('loud', loud_sections(log, duration))]:
        for start, end in spans:
            if end > start:
                findings.append(dict(kind=kind, at=round(start, 2), end=round(end, 2)))
    return sorted(findings, key=lambda p: p['at'])


def transcript(source, work, streams, duration):
    if 'subtitle' in streams:
        try:
            text = ff('-protocol_whitelist', 'file', '-i', source, '-t', duration,
                      '-map', '0:s:0', '-f', 'srt', '-')
            if text.strip():
                return text
        except ValueError:
            pass  # Bitmap subtitles cannot be converted to text.
    model = os.environ.get('CUTGLANCE_WHISPER_MODEL')
    if 'audio' in streams and model and Path(model).is_file() and shutil.which('whisper-cli'):
        wav = work / 'speech.wav'
        ff('-i', work/'preview.mp4', '-ar', 16000, '-ac', 1, wav)
        result = subprocess.run(['whisper-cli', '-m', model, '-f', str(wav), '-osrt'],
                                stdout=subprocess.DEVNULL)
        srt = wav.with_suffix('.wav.srt')
        if not result.returncode and srt.exists():
            return srt.read_text(errors='replace')
    return ''


def sample(events, findings, speech, duration):
    cues = [60*int(m)+int(s)+int(ms)/1000 for m, s, ms in
            re.findall(r'00:(\d\d):(\d\d),(\d{3}) -->', speech)]
    picks = {0}
    ranked = sorted(events, key=lambda t: -events[t]['change'])

    def add(times, limit, gap):
        for time in times:
            if len(picks) >= limit:
                break
            t = round(time * 2) / 2
            if 0 <= t <= duration - .1 and all(abs(t-p) >= gap for p in picks):
                picks.add(t)

    add(ranked, 32, 2)
    add((f['at'] for f in findings), 40, 1)
    add(cues, 52, 1)
    add(ranked, 54, 1)
    add((i*duration/30 for i in range(1, 30)), CAP, 3)
    add(ranked, CAP, .5)
    return [{'at': t, **events.get(t, {})} for t in sorted(picks)]


def sheets(path, frames, work):
    select = '+'.join(f"eq(n\\,{int(f['at']*12)})" for f in frames)
    filters = (f"select={select},scale=640:360,"
               r"drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=22:fontcolor=white:"
               "box=1:boxcolor=black@0.88:boxborderw=5,tile=2x3:padding=4")
    ff('-i', path, '-an', '-vf', filters, '-vsync', '0', '-q:v', 2, work/'sheet-%02d.jpg')
    if len(list(work.glob('sheet-*.jpg'))) != math.ceil(len(frames)/6):
        raise ValueError('Incomplete contact sheets')


def fingerprint(path):
    st = path.stat()
    return [st.st_size, st.st_mtime_ns]


def scan(source):
    original = fingerprint(source)
    duration, streams = probe(source)
    length = min(LIMIT, duration)
    audio = 'audio' in streams
    work = Path(tempfile.mkdtemp(prefix='.cutglance-', dir=source.parent))
    try:
        preview = work/'preview.mp4'
        ff('-protocol_whitelist', 'file', '-i', source, '-t', length, '-map', '0:V:0',
           '-map', '0:a:0?', '-vf', 'fps=12,' + fit(1280, 720), '-c:v', 'libx264',
           '-preset', 'veryfast', '-crf', 21, '-pix_fmt', 'yuv420p', '-c:a', 'aac',
           '-movflags', '+faststart', preview)
        findings = measure(preview, length, audio)
        speech = transcript(source, work, streams, length)
        events = changes(preview)
        frames = sample(events, findings, speech, length)
        sheets(preview, frames, work)
        info = dict(duration=length, trimmed=duration > LIMIT, audio=audio,
                    findings=findings, frames=frames, transcript=speech)
        (work/'review.json').write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf8')
        meta = dict(source=str(source), fingerprint=original)
        (work/'local.json').write_text(json.dumps(meta), encoding='utf8')
        return work
    except BaseException:
        shutil.rmtree(work)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('video', type=Path)
    args = parser.parse_args()
    print(scan(args.video.resolve(strict=True)))
