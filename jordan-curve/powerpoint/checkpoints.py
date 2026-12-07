"""Split each chapter at its authored explanation frames for manual slide pacing."""
import json
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
import av
import numpy as np
from completion import CONNECTIONS, FADE_FRAMES, READING_FRAMES, RAIL_X, DOT_BOX, compose, cue_timing, phase_frame

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/checkpoints'
FPS = 30


def split_chapter(chapter):
    source = ROOT / 'media/videos/scenes/1080p30' / (chapter['scene'] + '.mp4')
    markers = json.loads((ROOT / 'artifacts/stills' / (chapter['scene'] + '.json')).read_text())
    with av.open(str(source)) as movie:
        total = movie.streams.video[0].frames
        assert abs(float(movie.streams.video[0].average_rate) - FPS) < .05
    cuts = [(name, min(total, round(t * FPS))) for name, t in sorted(markers.items(), key=lambda p: p[1])]
    if total - cuts[-1][1] > 2:
        cuts.append((chapter['scene'] + '_transition', total))
    else:
        cuts[-1] = (cuts[-1][0], total)
    assert all(end > start for start, end in zip([0] + [n for _, n in cuts[:-1]], [n for _, n in cuts]))
    records, start, cursor = [], 0, 0
    with av.open(str(source)) as movie:
        frames = iter(movie.decode(video=0))
        for index, (name, end) in enumerate(cuts, 1):
            stem = chapter['scene'] + f'_{index:02d}'
            clip = OUT / (stem + '.tmp.mp4')
            list_start, dot_start = cue_timing(name, end - start)
            with av.open(str(clip), 'w', options={'movflags': '+faststart'}) as output:
                stream = output.add_stream('libx264', rate=FPS)
                stream.width, stream.height, stream.pix_fmt = 1920, 1080, 'yuv420p'
                stream.codec_context.time_base = Fraction(1, FPS)
                stream.codec_context.thread_count = 2
                stream.options = {'crf': '18', 'preset': 'veryfast'}
                reading_reference = None
                for number in range(end - start):
                    canvas = compose(next(frames).to_image())
                    if CONNECTIONS[name] and number >= list_start:
                        still_pixels = np.asarray(canvas, dtype=np.int16)
                        if reading_reference is None:
                            reading_reference = still_pixels
                        difference = np.abs(still_pixels - reading_reference)
                        assert difference.mean() < .15 and difference.max() < 32, (stem, 'source motion during connection list', number)
                    frame = av.VideoFrame.from_image(phase_frame(canvas, name, number, list_start, dot_start))
                    frame.pts, frame.time_base = number, Fraction(1, FPS)
                    for packet in stream.encode(frame):
                        output.mux(packet)
                    cursor += 1
                # Hold the final geometry for reading, then reveal the separate readiness dot.
                for number in range(end - start, dot_start + FADE_FRAMES):
                    frame = av.VideoFrame.from_image(phase_frame(canvas, name, number, list_start, dot_start))
                    frame.pts, frame.time_base = number, Fraction(1, FPS)
                    for packet in stream.encode(frame):
                        output.mux(packet)
                for packet in stream.encode():
                    output.mux(packet)
            # Decode the delivered clip, checking both timing and the actual stopping frame.
            count, previous, last = 0, -1, None
            with av.open(str(clip)) as check:
                for last in check.decode(video=0):
                    assert last.time > previous
                    previous = last.time
                    pixels = last.to_ndarray(format='rgb24')
                    if count < list_start:
                        assert pixels[:, RAIL_X:].max() <= 3, (stem, 'premature connection list', count)
                    if count < dot_start:
                        assert pixels[:80, RAIL_X:].max() <= 3, (stem, 'premature readiness dot', count)
                    if CONNECTIONS[name] and list_start + FADE_FRAMES <= count < dot_start:
                        assert pixels[100:, RAIL_X:].max() > 200, (stem, 'list missing during reading pause', count)
                    if count == 0:
                        last.to_image().save(OUT / (stem + '_start.png'))
                    count += 1
            assert count == dot_start + FADE_FRAMES, (stem, count, dot_start)
            assert dot_start >= end - start
            if CONNECTIONS[name]:
                assert dot_start - list_start - FADE_FRAMES >= READING_FRAMES
            assert pixels[DOT_BOX[1]:DOT_BOX[3], DOT_BOX[0]:DOT_BOX[2]].max() > 200, (stem, 'missing readiness dot')
            clip = clip.replace(OUT / (stem + '.mp4'))
            assert last is not None
            last.to_image().save(OUT / (stem + '.png'))
            records.append(dict(scene=stem, chapter=chapter['scene'], title=chapter['title'], checkpoint=name,
                                poster=f'artifacts/checkpoints/{stem}_start.png', movie=f'artifacts/checkpoints/{stem}.mp4',
                                seconds=count / FPS, frames=count, source_start_frame=start, source_end_frame=end,
                                completion_start_frame=dot_start, completion_fade_frames=FADE_FRAMES,
                                connection_start_frame=list_start, source_frames=end-start,
                                reading_frames=dot_start-list_start-FADE_FRAMES if CONNECTIONS[name] else 0,
                                connection=CONNECTIONS[name]))
            start = end
    assert cursor == total, (chapter['scene'], cursor, total)
    print(f"{chapter['scene']}: {len(records)} checkpoints, {cursor} frames", flush=True)
    return records


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chapters = json.loads((ROOT / 'artifacts/chapters.json').read_text())
    with ThreadPoolExecutor(max_workers=4) as workers:
        records = [r for group in workers.map(split_chapter, chapters) for r in group]
    assert len({r['scene'] for r in records}) == len(records)
    assert {r['chapter'] for r in records} == {c['scene'] for c in chapters}
    assert {r['checkpoint'] for r in records} == set(CONNECTIONS)
    (ROOT / 'artifacts/checkpoints.json').write_text(json.dumps(records, indent=2) + '\n')
    print(f"Validated {len(records)} clips, {sum(r['frames'] for r in records)} frames", flush=True)


if __name__ == '__main__':
    main()
