const $=i=>document.getElementById(i), D=JSON.parse($('data').textContent), SM=JSON.parse($('samples').textContent);
const RH='#ff6f52', LH='#5fd9b8';
const S8=30/D.tempo;                       // seconds per eighth at 100 %
const END=D.bars*D.bar*S8, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const N=D.notes.map(([t,d,m,f,h,v,ring])=>({t:t*S8,off:(t+d)*S8,m,f,h,v,end:(t+(ring||d))*S8})).sort((a,b)=>a.t-b.t||a.m-b.m);

const HANDS=[1,2].map(h=>HandModel.plan(N,h,END,keyX,isBlack)).filter(h=>h.ev.length);

/* ---------- drawing ---------- */
const cv=$('c'), g=cv.getContext('2d'), off=document.createElement('canvas'), o=off.getContext('2d');
let Y0=38; const KEYH=150, BH=95, ARM=232;            // ARM: how far down a picture reaches, from the keys to just past the wrist
let sc=1, ox=0, oy=0, ch=0, dpr=1, only=0, k0,k1,X0,X1, views=[], tall=false;
const upright=matchMedia('(max-width:700px) and (orientation:portrait)');
const span=h=>{const m=N.filter(n=>!h||n.h===h).map(n=>whiteIndex(n.m));return[Math.min(...m),Math.max(...m)]};
/* One view = one keyboard on the canvas. Normally a single one; on an upright phone each hand gets its own, right above left like the staves. */
function size(){
  const box=$('view').getBoundingClientRect(), cw=box.width, A=box.height; let H; tall=upright.matches;
  if(tall){
    const hs=only?[only]:HANDS.map(h=>h.h), keys=hs.map(h=>{const[a,b]=span(h);return clamp(b-a+3,14,only?16:20)}), most=(A-clamp(A*.31,112,230))/hs.length;
    const s=Math.min(cw/(Math.max(...keys)*WHITE),most/172), n=cw/s/WHITE, rh=Math.min(most,ARM*s); H=rh*hs.length;      // a short screen shows more keys rather than half a hand
    views=hs.map((h,i)=>({h,x:0,y:i*rh,w:cw,ht:rh,s,cam:camera(h,n)}));
  }else{
    let[a,b]=span(only); const min=only?17:27; a-=only?2:3;b+=only?2:3; while(b-a<min){a--;if(b-a<min)b++}
    const w=(b-a+1)*WHITE, room=A-clamp(A*.44,96,320), s=Math.min(cw/w,room/196), left=a*WHITE-(cw/s-w)/2; H=Math.min(room,(ARM+26)*s);
    views=[{h:only,x:0,y:0,w:cw,ht:H,s,cam:()=>left,a,b}];
  }
  $('stage').style.height=H+'px'; dpr=Math.min(tall?3:2,devicePixelRatio||1);
  cv.width=off.width=Math.round(cw*dpr); cv.height=off.height=Math.round(H*dpr);
}
/* left edge of an n-key window: still when the hand's whole range fits, otherwise a slow pan that is ready before the hand gets there */
const cams={};
function camera(h,n){
  const[a,b]=span(h), w=n*WHITE; if(b-a+1<=n)return()=>((a+b+1)*WHITE-w)/2;
  const key=h+'/'+n, HZ=5; if(!cams[key]){
    const F=Math.ceil(END*HZ)+2, ns=N.filter(q=>q.h===h), raw=[]; let last=null;
    for(let k=0;k<F;k++){const t=k/HZ, x=ns.filter(q=>q.t>t-1&&q.t<t+3).map(q=>keyX(q.m)); if(x.length)last=(Math.min(...x)+Math.max(...x))/2; raw.push(last)}
    const first=raw.find(v=>v!==null), lo=(a-1)*WHITE, hi=Math.max(lo,(b+2)*WHITE-w);
    cams[key]=raw.map((_,k)=>{let s=0,m=0;for(let i=-10;i<=10;i++){const g=Math.exp(-i*i/32);s+=g*(raw[clamp(k+i,0,F-1)]??first);m+=g}return clamp(s/m-w/2,lo,hi)});
  }
  const c=cams[key]; return t=>{const u=clamp(t*HZ,0,c.length-1.001),i=Math.floor(u);return c[i]+(c[i+1]-c[i])*(u-i)};
}
function look(v,t){sc=v.s;X0=v.cam(t);X1=X0+v.w/sc;ox=v.x;oy=v.y;ch=v.ht;Y0=38+clamp(200-ch/sc,0,12);k0=v.a??Math.floor(X0/WHITE);k1=v.b??Math.ceil(X1/WHITE)-1}
const ms=c=>c.setTransform(sc*dpr,0,0,sc*dpr,(ox-X0*sc)*dpr,(oy-Y0*sc)*dpr);
const rr=(c,x,y,w,h,r)=>{c.beginPath();c.roundRect(x,y,w,h,r)};
const col=h=>h===1?RH:LH;
function badge(c,x,y,r,n,bg,fg){c.beginPath();c.arc(x,y,r,0,7);c.fillStyle=bg;c.fill();c.fillStyle=fg;c.font=`700 ${r*1.45}px Inter,"Segoe UI",sans-serif`;c.textAlign='center';c.textBaseline='middle';c.fillText(n,x,y+r*.08)}
function keys(t,poses){
  const down={}; poses.forEach(({P,h})=>P.fingers.forEach(f=>{if(f&&f.cur&&f.d>.02&&(!down[f.cur.m]||down[f.cur.m].d<f.d))down[f.cur.m]={d:f.d,h}}));
  g.fillStyle='#0a1f4d'; g.fillRect(X0-999,Y0,X1-X0+1998,KEYH-Y0+7);
  for(let i=k0;i<=k1;i++){
    const m=Math.floor(i/7)*12+[0,2,4,5,7,9,11][i%7], d=down[m], x=i*WHITE;
    rr(g,x+.5,Y0-9,WHITE-1,KEYH-Y0+9+(d?d.d*3:0),2.5); g.fillStyle='#fdfdfb'; g.fill();
    if(d){g.globalAlpha=d.d*.75;g.fillStyle=col(d.h);g.fill();g.globalAlpha=1}
    else{g.fillStyle='#c9ccd4';g.fillRect(x+1.5,KEYH-2.5,WHITE-3,2)}
    if(m%12===0){g.fillStyle='#6b7280';g.font='600 8px Inter,"Segoe UI",sans-serif';g.textAlign='center';g.textBaseline='alphabetic';g.fillText('C'+(m/12-1),x+WHITE/2,KEYH-6)}
  }
  for(let m=(Math.floor(k0/7))*12;whiteIndex(m)<=k1;m++)if(isBlack(m)&&whiteIndex(m)>=k0&&whiteIndex(m)<k1){
    const d=down[m], x=keyX(m)-6.8; rr(g,x+1.5,Y0-9,13.6,BH-Y0+12,2);g.fillStyle='#0003';g.fill();
    rr(g,x,Y0-9,13.6,BH-Y0+9,2);g.fillStyle='#17181c';g.fill();
    rr(g,x+2,Y0-9,9.6,BH-Y0+3-(d?0:3),1.5);g.fillStyle=d?col(d.h):'#33353d';g.fill();
  }
}
function hints(t,h){                                       // outline the keys of the next stroke, with the finger to use
  for(const H of HANDS){ if(h&&H.h!==h)continue;
    const e=H.ev.find(e=>e.t>t+.001); if(!e||e.t-t>1.1)continue;
    const a=clamp(1.1-(e.t-t),0,.45)/.45;
    for(const n of H.ns.filter(n=>n.t===e.t)){ g.globalAlpha=a; const b=isBlack(n.m), x=keyX(n.m), w=b?13.6:WHITE-1;
      rr(g,x-w/2+1.2,Y0-9,w-2.4,(b?BH:KEYH)-Y0+7,2.5); g.strokeStyle=col(H.h); g.lineWidth=2.4; g.stroke();
      badge(g,x,Y0+11,Math.max(6.6,8/sc),n.f,H.h===1?'#d9452a':'#0f8f70','#fff'); g.globalAlpha=1 }
  }
}
/* A hand from above.  Everything is placed from the joints of HandModel, so lengths can only change by foreshortening. */
const SKIN='#f6cfb6', CREASE='#d39a80', NAIL='#fff1ea';
const WIDTH=[null,[15,13,11.2,9.5],[10.5,9.2,8.1,7],[10.8,9.5,8.3,7.2],[10.5,9.1,8,6.9],[9.4,8,7,6.1]];   // radius at each joint
function smooth(c,p){                                    // closed curve through points
  const n=p.length; c.moveTo(...p[0]);
  for(let i=0;i<n;i++){const a=p[(i+n-1)%n],b=p[i],d=p[(i+1)%n],e=p[(i+2)%n]; c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}
}
function limb(c,pts){                                    // tapered finger through circles [x,y,r]
  for(let i=0;i+1<pts.length;i++){const [x,y,r]=pts[i],[X,Y,R]=pts[i+1],a=Math.atan2(Y-y,X-x),s=Math.sin(a),k=Math.cos(a);
    c.beginPath();c.moveTo(x+s*r,y-k*r);c.lineTo(X+s*R,Y-k*R);c.arc(X,Y,R,a-Math.PI/2,a+Math.PI/2);c.lineTo(x-s*r,y+k*r);c.arc(x,y,r,a+Math.PI/2,a-Math.PI/2);c.closePath();c.fill();if(c.lineWidth>.1)c.stroke()}
}
function hand(P,H){
  const W2=P.world, edge=H.h===1?'#b3422a':'#177a62', mid=(X0+X1)/2;
  const F=P.fingers.map((f,i)=>f&&f.joints.map(([x,y,z],j)=>[x,y,WIDTH[i][j],z]));
  const wrist=W2(3,92), out=H.dir*150, el=wrist[0]+(wrist[0]+out-mid)*.16, bot=Math.max(wrist[1]+90,Y0+ch/sc+12), k=(el-wrist[0])/(bot-wrist[1]);
  const palm=[[-31,8],[-20,-7],[0,-11],[19,-6],[35,4],[45,16],[46,44],[39,72]].map(q=>W2(...q));
  const arm=[[31,6],[31,50],[33,900],[-33,900],[-30,50],[-28,4]].map(([x,y])=>[wrist[0]+H.dir*x+k*Math.min(y,bot-wrist[1]+30),wrist[1]+Math.min(y,bot-wrist[1]+30)]);
  const body=c=>{c.beginPath();smooth(c,[...palm,...arm,...[[-34,62],[-34,36]].map(q=>W2(...q))]);c.fill();if(c.lineWidth>.1)c.stroke()};
  const t=F[1], web=(c,g)=>{const a=W2(-29,-4),b=W2(-20,44),d=W2(-26,82),m=t[1],q=t[2],e=[m[0]+(q[0]-m[0])*.8,m[1]+(q[1]-m[1])*.8]; c.beginPath();c.moveTo(...a);c.quadraticCurveTo(a[0]*.62+e[0]*.38,Math.max(a[1],e[1])+5,...e);c.lineTo(m[0],m[1]);c.lineTo(...d);c.lineTo(...b);c.closePath();c.fill();if(c.lineWidth>.1)c.stroke()};
  const clear=()=>{o.save();o.setTransform(1,0,0,1,0,0);o.clearRect(0,0,off.width,off.height);o.restore()}, paste=a=>{g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=a;g.drawImage(off,0,0);g.restore()};
  ms(o);o.lineJoin=o.lineCap='round';
  // shadow: the higher a joint, the farther its shadow falls
  clear();o.fillStyle='#0a1430';o.lineWidth=.05;
  for(let f=1;f<=5;f++)limb(o,F[f].map(([x,y,r,z])=>[x+1.5+z*.13,y+2+z*.2,r]));
  o.save();o.translate(5,8);body(o);o.restore();paste(.24);
  // outline first, skin on top, so overlapping parts read as one hand; the thumb is a layer below so that it can pass under
  clear();
  const pass=(w,style,parts)=>{o.lineWidth=w;o.strokeStyle=o.fillStyle=style;parts.forEach(q=>q())};
  const thumb=()=>limb(o,t), fingers=()=>[5,4,2,3].forEach(f=>limb(o,F[f]));
  pass(2.4,edge,[thumb,()=>web(o)]);pass(.05,SKIN,[thumb]);nail(o,F[1],1);
  pass(2.4,edge,[()=>body(o),fingers]);pass(.05,SKIN,[()=>body(o),()=>web(o),()=>limb(o,t.slice(0,2)),fingers]);
  // light on the back of the hand and along the fingers, creases, nails
  const glow=(x,y,r,a)=>{const q=o.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(255,232,218,${a})`);q.addColorStop(1,'rgba(255,232,218,0)');o.fillStyle=q;o.beginPath();o.arc(x,y,r,0,7);o.fill()};
  glow(...W2(6,34),44,.9);for(let f=1;f<=5;f++){if(f>1)glow(F[f][0][0],F[f][0][1],11,.8);glow(F[f][1][0],F[f][1][1],F[f][1][2],.9);glow(F[f][2][0],F[f][2][1],F[f][2][2]*.9,.8)}
  o.strokeStyle=CREASE;o.lineWidth=.9;
  for(let f=2;f<=5;f++){const [a,b,c,d]=F[f];crease(o,b,a,.62);crease(o,b,a,.4,2.6);crease(o,c,b,.5);
    if(f<5){const m=W2((HandModel.ROOT[f][0]+HandModel.ROOT[f+1][0])/2,(HandModel.ROOT[f][1]+HandModel.ROOT[f+1][1])/2-3),e=W2((HandModel.ROOT[f][0]+HandModel.ROOT[f+1][0])/2,(HandModel.ROOT[f][1]+HandModel.ROOT[f+1][1])/2+7);o.beginPath();o.moveTo(...m);o.lineTo(...e);o.stroke()}
    nail(o,F[f],f)}
  paste(.95);
  const R=Math.max(5.6,8/sc);
  for(let f=1;f<=5;f++){const d=P.fingers[f].d,[x,y,r]=F[f][3];
    if(d>.02){g.beginPath();g.arc(x,y,r+3.2,0,7);g.strokeStyle=col(H.h);g.globalAlpha=d;g.lineWidth=2.8;g.stroke();g.globalAlpha=1}
    badge(g,x,y,R*(1+.15*d),f,d>.5?edge:'#fffaf6',d>.5?'#fff':edge)}
}
function crease(c,p,from,w,back=0){const a=Math.atan2(p[1]-from[1],p[0]-from[0]),x=p[0]-Math.cos(a)*back,y=p[1]-Math.sin(a)*back,r=p[2]*w;
  c.beginPath();c.moveTo(x-Math.sin(a)*r,y+Math.cos(a)*r);c.quadraticCurveTo(x+Math.cos(a)*1.6,y+Math.sin(a)*1.6,x+Math.sin(a)*r,y-Math.cos(a)*r);c.stroke()}
function nail(c,F,f){const [a,b]=[F[2],F[3]],an=Math.atan2(b[1]-a[1],b[0]-a[0]),w=b[2]*.68;
  c.save();c.translate(b[0]+Math.cos(an)*b[2]*.25,b[1]+Math.sin(an)*b[2]*.25);c.rotate(an);c.beginPath();c.roundRect(-w*1.1,-w,w*1.9,w*2,w*.8);c.fillStyle=NAIL;c.fill();c.strokeStyle=CREASE;c.lineWidth=.7;c.stroke();c.restore()}
function draw(t){
  g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);
  for(const v of views){
    look(v,t); g.save();g.setTransform(dpr,0,0,dpr,0,0);g.beginPath();g.rect(v.x,v.y,v.w,v.ht);g.clip();ms(g);
    const ps=HANDS.filter(H=>!v.h||H.h===v.h).map(H=>({P:H.at(t),h:H.h,H}));
    keys(t,ps);hints(t,v.h);ps.slice().reverse().forEach(p=>hand(p.P,p.H));
    g.setTransform(dpr,0,0,dpr,0,0); const f=Math.min(44,v.ht*.2), y=v.y+v.ht, q=g.createLinearGradient(0,y-f,0,y);      // the arm fades out below the wrist
    q.addColorStop(0,'rgba(23,71,166,0)');q.addColorStop(1,'rgb(23,71,166)');g.fillStyle=q;g.fillRect(v.x,y-f,v.w,f+1);
    if(tall&&views.length>1&&v.ht/v.s>176){g.fillStyle='#cfdcf8';g.font='600 13px "PingFang SC","Microsoft YaHei",sans-serif';g.textBaseline='alphabetic';g.textAlign='left';g.fillText(v.h===1?'右手':'左手',v.x+16,y-14)}
    g.restore();
  }
}

/* ---------- sheet: follow the music, zoom so it stays readable on small screens ---------- */
const sheet=$('sheet'), pages=[...sheet.querySelectorAll('.page')], svgs=pages.map(p=>p.querySelector('svg')), NSS='http://www.w3.org/2000/svg';
const marks=svgs.map(s=>{const r=document.createElementNS(NSS,'rect');r.setAttribute('fill',RH);r.setAttribute('opacity','.3');r.setAttribute('rx',8);s.append(r);return r});
const boxes=svgs.map(s=>s.viewBox.baseVal.width);
const P=D.pos.map(([t,x,y,w,h,p])=>({t:t*S8,x,y,w,h,p})).sort((a,b)=>a.t-b.t);
const sys=[]; P.forEach(p=>{let s=sys.at(-1);if(!s||s.p!==p.p||Math.abs(s.y-p.y)>5)sys.push(s={p:p.p,y:p.y,h:p.h,i:[]});s.i.push(p);p.s=s});
let vb=[0,0,0,0];
function follow(t){
  let i=P.findIndex(p=>p.t>t+1e-3);i=i<0?P.length-1:Math.max(0,i-1);const p=P[i],n=P[i+1],s=p.s;
  const u=n&&n.s===s?clamp((t-p.t)/(n.t-p.t),0,1):0, x=p.x+(u?(n.x-p.x)*u:0);
  const r=sheet.getBoundingClientRect(), full=boxes[p.p], w=Math.min(full,Math.max(s.h*1.8*r.width/r.height,s.h*(tall?3.1:5))), H=w*r.height/r.width, y=s.y+s.h*.53-H/2;
  const vx=clamp(x-w*.35,0,full-w); vb=[vx,y,w,H];
  pages.forEach((e,j)=>e.classList.toggle('on',j===p.p)); svgs[p.p].setAttribute('viewBox',vb.join(' '));
  const m=marks[p.p];m.setAttribute('x',x-6);m.setAttribute('y',s.y-30);m.setAttribute('width',42);m.setAttribute('height',s.h+60);
}
sheet.onclick=e=>{const p=pages.findIndex(q=>q.classList.contains('on')),m=svgs[p].getScreenCTM().inverse(),q=new DOMPoint(e.clientX,e.clientY).matrixTransform(m);
  const c=P.filter(a=>a.p===p&&q.y>a.y-150&&q.y<a.y+a.h+150&&a.x<=q.x+20).pop();if(c)jump(c.t)};

/* ---------- sound ---------- */
let ac,buf={},voices=[],playing=false,pos=0,rate=.6,c0=0,p0=0,qi=0,mb=0,met=false,loop=false,la=1,lb=Math.min(8,D.bars);
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer, SK=Object.keys(SM).map(Number);
const load=async a=>Promise.all(SK.map(async k=>buf[k]=await a.decodeAudioData(b64(SM[k]))));
function tone(a,dst,n,at,len){const k=SK.reduce((x,y)=>Math.abs(y-n.m)<Math.abs(x-n.m)?y:x), s=a.createBufferSource(), v=a.createGain();
  s.buffer=buf[k];s.playbackRate.value=2**((n.m-k)/12);const p=n.v**1.6*(n.h===2?.75:1);
  v.gain.setValueAtTime(p,at);v.gain.setValueAtTime(p,at+len);v.gain.setTargetAtTime(0,at+len,.09);s.connect(v).connect(dst);s.start(at);s.stop(at+len+.7);return{s,v}}
function click(a,dst,at,hi){const s=a.createOscillator(),v=a.createGain();s.frequency.value=hi?1600:1100;v.gain.setValueAtTime(.15,at);v.gain.exponentialRampToValueAtTime(.001,at+.05);s.connect(v).connect(dst);s.start(at);s.stop(at+.06);return{s,v}}
let master;
/* overall loudness: IN drives the compressor (denser), OUT is plain volume; check with player.loudness(), the peak must stay below 1 */
function bus(a,IN=1.6,OUT=1.6){const i=a.createGain(),c=a.createDynamicsCompressor(),o=a.createGain();i.gain.value=IN;o.gain.value=OUT;i.connect(c).connect(o).connect(a.destination);return i}
const hush=()=>{voices.forEach(({s,v})=>{try{v.gain.cancelScheduledValues(0);v.gain.setTargetAtTime(0,ac.currentTime,.03);s.stop(ac.currentTime+.15)}catch{}});voices=[]};
const now=()=>playing?p0+Math.max(0,ac.currentTime-c0)*rate:pos;
const BEAT=D.beat*S8, barS=D.bar*S8;
function rebase(p){pos=p0=clamp(p,0,END);if(ac)c0=ac.currentTime+.06;qi=N.findIndex(n=>n.t>=pos-1e-4);if(qi<0)qi=N.length;mb=Math.ceil(pos/BEAT-1e-4)}
function pump(){ if(!playing)return; const t=now(), end=loop?lb*barS:END, ahead=t+.15*rate;
  for(;qi<N.length&&N[qi].t<Math.min(ahead,end-1e-4);qi++){const n=N[qi];if(n.v&&(!only||n.h===only))voices.push(tone(ac,master,n,c0+(n.t-p0)/rate,(n.end-n.t)/rate))}
  for(;mb*BEAT<Math.min(ahead,end-1e-4);mb++)if(met)voices.push(click(ac,master,c0+(mb*BEAT-p0)/rate,Math.abs(mb*BEAT/barS-Math.round(mb*BEAT/barS))<1e-6));
  if(voices.length>90)voices=voices.slice(-60);
  if(t>=end){hush();if(loop)rebase((la-1)*barS);else{toggle(false);jump(0)}}
}
const label=s=>{$('playt').textContent=s;$('play').setAttribute('aria-label',s)};
async function toggle(on=!playing){
  if(on){ if(!ac){label('载入…');document.body.classList.add('loading');if(navigator.audioSession)navigator.audioSession.type='playback';ac=new(window.AudioContext||webkitAudioContext)();ac.resume();master=bus(ac);await load(ac);document.body.classList.remove('loading')}
    await ac.resume(); if(loop&&(pos<(la-1)*barS||pos>=lb*barS-.01))pos=(la-1)*barS; playing=true;rebase(pos)}
  else{pos=now();playing=false;if(ac)hush()}
  label(playing?'暂停':'播放');document.body.classList.toggle('playing',playing);
}
function jump(p){if(ac)hush();rebase(p);show()}

/* ---------- controls ---------- */
const fill=r=>r.style.setProperty('--p',(r.value-r.min)/(r.max-r.min)*100+'%');
const seek=$('seek');seek.max=END;$('by').textContent=D.by;
function show(){const t=now();draw(t);follow(t);if(document.activeElement!==seek||playing){seek.value=t;fill(seek)}$('where').textContent=`${tall?'':'第 '}${Math.min(D.bars,Math.floor(t/barS+1e-4)+1)} / ${D.bars} 小节`}
function speed(){const t=now();rate=$('speed').value/100;if(playing){hush();rebase(t)}$('sv').textContent=`${$('speed').value}%  ♩=${Math.round(D.tempo*rate)}`;$('cs').textContent=$('speed').value+'%';fill($('speed'))}
const setHand=h=>{only=h;size();document.querySelectorAll('#hands button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.h===h));if(playing){const t=now();hush();rebase(t)}show()};
for(const [id,v] of [['la',la],['lb',lb]]){$(id).innerHTML=Array.from({length:D.bars},(_,i)=>`<option>${i+1}</option>`).join('');$(id).value=v}
const setLoop=()=>{la=+$('la').value;lb=+$('lb').value;if(lb<la){lb=la;$('lb').value=lb}};
const setOn=v=>{loop=v;$('loop').setAttribute('aria-pressed',v);$('bloop').classList.toggle('on',v);$('cl').textContent=v?`${la}–${lb}`:'关'};
$('la').onchange=$('lb').onchange=()=>{setLoop();setOn(true);jump((la-1)*barS)};
$('loop').onclick=()=>{setOn(!loop);if(loop)jump((la-1)*barS)};
$('met').onclick=()=>{met=!met;$('met').setAttribute('aria-pressed',met);mb=Math.ceil(now()/BEAT)};
$('play').onclick=()=>toggle();$('speed').oninput=speed;seek.oninput=()=>{jump(+seek.value);fill(seek)};
const step=d=>jump(clamp(Math.floor(now()/barS+1e-3)+d,0,D.bars-1)*barS);
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('hands').onclick=e=>{if(e.target.dataset.h)setHand(+e.target.dataset.h)};
addEventListener('keydown',e=>{if(/SELECT|INPUT/.test(e.target.tagName)&&e.code!=='Space')return;
  if(e.code==='Space'){e.preventDefault();toggle()}else if(e.code==='ArrowLeft')step(-1);else if(e.code==='ArrowRight')step(1)});
// on a phone, speed and loop live in small panels above the bar
for(const k of ['speed','loop'])$('b'+k).onclick=()=>panel($('p'+k).classList.contains('open')?'':k);
function panel(k){for(const q of ['speed','loop']){$('p'+q).classList.toggle('open',q===k);$('b'+q).setAttribute('aria-expanded',q===k)}}
$('view').addEventListener('click',e=>{if(document.querySelector('.pop.open')){panel('');e.stopPropagation()}},true);
cv.onclick=()=>toggle();
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing&&matchMedia('(pointer:coarse)').matches)toggle(false)});
const ro=new ResizeObserver(()=>{size();show()});
if(location.hash==='#video')document.body.classList.add('video');
setOn(false);size();speed();setHand(0);jump(0);ro.observe($('view'));
setInterval(pump,25);(function f(){if(playing)show();requestAnimationFrame(f)})();

/* ---------- hooks for tools/make_video.py and tests ---------- */
window.player={END,N,HANDS,now,
  hidden:()=>N.filter(n=>{const v=views.find(v=>!v.h||v.h===n.h);if(!v)return false;const x=keyX(n.m),l=v.cam(n.t);return x-WHITE/2<l-1||x+WHITE/2>l+v.w/v.s+1}).length,       // strokes outside the picture
  renderAt(t){pos=t;show()},toggle,
  async loudness(from,to,...g){const a=new OfflineAudioContext(1,(to-from+1)*44100,44100);await load(a);const v=bus(a,...g);N.forEach(n=>n.v&&n.t>=from&&n.t<to&&tone(a,v,n,n.t-from,n.end-n.t));
    const d=(await a.startRendering()).getChannelData(0);let p=0,s=0;for(const x of d){p=Math.max(p,Math.abs(x));s+=x*x}return{peak:+p.toFixed(2),rms_dB:+(10*Math.log10(s/d.length)).toFixed(1)}},
  async wav(speed){
  const tail=2,a=new OfflineAudioContext(1,Math.ceil((END/speed+tail)*44100),44100);await load(a);const v=a.createGain();v.gain.value=.5;v.connect(a.destination);
  N.forEach(n=>n.v&&tone(a,v,n,n.t/speed,(n.end-n.t)/speed));const d=(await a.startRendering()).getChannelData(0);let pk=0;for(const x of d)pk=Math.max(pk,Math.abs(x));
  const i=new Int16Array(d.length);for(let j=0;j<d.length;j++)i[j]=d[j]/pk*29000;const u=new Uint8Array(i.buffer);let s='';for(let j=0;j<u.length;j+=32768)s+=String.fromCharCode(...u.subarray(j,j+32768));return btoa(s)}};
