/* Horta dos Sons: análise da fala por fonema, no próprio navegador.
   Grava pelo microfone, roda um modelo wav2vec2 de fonemas (ONNX) num Web Worker
   e compara os sons reconhecidos com os sons esperados da palavra. */
(function(){
const CFG=window.HORTA_MODEL||{};
const abs=u=>u?new URL(u,location.href).href:'';
const MODEL_URL=Array.isArray(CFG.model)?CFG.model.map(abs):abs(CFG.model);
const VOCAB_URL=abs(CFG.vocab);
const ORT_BASE=new URL(CFG.ort||'ort/',location.href).href;const ORT_URL=ORT_BASE+'ort.min.js';

/* ---------- comparação: a fala parece mais com a palavra certa ou com um erro típico? ---------- */
let IPA=null;const IPA_URL=CFG.ipa||'';
async function loadIPA(){if(IPA)return IPA;const r=await fetch(IPA_URL);IPA=await r.json();return IPA}
const RIGOR={leve:{md:6,ms:3},medio:{md:4,ms:1},rigido:{md:0,ms:0}};
function ctc(lp,T,V,ids){const L=[0];for(const i of ids){L.push(i,0)}const S=L.length;let a=new Float64Array(S).fill(-1e30);a[0]=lp[L[0]];if(S>1)a[1]=lp[L[1]];
  const lae=(x,y)=>x>y?x+Math.log1p(Math.exp(y-x)):y+Math.log1p(Math.exp(x-y));
  for(let t=1;t<T;t++){const n=new Float64Array(S);for(let k=0;k<S;k++){let c=a[k];if(k>0)c=lae(c,a[k-1]);if(k>1&&L[k]!==0&&L[k]!==L[k-2])c=lae(c,a[k-2]);n[k]=c+lp[t*V+L[k]]}a=n}
  return S>1?lae(a[S-1],a[S-2]):a[S-1]}
const PNAME={f:'F',v:'V',s:'S',z:'Z',x:'CH',j:'J',p:'P',b:'B',t:'T',d:'D',k:'C',g:'G',l:'L',L:'LH',r:'R',R:'R forte',C:'R do encontro'};
function scoreJudge(res,f,pid,rigor){const {W,V:VV,voc}=IPA;const ids=t=>t.map(x=>voc[x]).filter(x=>x!=null);
  const cw=W[f.w];if(!cw)return{ok:true};const c=ctc(res.lp,res.T,res.V,ids(cw));const R=RIGOR[rigor]||RIGOR.medio;
  let best=-1e30,bw=null,del=false;let VS=VV[f.w+'|'+pid];if(!VS||!VS.length)VS=Object.keys(VV).filter(k=>k.startsWith(f.w+'|')).flatMap(k=>VV[k]);for(const [nw,t] of VS){const d=t.length<cw.length;const sc=ctc(res.lp,res.T,res.V,ids(t))-(d?R.md:R.ms);if(sc>best){best=sc;bw=nw;del=d}}
  const ok=c>=best;
  return{ok,score:+(c-best).toFixed(2),heard:ok?f.w:bw,feedback:ok?'':(del?`Faltou o som ${PNAME[pid]}. Ouvi parecido com “${bw}”.`:`Ouvi parecido com “${bw}”. Capricha no som ${PNAME[pid]}!`)}}

/* ---------- modelo num Worker ---------- */
const WORKER_SRC=`
importScripts('${ORT_URL}');ort.env.wasm.wasmPaths='${ORT_BASE}';
ort.env.wasm.numThreads=Math.min(4,navigator.hardwareConcurrency||2);
let sess=null,vocab=null,BASE=0,GT=0;
async function getBuf(url,tag){let c=null;try{c=await caches.open('horta-modelo-v1');const hit=await c.match(url);if(hit)return new Uint8Array(await hit.arrayBuffer())}catch(e){}
  const r=await fetch(url);if(!r.ok)throw new Error('download '+r.status);const total=+r.headers.get('content-length')||0;const rd=r.body.getReader();const parts=[];let got=0;
  for(;;){const {done,value}=await rd.read();if(done)break;parts.push(value);got+=value.length;if(tag==='model')postMessage({type:'progress',tag:'model',got:BASE+got,total:GT||total})}
  const buf=new Uint8Array(got);let o=0;for(const p of parts){buf.set(p,o);o+=p.length}
  try{if(c)await c.put(url,new Response(buf))}catch(e){}return buf}
onmessage=async e=>{const m=e.data;try{
  if(m.type==='load'){const vb=await getBuf(m.vocab,'vocab');const v=JSON.parse(new TextDecoder().decode(vb));vocab=[];for(const k in v)vocab[v[k]]=k;
    let mb;GT=m.size||0;if(Array.isArray(m.model)){const parts=[];let tot=0;for(let i=0;i<m.model.length;i++){BASE=tot;const b=await getBuf(m.model[i],'model');parts.push(b);tot+=b.length;postMessage({type:'progress',tag:'model',got:tot,total:GT||tot})}mb=new Uint8Array(tot);let o=0;for(const b of parts){mb.set(b,o);o+=b.length}}else mb=await getBuf(m.model,'model');sess=await ort.InferenceSession.create(mb,{executionProviders:['wasm']});postMessage({type:'ready'});return}
  if(m.type==='run'){const x=m.audio;let mu=0;for(const s of x)mu+=s;mu/=x.length;let va=0;for(const s of x)va+=(s-mu)**2;const sd=Math.sqrt(va/x.length+1e-7);
    const inp=new Float32Array(x.length);for(let i=0;i<x.length;i++)inp[i]=(x[i]-mu)/sd;
    const name=sess.inputNames[0];const out=await sess.run({[name]:new ort.Tensor('float32',inp,[1,inp.length])});const lg=out[sess.outputNames[0]];const [_,T,Vn]=lg.dims;const d=lg.data;
    const lp=new Float32Array(T*Vn);for(let t=0;t<T;t++){let mx=-1e9;for(let k=0;k<Vn;k++)mx=Math.max(mx,d[t*Vn+k]);let se=0;for(let k=0;k<Vn;k++)se+=Math.exp(d[t*Vn+k]-mx);const ls=mx+Math.log(se);for(let k=0;k<Vn;k++)lp[t*Vn+k]=d[t*Vn+k]-ls}
    postMessage({type:'result',id:m.id,lp,T,V:Vn},[lp.buffer]);}
}catch(err){postMessage({type:'error',id:m.id,msg:String(err&&err.message||err)})}}`;
let worker=null,ready=false,loading=null,reqId=0;const waits={};const listeners=new Set();
function status(s){listeners.forEach(f=>{try{f(s)}catch(e){}})}
function load(){if(ready)return Promise.resolve();if(loading)return loading;if(!MODEL_URL)return Promise.reject(new Error('sem modelo'));
  loading=new Promise((res,rej)=>{worker=new Worker(URL.createObjectURL(new Blob([WORKER_SRC],{type:'text/javascript'})));
    worker.onmessage=e=>{const m=e.data;if(m.type==='progress')status({state:'loading',got:m.got,total:m.total,tag:m.tag});
      else if(m.type==='ready'){ready=true;status({state:'ready'});res()}
      else if(m.type==='result'&&waits[m.id]){waits[m.id].res(m);delete waits[m.id]}
      else if(m.type==='error'){if(waits[m.id]){waits[m.id].rej(new Error(m.msg));delete waits[m.id]}else{loading=null;status({state:'error',msg:m.msg});rej(new Error(m.msg))}}};
    worker.postMessage({type:'load',model:MODEL_URL,vocab:VOCAB_URL,size:CFG.size||0})});return loading}
function infer(audio){const id=++reqId;return new Promise((res,rej)=>{waits[id]={res,rej};worker.postMessage({type:'run',id,audio},[audio.buffer])})}

/* ---------- microfone ---------- */
let stream=null;
async function record(onLevel){if(!stream)stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1}});
  const ac=new (window.AudioContext||window.webkitAudioContext)();const src=ac.createMediaStreamSource(stream);const proc=ac.createScriptProcessor(4096,1,1);const chunks=[];
  let speaking=false,silent=0,t0=performance.now();
  return new Promise(res=>{proc.onaudioprocess=e=>{const d=e.inputBuffer.getChannelData(0);chunks.push(new Float32Array(d));let rms=0;for(const s of d)rms+=s*s;rms=Math.sqrt(rms/d.length);onLevel&&onLevel(rms);
      const dt=d.length/ac.sampleRate;if(rms>0.02){speaking=true;silent=0}else if(speaking)silent+=dt;
      const el=(performance.now()-t0)/1000;if((speaking&&silent>0.8)||el>5||(!speaking&&el>4)){proc.disconnect();src.disconnect();const sr=ac.sampleRate;ac.close();
        let len=0;for(const c of chunks)len+=c.length;const all=new Float32Array(len);let o=0;for(const c of chunks){all.set(c,o);o+=c.length}
        res({audio:resample(all,sr,16000),spoke:speaking})}};
    src.connect(proc);proc.connect(ac.destination)})}
