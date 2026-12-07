"""Reserve a clear corner and reveal a proof connection only after source motion."""
import json
import re
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CONNECTIONS = json.loads((ROOT / 'powerpoint/checkpoint_connections.json').read_text())
SIZE = (1920, 1080)
CONTENT_SIZE = (1440, 810)
CONTENT_ORIGIN = (24, 135)
RAIL_X, RAIL_Y, RAIL_WIDTH = 1505, 110, 365
FADE_FRAMES = 12
READING_FRAMES = 75
DOT_BOX = (1860, 30, 1872, 42)
# These final holds come from the authored still() calls in scenes.py.
# All other listed checkpoints finish with at least three seconds of stillness.
SHORT_FINAL_HOLDS = {
    '03a_jagged': 1.5, '04_koch': .25, '04b_osgood_distinction': 2,
    '05_challenge': 2, '08_circle_integer': 2, '09b_circle_use': 1.5,
    '13a_projection_inverse': 0,
    '14_two_punctures': 2, '15_retraction_in_motion': 0,
    '21_trivial_intersection': 0,
    '07_proof_route': 3, '07a_tools_preview': 3,
    '14a_arbitrary_punctures': 3.25, '16_group_chain': 2,
    '19_union': 3, '19a_combined_facts': 1.8,
    '17b_combined_tools': 3.9,
    '27_winding_inside': 2, '28_winding_outside': 2, '29a_motion_planning': 0,
}


def cue_timing(checkpoint, source_frames):
    if not CONNECTIONS[checkpoint]:
        return source_frames, source_frames
    # Leave a 0.1 second margin after the final authored motion.
    available = round(max(0, SHORT_FINAL_HOLDS.get(checkpoint, 3) - .1) * 30)
    start = source_frames - min(available, FADE_FRAMES + READING_FRAMES)
    return start, max(source_frames, start + FADE_FRAMES + READING_FRAMES)

FONT = ImageFont.truetype(str(ROOT / 'fonts/cmunrm.otf'), 36)
# CMU Serif lacks some mathematical symbols; use the system's serif math glyphs.
MATH_FONT = ImageFont.truetype('/System/Library/Fonts/Supplemental/STIXTwoMath.otf', 36)
MISSING = bytes(FONT.getmask(chr(0x10ffff)))
MATH_MISSING = bytes(MATH_FONT.getmask(chr(0x10ffff)))


@lru_cache(maxsize=None)
def face(char):
    if bytes(FONT.getmask(char)) != MISSING:
        return FONT
    assert bytes(MATH_FONT.getmask(char)) != MATH_MISSING, repr(char)
    return MATH_FONT


def runs(text):
    result = []
    for char in text:
        font = face(char)
        if result and result[-1][1] is font:
            result[-1] = (result[-1][0] + char, font)
        else:
            result.append((char, font))
    return result


def width(text):
    return sum(font.getlength(run) for run, font in runs(text))


def wrap(text):
    lines, line = [], ''
    text = re.sub(r'π₁\([^)]*\)|[UV] [∩∪] [UV]|S² − (?:C|\{p,q\})', lambda m: m.group().replace(' ', '\u00a0'), text)
    for word in text.split(' '):
        candidate = (line + ' ' + word).strip()
        if line and width(candidate) > RAIL_WIDTH:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    assert all(width(line) <= RAIL_WIDTH for line in lines), text
    return lines


def compose(source):
    canvas = Image.new('RGB', SIZE, 'black')
    canvas.paste(source.resize(CONTENT_SIZE, Image.Resampling.LANCZOS), CONTENT_ORIGIN)
    return canvas


def connection_frame(canvas, checkpoint):
    result = canvas.copy()
    draw = ImageDraw.Draw(result)
    entries = CONNECTIONS[checkpoint]
    y = RAIL_Y
    for i, entry in enumerate(entries):
        for line in wrap(entry):
            x = RAIL_X
            for run, font in runs(line):
                draw.text((x, y + 34), run, font=font, fill='#5CD0B3' if i == 0 else '#EEEEEE', anchor='ls')
                x += font.getlength(run)
            y += 46
        y += 20
    assert y < 850, (checkpoint, y)
    return result


def completed(canvas, checkpoint):
    result = connection_frame(canvas, checkpoint)
    ImageDraw.Draw(result).ellipse(DOT_BOX, fill='white')
    return result


def phase_frame(canvas, checkpoint, number, list_start, dot_start):
    result = canvas
    if CONNECTIONS[checkpoint] and number >= list_start:
        alpha = min(1, (number - list_start + 1) / FADE_FRAMES)
        alpha = alpha * alpha * (3 - 2 * alpha)
        result = Image.blend(canvas, connection_frame(canvas, checkpoint), alpha)
    if number >= dot_start:
        final = result.copy()
        ImageDraw.Draw(final).ellipse(DOT_BOX, fill='white')
        alpha = min(1, (number - dot_start + 1) / FADE_FRAMES)
        result = Image.blend(result, final, alpha * alpha * (3 - 2 * alpha))
    return result


def preview():
    records = json.loads((ROOT / 'artifacts/checkpoints.json').read_text())
    out = ROOT / 'artifacts/completion-preview'
    out.mkdir(exist_ok=True)
    assert set(CONNECTIONS) == {r['checkpoint'] for r in records}
    for r in records:
        # The source keyframe is independent of previous checkpoint builds.
        source_path = ROOT / 'artifacts/stills' / (r['checkpoint'] + '.png')
        if source_path.exists():
            source = Image.open(source_path).convert('RGB')
        else:
            import av
            with av.open(str(ROOT / 'media/videos/scenes/1080p30' / (r['chapter'] + '.mp4'))) as movie:
                for frame in movie.decode(video=0):
                    source = frame.to_image()
        completed(compose(source), r['checkpoint']).save(out / (r['scene'] + '.png'))
    print('Previewed all', len(records), 'completion layouts')


if __name__ == '__main__':
    preview()
