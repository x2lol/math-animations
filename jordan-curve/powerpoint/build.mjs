import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
const runtime=process.env.RUNTIME_NODE_MODULES;
const skill=process.env.PRESENTATIONS_SKILL_DIR;
if(!runtime || !skill) throw Error('Set RUNTIME_NODE_MODULES and PRESENTATIONS_SKILL_DIR to the bundled presentation runtime.');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(runtime,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.dirname(here);
const work=await fs.mkdtemp(path.join(os.tmpdir(),'jordan-pptx-'));
const build=path.join(work,'build'); await fs.mkdir(build);
const checkpoints=process.argv.includes('--checkpoints');
const manifest=path.join(root,'artifacts',checkpoints?'checkpoints.json':'chapters.json');
const chapters=JSON.parse(await fs.readFile(manifest));
if(!chapters.length) throw Error('Invalid slide manifest');
const basename=checkpoints?'Jordan-Curve-Checkpoints':'Jordan-Curve-Animated';
const deck=Presentation.create({slideSize:{width:1280,height:720}});
for(const [i,c] of chapters.entries()) {
 const slide=deck.slides.add(); slide.background.fill='#000000';
 if(checkpoints) {
  const end=await fs.readFile(path.join(root,'artifacts/checkpoints',c.scene+'.png'));
  slide.images.add({blob:end.buffer.slice(end.byteOffset,end.byteOffset+end.byteLength),contentType:'image/png',alt:c.title+' completed checkpoint',fit:'contain',position:{left:0,top:0,width:1280,height:720}});
 }
 const data=await fs.readFile(checkpoints?path.join(root,c.poster):`${root}/artifacts/stills/${c.poster}.png`);
 slide.images.add({blob:data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),contentType:'image/png',alt:c.title,fit:'contain',position:{left:0,top:0,width:1280,height:720}});
 await fs.writeFile(`${build}/slide-${i+1}.png`,new Uint8Array(await(await deck.export({slide,format:'png',scale:1})).arrayBuffer()));
}
await(await PresentationFile.exportPptx(deck)).save(path.join(build,'base.pptx'));
execFileSync('python3',[path.join(here,'embed_media.py'),root,build,manifest],{stdio:'inherit'});
const outputDir=path.join(work,'output'); await fs.mkdir(outputDir);
const output=path.join(outputDir,basename+'.pptx');
await finalizePresentation({workspaceDir:work,candidatePath:path.join(build,'candidate.pptx'),finalPath:output,
 pythonExecutable:process.env.RUNTIME_PYTHON || 'python3',
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],
 explicitTotalSlideCount:chapters.length,fontPolicy:{basis:'user_request',families:['CMU Serif']},
 requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],verifyArtifactToolImport:true,
 receiptPath:path.join(build,'powerpoint-validation.json')});
await fs.copyFile(output,path.join(root,'artifacts',basename+'.pptx'));
await fs.copyFile(path.join(build,'powerpoint-validation.json'),path.join(root,'artifacts',checkpoints?'checkpoints-powerpoint-validation.json':'powerpoint-validation.json'));
console.log(`Saved ${chapters.length} embedded videos with empty native notes. Review renders: ${build}`);