function resample(x,from,to){if(from===to)return x;const r=from/to,n=Math.floor(x.length/r),y=new Float32Array(n);for(let i=0;i<n;i++){const p=i*r,k=Math.floor(p),f=p-k;y[i]=(x[k]||0)*(1-f)+(x[k+1]||0)*f}return y}
function trim(x){let a=0,b=x.length;const th=0.015,w=320;const e=i=>{let s=0;for(let k=i;k<i+w&&k<x.length;k++)s+=x[k]*x[k];return Math.sqrt(s/w)};
  while(a<b-w&&e(a)<th)a+=w;while(b>a+w&&e(b-w)<th)b-=w;a=Math.max(0,a-3200);b=Math.min(x.length,b+3200);return x.slice(a,b)}

window.HORTA_EXT={
  available:()=>!!(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia)&&!!MODEL_URL,
  onStatus:f=>listeners.add(f),
  preload:()=>{loadIPA().catch(()=>{});return load().catch(()=>{})},
  async listen(f,{onState,pid,rigor}={}){onState&&onState('listening');
    const loadP=Promise.all([load(),loadIPA()]);
    const rec=await record(l=>onState&&onState('level',l));onState&&onState('thinking');
    if(!rec.spoke)return{empty:true};
    await loadP;const x=trim(rec.audio);const pad=new Float32Array(x.length+9600);pad.set(x,4800);const res=await infer(pad);
    return scoreJudge(res,f,pid,rigor)},
  _score:async(audio,f,pid,rigor)=>{await Promise.all([load(),loadIPA()]);const pad=new Float32Array(audio.length+9600);pad.set(audio,4800);return scoreJudge(await infer(pad),f,pid,rigor)}
};
})();
