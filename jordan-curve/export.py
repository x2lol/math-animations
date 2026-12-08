"""Build the chapter player and PDF from rendered scenes. Run after Manim."""
import json
import av
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parent
CHAPTERS = [('Opening', 'Opening and history', 15, 'A', ['01_title', '02_history']),
    ('JordanStatement', 'The Jordan Curve Theorem', 40, 'A', ['03_simple_closed_curve', '06a_formal_theorem', '06_jordan_statement']),
    ('KochMotivation', 'Examples and proof route', 35, 'A', ['04_examples', '07_proof_route']),
    ('ProofTools', 'The fundamental group needed in the proof', 40, 'A', ['16a_punctured_plane', '16_group_chain']),
    ('JordanSeparation', 'At least two components', 20, 'A', ['16_separation_theorem']),
    ('ArcNonseparation', 'Paths in arc complements', 25, 'A', ['17_arc_nonseparation']),
    ('LoopTheorem', 'Meaning of Theorem 63.1', 105, 'A', ['20d_overlap_hypotheses', '20b_overlap_a', '20c_overlap_c']),
    ('TwoArcs', 'Step 1: proof setup', 55, 'A', ['18_intersection', '19_union', '19a_combined_facts']),
    ('NoThirdComponent', 'Step 1: precisely two components', 185, 'B', ['20_three_components', '20_paths_f', '20_paths_g', '21_nontrivial_f', '21_nontrivial_g', '22_common_powers', '22_integer_contradiction', '22a_exactly_two']),
    ('CommonBoundary', 'Step 2: common boundary', 120, 'B', ['22b_boundary_homework', '23_short_arc', '24_boundary_crossing', '25_closed_boundary', '26_common_boundary']),
    ('ComplexAnalysis', 'Application: complex analysis', 45, 'B', ['29_complex_analysis']),
    ('GraphicsApplication', 'Application: graphics', 35, 'B', ['29_graphics']),
    ('RoboticsApplication', 'Application: robotics', 35, 'B', ['29_robotics']),
    ('SegmentationApplication', 'Application: image segmentation', 35, 'B', ['29_segmentation']),
    ('Closing', 'References and animation credit', 10, 'B', ['30_closing'])]
assert sum(c[2] for c in CHAPTERS) == 800


def main():
    output=ROOT/'artifacts';output.mkdir(exist_ok=True)
    for scene,_,_,_,stills in CHAPTERS:
        timing_path=output/f'stills/{scene}.json'
        if timing_path.exists():
            timestamps=json.loads(timing_path.read_text())
            with av.open(str(ROOT/f'media/videos/scenes/1080p30/{scene}.mp4')) as movie:
                duration=float(movie.streams.video[0].duration*movie.streams.video[0].time_base)
                targets=sorted((min(max(0,t-.08),duration-.05),name) for name,t in timestamps.items())
                index=0
                for frame in movie.decode(video=0):
                    while index<len(targets) and frame.time>=targets[index][0]:
                        frame.to_image().save(output/f'stills/{targets[index][1]}.png');index+=1
                    if index==len(targets):break
                assert index==len(targets),(scene,targets[index:])
        assert (ROOT/f'media/videos/scenes/1080p30/{scene}.mp4').is_file(),scene
        for still in stills:
            assert (output/f'stills/{still}.png').is_file(),still
    pdf=Canvas(str(output/'Jordan-Curve-Presentation.pdf'),pagesize=(960,540))
    pdf.setTitle('The Jordan Curve Theorem')
    credits=ROOT/'credits.json'
    pdf.setAuthor(json.loads(credits.read_text())['presenters'] if credits.exists() else 'Bilol Abdilxayev')
    pages=0
    for scene,title,budget,speaker,stills in CHAPTERS:
        for i,still in enumerate(stills):
            if i==0:
                pdf.bookmarkPage(scene)
                pdf.addOutlineEntry(title,scene,level=0)
            pdf.drawImage(ImageReader(str(output/f'stills/{still}.png')),0,0,width=960,height=540)
            pdf.showPage();pages+=1
    pdf.save()
    data=[dict(scene=c[0],title=c[1],budget=c[2],speaker=c[3],poster=c[4][0]) for c in CHAPTERS]
    for chapter in data:
        with av.open(str(ROOT / 'media/videos/scenes/1080p30' / (chapter['scene'] + '.mp4'))) as movie:
            stream = movie.streams.video[0]
            chapter['seconds'] = float(stream.duration * stream.time_base)
    (output/'chapters.json').write_text(json.dumps(data,indent=2)+'\n')
    html='''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Jordan Curve Theorem</title>
<style>
@font-face{font-family:CMU;src:url('../fonts/cmunrm.otf')}
*{box-sizing:border-box}body{margin:0;background:#000;color:#fff;font-family:CMU,serif}
main{max-width:1600px;margin:auto;padding:12px}video{display:block;width:100%;max-height:calc(100vh - 110px);aspect-ratio:16/9;background:#000}
nav{display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:12px 0}button,select{font:inherit;font-size:18px;background:#101010;color:white;border:1px solid #666;padding:7px 12px;border-radius:4px}button:focus-visible,select:focus-visible{outline:2px solid #58C4DD}button:disabled{opacity:.35}small{color:#aaa;font-size:15px}#error{color:#FC6255}
</style>
<main><video id="video" controls preload="metadata" playsinline aria-label="Jordan Curve Theorem animation"></video>
<nav><button id="prev" aria-label="Previous chapter">←</button><label for="chapter">Chapter</label><select id="chapter"></select><button id="next" aria-label="Next chapter">→</button><span id="budget"></span><button id="full">Full screen</button></nav>
<small>Space: play or pause · Left and right arrows: chapters · Each chapter stops for live narration</small><p id="error" role="alert"></p></main>
<script>
const chapters=__CHAPTERS__;
const video=document.querySelector('#video'), select=document.querySelector('#chapter');
chapters.forEach((c,i)=>select.add(new Option(`${i+1}. ${c.title}`,i)));
let index=0;
function load(i){index=Math.max(0,Math.min(chapters.length-1,i));const c=chapters[index];video.pause();video.src=`../media/videos/scenes/1080p30/${c.scene}.mp4`;video.poster=`stills/${c.poster}.png`;select.value=index;document.querySelector('#budget').textContent=`Part ${c.speaker} · ${Math.floor(c.budget/60)}:${String(c.budget%60).padStart(2,'0')} including narration`;document.querySelector('#prev').disabled=index===0;document.querySelector('#next').disabled=index===chapters.length-1;document.querySelector('#error').textContent='';}
select.onchange=()=>load(Number(select.value));document.querySelector('#prev').onclick=()=>load(index-1);document.querySelector('#next').onclick=()=>load(index+1);
document.querySelector('#full').onclick=()=>video.requestFullscreen().catch(()=>{document.querySelector('#error').textContent='Use the video player full screen control.'});
video.onerror=()=>{document.querySelector('#error').textContent='Video unavailable. Keep this player beside the project media folder.'};
document.addEventListener('keydown',event=>{if(['SELECT','BUTTON','VIDEO'].includes(document.activeElement.tagName))return;if(event.code==='Space'){event.preventDefault();video.paused?video.play().catch(()=>{}):video.pause();}if(event.code==='ArrowRight'){event.preventDefault();load(index+1);}if(event.code==='ArrowLeft'){event.preventDefault();load(index-1);}});
load(0);
</script></html>'''.replace('__CHAPTERS__',json.dumps(data))
    (output/'play.html').write_text(html)
    print(f'Exported {pages} PDF pages and {len(CHAPTERS)} video chapters.')

if __name__=='__main__':main()
