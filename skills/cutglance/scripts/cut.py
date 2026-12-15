"""Choose source intervals and build a captioned 16:9 edit."""
import subprocess

from scan import fit, WIDTH, HEIGHT


def plan(notes, review):
    picks = [n for n in notes if n['kind'] == 'pick']
    if not picks:
        return
    duration = review['duration']
    boxes = {f['at']: f.get('box') for f in review['frames']}
    obstacles = [n for n in notes + review['findings']
                 if n['kind'] in ('problem', 'freeze', 'loud')]
    target = 45 / len(picks)
    anchors = [n['at'] for n in picks]
    # Reserve a little context before each reveal, shared boundaries for close picks.
    edges = [0] + [b-min(1.25, (b-a)/4) for a, b in zip(anchors, anchors[1:])] + [duration]
    for i, pick in enumerate(picks):
        at = pick['at']
        left, right = edges[i:i+2]
        for issue in obstacles:
            if issue['at'] > at:
                right = min(right, issue['at'])
            elif issue.get('end', duration+1) <= at:
                left = max(left, issue['end'])
        start = max(left, at - min(1.25, target/4))
        pick['start'] = round(start, 3)
        pick['stop'] = round(min(start + target, right), 3)
        if boxes.get(at) and not pick['transition']:
            pick['crop'] = crop(boxes[at])


def crop(box):
    x1, y1, x2, y2 = box
    fraction = max(.75, (x2-x1)/WIDTH + .08, (y2-y1)/HEIGHT + .12)
    # 32×18 blocks keep both dimensions even at 16:9.
    blocks = min(60, round(fraction * 60))
    w, h = blocks*32, blocks*18
    x = max(0, min(1920-w, (x1+x2)*6 - w//2))
    y = max(0, min(1080-h, (y1+y2)*6 - h//2))
    return [w, h, x, y]


def render(source, stage, picks, audio):
    parts = []
    for i, pick in enumerate(picks):
        caption = f'caption{i}.txt'
        (stage/caption).write_text(pick['caption'], encoding='utf8')
        filters = ['fps=30', fit(1920, 1080)]
        if 'crop' in pick:
            filters += ['crop=' + ':'.join(map(str, pick['crop'])), 'scale=1920:1080']
        delay = pick['at'] - pick['start']
        size = min(56, 2100 // len(pick['caption']))
        filters += ['setsar=1', 'format=yuv420p',
                    f'drawtext=textfile={caption}:expansion=none:font=Sans:fontsize={size}:'
                    'fontcolor=white:box=1:boxcolor=0x111819@0.93:boxborderw=22:'
                    f"x=(w-text_w)/2:y=h-105-text_h/2:enable='gte(t,{delay:.3f})'"]
        name = f'part{i}.mp4'
        duration = pick['stop'] - pick['start']
        cmd = ['ffmpeg', '-v', 'error', '-nostdin', '-protocol_whitelist', 'file',
               '-ss', str(pick['start']), '-i', str(source), '-t', str(duration),
               '-map', '0:V:0', '-vf', ','.join(filters), '-c:v', 'libx264',
               '-crf', '18', '-preset', 'veryfast', '-map_metadata', '-1']
        if audio:
            cmd.extend(['-map', '0:a:0', '-af', 'aresample=48000:async=1:first_pts=0,apad',
                        '-c:a', 'aac', '-b:a', '160k'])
        subprocess.run(cmd + [name], check=True, cwd=stage)
        parts.append(f'file {name}\n')
    (stage/'parts.txt').write_text(''.join(parts), encoding='ascii')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'concat', '-i', 'parts.txt',
                    '-c', 'copy', '-movflags', '+faststart', 'cut.mp4'], cwd=stage, check=True)
