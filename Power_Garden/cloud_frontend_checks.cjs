const vm=require('vm'),fs=require('fs'),assert=require('assert'),path=require('path');
const {createCanvas,Image:NativeImage,GlobalFonts}=require('@napi-rs/canvas');
const root=__dirname,html=fs.readFileSync(path.join(root,'cloud_frontend','index.html'),'utf8');
GlobalFonts.registerFromPath(path.join(root,'assets/fonts/VCR_OSD_MONO_1.001.ttf'),'PixelVCR');
const elements={},data={};
class Element{
 constructor(id=''){this.id=id;this.children=[];this.options=[];this._value='';this._html='';this.hidden=false;this.textContent='';this.disabled=false;this.style={};this.dataset={};this.listeners={};this.classList={add(){},remove(){},toggle(){}};this.tagName='DIV';this.offsetWidth=100;this.width=1000;this.height=330;}
 set value(v){this._value=String(v)}get value(){return this._value}
 set innerHTML(v){this._html=v;this.children=[...v.matchAll(/data-quest="([^"]+)"/g)].map(m=>{let b=new Element();b.dataset.quest=m[1];return b})}
 get innerHTML(){return this._html}
 insertAdjacentHTML(pos,s){for(const m of s.matchAll(/<(input|output)[^>]*id="([^"]+)"[^>]*>/g)){let e=elements[m[2]]=new Element(m[2]);e.tagName=m[1].toUpperCase();const val=m[0].match(/value="([^"]*)"/);if(val)e.value=val[1]}}
 addEventListener(n,f){this.listeners[n]=f;this['on'+n]=f}setAttribute(k,v){this[k]=v}getAttribute(k){return this[k]}appendChild(e){this.children.push(e)}get firstChild(){return this.children[0]}add(e){this.options.push(e);if(this.options.length===1)this.value=e.value}focus(){document.activeElement=this}click(){return this.onclick?.({target:this})}querySelectorAll(){return []}getBoundingClientRect(){return {left:0,width:1000}}getContext(){if(!this.canvas)this.canvas=createCanvas(this.width,this.height);return this.canvas.getContext('2d')}
}
for(const m of html.matchAll(/<[^>]*\bid="([^"]+)"[^>]*>/g)){const e=elements[m[1]]=new Element(m[1]);e.hidden=/\bhidden\b/.test(m[0])}
elements.habitat.parentElement=elements.worldWrap;elements.chapterTitle=new Element();elements.chapterCaption=new Element();
class LocalImage extends NativeImage{set src(v){super.src=fs.readFileSync(path.join(root,v.replace(/^\//,'')))}get src(){return super.src}}
const store={getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]};
const document={querySelector:selector=>selector==='.world-title'?elements.chapterTitle:selector==='.world-caption'?elements.chapterCaption:null,getElementById:id=>elements[id],createElement:tag=>tag==='canvas'?createCanvas(1000,330):new Element(),addEventListener(){},body:new Element('body'),activeElement:new Element(),fonts:{ready:Promise.resolve()}};
const ctx=vm.createContext({document,Image:LocalImage,matchMedia:()=>({matches:false,addEventListener(){}}),Option:function(t,v){this.text=t;this.value=v},localStorage:store,sessionStorage:store,structuredClone,fetch:(u,o)=>fetch((process.env.FLOW_TEST_URL||'http://127.0.0.1:8501')+u,o),setTimeout,clearTimeout,requestAnimationFrame(){},innerWidth:1440,innerHeight:1000,URL,Blob,console});ctx.window=ctx;
const packetSizes=[],windowListeners={};
ctx.Response=Response;ctx.queueMicrotask=queueMicrotask;
ctx.addEventListener=(name,handler)=>windowListeners[name]=handler;
ctx.parent={innerHeight:900,postMessage:message=>{
 if(message.type==='streamlit:componentReady')queueMicrotask(()=>windowListeners.message({source:ctx.parent,data:{type:'streamlit:render',args:{response:null}}}));
 if(message.type==='streamlit:setComponentValue'){
  packetSizes.push(message.value.jobs.length);
  fetch((process.env.FLOW_TEST_URL||'http://127.0.0.1:8501')+'/cloud',{method:'POST',body:JSON.stringify(message.value)})
  .then(r=>r.json()).then(response=>windowListeners.message({source:ctx.parent,data:{type:'streamlit:render',args:{response}}})).catch(console.error);
 }
}};

for(const script of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(script[1],ctx);
const run=s=>vm.runInContext(s,ctx);const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn){for(let i=0;i<150;i++){if(fn())return;await delay(20)}throw Error('Timed out: '+elements.error.textContent+' '+run('JSON.stringify(inputs())'))}
(async()=>{await until(()=>run('current!==null && questStarted'));await delay(150);assert.equal(elements.tutorial.hidden,false);for(let i=0;i<3;i++){run('drawTutorialArt(2)');elements.tutorialNext.click()};run('drawTutorialArt(2)');assert.match(elements.tutorialTitle.textContent,/home/);elements.tutorialNext.click();assert.equal(elements.tutorial.hidden,true);assert.equal(data.garden_tutorial_v4,'done');
assert.equal(elements.mission.hidden,false);assert.equal(run('questOrder.length'),6);assert.equal(elements.liveState.textContent,'RIG RUNNING');
const order=run('questOrder'),solutions=[{heat_kw:700},{eta_c:.95,eta_t:.95,heat_kw:600,mass_flow:1},{ratio:10,heat_kw:500,eta_t:.95},{heat_kw:450,eta_c:.95,eta_t:.95},{ratio:3,heat_kw:700,eta_c:.95,eta_t:.95},{ratio:8,heat_kw:650,eta_c:.95,eta_t:.95}];
run('drawWorld(2)');
for(let i=0;i<6;i++){const name=order[i];elements.missionSelect.value=name;run('renderMission()');await run('startQuest()');const prompt=elements.missionBody.innerHTML;assert.equal(run('questUnlocked('+JSON.stringify(name)+')'),true);if(i<5)assert.equal(run('questUnlocked('+JSON.stringify(order[i+1])+')'),false);
await elements.questSubmit.click();assert.equal(elements.questResult.hidden,false);assert.match(elements.questResultTitle.textContent,/Not quite/);assert.match(elements.questResultDetails.innerHTML,/your design/);elements.questResultClose.click();
await run('setControls('+JSON.stringify(solutions[i])+')');assert.equal(elements.missionBody.innerHTML,prompt);await elements.questSubmit.click();assert.match(elements.questResultTitle.textContent,i===5?/garden is complete/:/Next quest unlocked/);elements.questResultClose.click();}
assert.equal(run('Object.keys(badges).length'),6);assert.equal(run('cases.length'),6);assert.equal(JSON.parse(data.flow_badges)['Garden finale'].inputs.ratio,8);
run('weather=1;drawWorld(4)');
run('weather=2;drawWorld(4)');
for(const key of ['compressor','heater','turbine','greenhouse']){elements['hot-'+key].click();assert.equal(elements.worldInspect.hidden,false);assert(!elements.inspectValue.textContent.includes('undefined'))}elements.inspectClose.click();
elements.albumOpen.click();assert.equal(elements.album.hidden,false);assert(!elements.albumGrid.innerHTML.includes('UNDISCOVERED'));elements.albumClose.click();
const oldAngle=run('rotorAngle');elements.motionToggle.click();run('frame(1000);frame(2000)');assert.equal(run('rotorAngle'),oldAngle);elements.motionToggle.click();run('frame(3000)');assert(run('rotorAngle')>oldAngle);
elements.run.click();await until(()=>elements.liveState.textContent==='RIG STOPPED');assert.equal(elements.liveNet.textContent,'0.0 kW');assert(elements.liveTemp.textContent.endsWith('*'));await elements.questSubmit.click();assert.match(elements.questResultSummary.textContent,/Start the equipment/);elements.questResultClose.click();
run('running=true');await run('setControls({p1:50,p4:200,ratio:1.2})');assert.equal(run('current'),null);assert.equal(elements.liveState.textContent,'NO VALID DESIGN');await elements.questSubmit.click();assert.equal(run('cases.length'),6);elements.questResultClose.click();await run('setControls({p1:100,p4:100,ratio:6,heat_kw:700})');
// The latest input wins during rapid slider movements.
const submits=elements.questSubmit.click();const changes=run('setControls({ratio:1.2,p4:200})');await Promise.all([submits,changes]);assert.equal(run('cases.length'),6);elements.questResultClose.click();await run('setControls({p1:100,p4:100,ratio:6})');
for(let i=0;i<5;i++){elements.nav.children[i].click();await delay(20);assert.equal(elements[tabsId(i)].hidden,false)}
function tabsId(i){return ['mission','free','compare','investigate','model'][i]}
await elements.sweepRun.click();assert.equal(run('sweepRows.length'),60);assert(elements.sweepPower.innerHTML.includes('<svg'));
const before=run('Object.keys(badges).length');await elements.gardenImport.onchange({target:{files:[{size:10,text:async()=>JSON.stringify({format:'bad'})}],value:'x'}});assert.equal(run('Object.keys(badges).length'),before);
const backup=run("JSON.stringify({format:'power-garden-v4',badges,cases})");run('badges={};cases=[]');await elements.gardenImport.onchange({target:{files:[{size:backup.length,text:async()=>backup}],value:'x'}});assert.equal(run('Object.keys(badges).length'),6);assert.equal(run('cases.length'),6);
assert(packetSizes.includes(60),'parameter study must be batched');assert(packetSizes.every(n=>n<=100));console.log('PASS: Streamlit request/response bridge and 60-point batching;  tutorial, initial mission, all six failing starts and passing designs, sequential locks, static brief, six unique rewards, persistent storage, all inspectors, collection, art pause, stopped and invalid designs, stale submission rejection, all five pages, 60-point study, invalid backup rejection, and verified backup restore.');
})().catch(e=>{console.error(e);process.exitCode=1});
