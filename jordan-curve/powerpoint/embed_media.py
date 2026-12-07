"""Add embedded MP4 playback to Artifact Tool poster slides using OOXML."""
import json, hashlib, zipfile, sys
from pathlib import Path
from xml.etree import ElementTree as E
ROOT=Path(sys.argv[1])
BUILD=Path(sys.argv[2])
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','p14':'http://schemas.microsoft.com/office/powerpoint/2010/main'}
for prefix,uri in NS.items(): E.register_namespace(prefix,uri)
REL='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
def sub(parent, tag, **attrs): return E.SubElement(parent, '{'+NS[tag.split(':')[0]]+'}'+tag.split(':')[1], attrs)
def xml(root): return E.tostring(root,xml_declaration=True,encoding='UTF-8')
chapters=json.loads(Path(sys.argv[3]).read_text())
def movie_path(c): return ROOT/c['movie'] if 'movie' in c else ROOT/'media/videos/scenes/1080p30'/f'{c["scene"]}.mp4'
with zipfile.ZipFile(BUILD/'base.pptx') as z: parts={n:z.read(n) for n in z.namelist()}
for i,c in enumerate(chapters,1):
 key=f'ppt/slides/slide{i}.xml'; slide=E.fromstring(parts[key]); slide.find('p:cSld',NS).set('name',c['title'])
 pic=slide.findall('p:cSld/p:spTree/p:pic',NS)[-1]
 nv=pic.find('p:nvPicPr',NS); props=nv.find('p:cNvPr',NS); sid=props.get('id')
 props.set('name',c['scene']+'.mp4'); props.set('descr',c['title']+'. Plays automatically. Click to advance to the next slide.')
 link=sub(props,'a:hlinkClick',action='ppaction://hlinkshowjump?jump='+('endshow' if i==len(chapters) else 'nextslide'))
 nvpr=nv.find('p:nvPr',NS)
 if nvpr is None: nvpr=sub(nv,'p:nvPr')
 video=sub(nvpr,'a:videoFile'); video.set('{'+NS['r']+'}link','rIdMovie')
 ext=sub(sub(nvpr,'p:extLst'),'p:ext',uri='{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}')
 media=sub(ext,'p14:media'); media.set('{'+NS['r']+'}embed','rIdMedia')
 for old in slide.findall('p:timing',NS): slide.remove(old)
 timing=E.fromstring((Path(__file__).with_name('native-timing.xml')).read_bytes())
 # The native video click trigger restarts finished movies. Slide clicks navigate instead.
 for parent in timing.iter():
  for child in list(parent):
   if child.tag=='{'+NS['p']+'}seq' and child.find('p:cTn[@nodeType="interactiveSeq"]',NS) is not None:
    parent.remove(child)
 for target_node in timing.findall('.//p:spTgt',NS): target_node.set('spid',sid)
 duration=c['seconds']
 timing.find('.//p:cmd[@cmd="playFrom(0.0)"]/p:cBhvr/p:cTn',NS).set('dur',str(round(duration*1000)))
 if 'checkpoint' in c:
  # The finished still remains visible when PowerPoint revisits a completed slide.
  group=timing.find('.//p:cTn[@id="5"]/p:childTnLst',NS)
  hide=sub(group,'p:set'); behavior=sub(hide,'p:cBhvr')
  clock=sub(behavior,'p:cTn',id='13',dur='1',fill='hold')
  sub(sub(clock,'p:stCondLst'),'p:cond',delay=str(round(duration*1000)))
  sub(sub(behavior,'p:tgtEl'),'p:spTgt',spid=sid)
  sub(sub(behavior,'p:attrNameLst'),'p:attrName').text='style.visibility'
  sub(sub(hide,'p:to'),'p:strVal',val='hidden')
 slide.append(timing)
 parts[key]=xml(slide)
 relkey=f'ppt/slides/_rels/slide{i}.xml.rels'; rels=E.fromstring(parts[relkey]); target=f'../media/{c["scene"]}.mp4'
 for rid,typ in [('rIdMovie',NS['r']+'/video'),('rIdMedia','http://schemas.microsoft.com/office/2007/relationships/media')]:
  E.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=typ,Target=target)
 parts[relkey]=xml(rels); parts['ppt/media/'+c['scene']+'.mp4']=movie_path(c).read_bytes()
# PowerPoint persists this presentation setting in presProps.xml.
propskey='ppt/presProps.xml'
presprops=E.fromstring(parts[propskey])
show=presprops.find('p:showPr',NS)
if show is None:
 show=E.Element('{'+NS['p']+'}showPr'); presprops.insert(0,show)
extlist=show.find('p:extLst',NS)
if extlist is None: extlist=sub(show,'p:extLst')
for old in list(extlist):
 if old.get('uri')=='{2FDB2607-1784-4EEB-B798-7EB5836EED8A}': extlist.remove(old)
sub(sub(extlist,'p:ext',uri='{2FDB2607-1784-4EEB-B798-7EB5836EED8A}'),'p14:showMediaCtrls',val='0')
parts[propskey]=xml(presprops)
E.register_namespace('',CT)
ct=E.fromstring(parts['[Content_Types].xml']); E.SubElement(ct,'{'+CT+'}Default',Extension='mp4',ContentType='video/mp4'); parts['[Content_Types].xml']=xml(ct)
# Match the requested family in notes and themes as well as the rendered animation.
for name, data in list(parts.items()):
 if name.endswith('.xml') and (name.startswith('ppt/notes') or name.startswith('ppt/theme')):
  root=E.fromstring(data)
  for font in root.findall('.//a:latin',NS): font.set('typeface','CMU Serif')
  for run in root.findall('.//a:rPr',NS)+root.findall('.//a:defRPr',NS):
   latin=run.find('a:latin',NS)
   if latin is None: latin=sub(run,'a:latin',typeface='CMU Serif')
  parts[name]=xml(root)
out=BUILD/'candidate.pptx'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in parts.items(): z.writestr(n,d)
with zipfile.ZipFile(out) as z:
 assert sum(n.endswith('.mp4') for n in z.namelist())==len(chapters)
 for i,c in enumerate(chapters,1):
  assert z.read('ppt/media/'+c['scene']+'.mp4')==movie_path(c).read_bytes()
  slide=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
  assert slide.find('.//p:cmd[@cmd="playFrom(0.0)"]',NS) is not None
  assert slide.find('.//p:cTn[@nodeType="interactiveSeq"]',NS) is None
  assert slide.find('.//a:hlinkClick',NS).get('action')=='ppaction://hlinkshowjump?jump='+('endshow' if i==len(chapters) else 'nextslide')
  assert slide.find('p:transition',NS) is None
  if 'checkpoint' in c:
   assert len(slide.findall('p:cSld/p:spTree/p:pic',NS))==2
   assert slide.find('.//p:set/p:to/p:strVal',NS).get('val')=='hidden'
 for name in z.namelist():
  if name.startswith('ppt/notesSlides/notesSlide') and name.endswith('.xml'):
   assert not any((t.text or '').strip() for t in E.fromstring(z.read(name)).findall('.//a:t',NS)), name
 assert E.fromstring(z.read(propskey)).find('.//p14:showMediaCtrls',NS).get('val')=='0'
print(json.dumps({'slides':len(chapters),'embedded_movies':len(chapters),'authored_notes':0,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))
