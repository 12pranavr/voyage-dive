// The pen and the words of a drawing. Claude draws freely, where and what it wants. Here the line only gets what a hand gives it, and the words find a place beside their spot where nothing is.
(()=>{
document.head.insertAdjacentHTML('beforeend',`<style>
.note.free{max-width:250px;box-sizing:content-box;text-wrap:balance;padding:0;background:none;box-shadow:none;border-radius:0;color:#15171A;font-size:calc(17px*var(--k,1));font-weight:680;line-height:1.24;letter-spacing:-.15px}
.note.free::before{content:none}.note.free small{display:block;margin-top:1px;font-size:.79em;font-weight:480;line-height:1.3;color:#62676F}
.note.free.lit{color:#fff}.note.free.lit small{color:#C3C7CD}
.note.free.left{text-align:right}
.note.free.pad{padding:5px 9px 6px;border-radius:12px;background:var(--g,#fff);box-shadow:0 0 9px 6px var(--g,#fff)}
.note.free.big{max-width:none;white-space:nowrap;font-size:calc(38px*var(--k,1));font-weight:790;letter-spacing:-.022em;line-height:1.08}.note.free.big small{font-size:.43em;letter-spacing:0;margin-top:5px}
.note.moves{transition:left .24s,top .24s}
</style>`);
// ---- the ground: how light and how full every part of the screen is
let floor=null;const FULL=3;
draw.ground=q=>{const [h,w]=q.n,nums=s=>Uint8Array.from(s,c=>parseInt(c,16));floor={x:q.at[0],y:q.at[1],c:q.c,h,w,lum:nums(q.lum),full:nums(q.full)}};
lies=([x,y,w,h])=>{
  const f=floor;if(!f)return null;const a=clamp(Math.floor((x-f.x)/f.c),0,f.w-1),b=clamp(Math.floor((y-f.y)/f.c),0,f.h-1),c=clamp(Math.ceil((x+w-f.x)/f.c),a+1,f.w),d=clamp(Math.ceil((y+h-f.y)/f.c),b+1,f.h);let n=0,l=0,u=0;
  for(let j=b;j<d;j++)for(let i=a;i<c;i++){const k=j*f.w+i;n++;l+=f.lum[k]/15;u+=f.full[k]>=FULL}
  return {lum:l/n,full:u/n};
};
/** The page itself there, without what is written on it: its lightest tone on a light page, its darkest on a dark one. Words on a full place wipe it clean in this tone, without an edge. */
const paper=(r,dark)=>{const f=floor;if(!f)return'#fff';const all=[];for(let y=r[1]-64;y<=r[1]+r[3]+64;y+=f.c)for(let x=r[0]-64;x<=r[0]+r[2]+64;x+=f.c){const i=Math.floor((x-f.x)/f.c),j=Math.floor((y-f.y)/f.c);if(i>=0&&j>=0&&i<f.w&&j<f.h)all.push(f.lum[j*f.w+i]*17)}all.sort((a,b)=>a-b);const t=dark?Math.min(all[Math.floor(all.length*.12)]??0,46):Math.max(all[Math.floor(all.length*.97)]??255,222);return`rgb(${t},${t},${t})`};
// ---- the pen
const any=n=>(Math.random()-.5)*2*n;
/** The line through these spots, as the stage draws it, in even small steps. */
function walk(p){
  const out=[p[0]];let at=p[0];const go=b=>{const L=Math.hypot(b[0]-at[0],b[1]-at[1]),n=Math.max(1,Math.round(L/6));for(let i=1;i<=n;i++)out.push([at[0]+(b[0]-at[0])*i/n,at[1]+(b[1]-at[1])*i/n]);at=b};
  for(let i=1;i<p.length-1;i++){const a=at,c=p[i],m=[(c[0]+p[i+1][0])/2,(c[1]+p[i+1][1])/2],n=Math.max(2,Math.round((Math.hypot(c[0]-a[0],c[1]-a[1])+Math.hypot(m[0]-c[0],m[1]-c[1]))/6));for(let k=1;k<=n;k++){const t=k/n,u=1-t;out.push([u*u*a[0]+2*u*t*c[0]+t*t*m[0],u*u*a[1]+2*u*t*c[1]+t*t*m[1]])}at=m}
  if(p.length>1)go(p[p.length-1]);return out;
}
const long=w=>{let L=0;for(let i=1;i<w.length;i++)L+=Math.hypot(w[i][0]-w[i-1][0],w[i][1]-w[i-1][1]);return L};
/** A hand is never quite straight: it sways a little on a long way, and trembles a very little all the time. */
function sway(w){
  const L=long(w),A=clamp(L*.007,.35,2.1),f=[0,1,2,3,4,5].map(()=>Math.random()*7),W=clamp(L/5,26,95);let s=0;
  return w.map((a,i)=>{if(i)s+=Math.hypot(a[0]-w[i-1][0],a[1]-w[i-1][1]);const t=s/W;return [a[0]+A*(.65*Math.sin(t+f[0])+.35*Math.sin(2.3*t+f[1]))+.22*Math.sin(s/9+f[4]),a[1]+A*(.65*Math.sin(1.1*t+f[2])+.35*Math.sin(2.1*t+f[3]))+.22*Math.sin(s/11+f[5])]});
}
/** The same line as a felt pen leaves it: thinner where it was quick, a little fuller where it was slow, and thin at both ends. */
function felt(w,wide){
  const L=long(w),f=[Math.random()*7,Math.random()*7],l=[],r=[];let s=0;
  w.forEach((a,i)=>{if(i)s+=Math.hypot(a[0]-w[i-1][0],a[1]-w[i-1][1]);const b=w[Math.max(0,i-1)],c=w[Math.min(w.length-1,i+1)],n=Math.hypot(c[0]-b[0],c[1]-b[1])||1,end=Math.min(1,.5+Math.min(s,L-s)/16),h=wide/2*end*(.93+.17*Math.sin(s/31+f[0])+.09*Math.sin(s/11+f[1]));l.push([a[0]-(c[1]-b[1])/n*h,a[1]+(c[0]-b[0])/n*h]);r.push([a[0]+(c[1]-b[1])/n*h,a[1]-(c[0]-b[0])/n*h])});
  return soft(l)+soft(r.reverse(),'L')+'Z';
}
const soft=(w,go)=>{const n=a=>a[0].toFixed(1)+' '+a[1].toFixed(1);let d=(go||'M')+n(w[0]);for(let i=1;i<w.length-1;i++)d+='Q'+n(w[i])+' '+n([(w[i][0]+w[i+1][0])/2,(w[i][1]+w[i+1][1])/2]);return d+'L'+n(w[w.length-1])},path=w=>soft(w);
/** Colour inside a shape, scribbled from side to side with the same pen. */
function scribble(w){
  const t=-.62+any(.16),c=Math.cos(t),s=Math.sin(t),q=w.map(([x,y])=>[x*c+y*s,-x*s+y*c]),ys=q.map(a=>a[1]),out=[];let turn=0;
  for(let y=Math.min(...ys)+4;y<Math.max(...ys)-2;y+=6.4+any(1.3)){const x=[];for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length];if(a[1]<=y!==b[1]<=y)x.push(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]))}x.sort((a,b)=>a-b);for(let i=0;i+1<x.length;i+=2)if(x[i+1]-x[i]>6){const e=[[x[i]+2.5+any(1.4),y+any(.8)],[x[i+1]-2.5+any(1.4),y+any(.8)]];if(turn++%2)e.reverse();out.push(e.map(([a,b])=>[a*c-b*s,a*s+b*c]))}}
  let d='',last=null;for(const e of out){d+=(last&&Math.hypot(e[0][0]-last[0],e[0][1]-last[1])<22?'L':'M')+e[0].map(n=>n.toFixed(1)).join(' ')+'L'+e[1].map(n=>n.toFixed(1)).join(' ');last=e[1]}return d;
}
const plainLine=draw.line;
draw.line=q=>{
  const p=(Array.isArray(q.p)?q.p:[]).map(a=>[+a?.[0],+a?.[1]]).filter(a=>isFinite(a[0])&&isFinite(a[1]));if(q.id!=null||q.d||!p.length)return plainLine(q);
  let g=joins()?.els.find(e=>e.dataset.kind==='doodle');if(!g){g=layer('doodle');layer('rims',g);layer('inks',g)}
  const w=sway(walk(p)),L=long(w),width=clamp(+q.w||4.5,1,60),delay=+q.delay||0,ms=+q.ms||500;stroke(L<3?smooth(p):path(w),{color:q.color,w:width,ms,delay,into:g});
  const ink=g.children[1].lastChild,rim=g.children[0].lastChild;ink.way=w;
  const dry=n=>{if(!ink.isConnected||rim.style.opacity!=='0')return;if(ink.style.strokeDasharray){if(n)setTimeout(()=>dry(n-1),300);return}ink.setAttribute('d',felt(w,width*1.08));ink.style.fill=ink.getAttribute('stroke');ink.setAttribute('stroke-width','.7')};if(L>=12)setTimeout(()=>dry(9),delay+ms+50);
  const xs=w.map(a=>a[0]),ys=w.map(a=>a[1]),small=Math.max(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))<30;     // a pupil or a button is simply full
  if(q.fill&&small)stroke(path(w)+'Z',{color:q.color,w:width,ms:q.fill,delay:delay+ms,into:g}),g.children[0].lastChild.style.opacity=0,g.children[1].lastChild.style.fill=q.color;
  else if(q.fill){const d=scribble(w);if(d){stroke(d,{color:q.color,w:2.7,ms:q.fill,delay:delay+ms,into:g});const s=g.children[1].lastChild,r=g.children[0].lastChild;r.style.opacity=0;s.style.strokeOpacity=.5;ink.before(s)}}
  settle();
};
// ---- the words of a drawing
// Words that still glide count where they will stand.
const seat=e=>e.at||stands(e);let late=0;const said=()=>[...things.querySelectorAll('.note.free:not(.out)')];
/** When the drawing has grown under words, they step aside. */
function settle(){clearTimeout(late);late=setTimeout(()=>{const ink=inked();for(const e of said()){const [x,y,w,h]=seat(e);if(ink.some(p=>meet(p,[x,y,w,h],1)))seatWords(e,ink)}},40)}
/** The smallest closed shape round this spot: the head for a word about the face, the heart for a word about the heart. A pointer line ends at its edge. */
function shape(P){
  let best=null;for(const p of marks.querySelectorAll('g[data-kind=inks]>path')){
    const w=p.way;if(!w||w.length<8||Math.hypot(w[0][0]-w[w.length-1][0],w[0][1]-w[w.length-1][1])>.2*long(w))continue;let is=false;
    for(let i=0,k=w.length-1;i<w.length;k=i++)if(w[i][1]>P[1]!==w[k][1]>P[1]&&P[0]<(w[k][0]-w[i][0])*(P[1]-w[i][1])/(w[k][1]-w[i][1])+w[i][0])is=!is;
    if(is){const xs=w.map(a=>a[0]),ys=w.map(a=>a[1]),size=(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));if(!best||size<best.size)best={size,w}}
  }return best?.w;
}
/** How far a pointer line runs from F towards P until it is there. */
const reach=(F,P,far,edge)=>{let n=far;if(edge)for(const [a,b] of edge){const x=a-F[0],y=b-F[1],t=(x*(P[0]-F[0])+y*(P[1]-F[1]))/far;if(t>0&&t<n&&Math.abs(x*(P[1]-F[1])-y*(P[0]-F[0]))/far<5)n=t}return n};
const cross=(a,b,c,d)=>{const o=(p,q,r)=>Math.sign((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]));return o(a,b,c)!==o(a,b,d)&&o(c,d,a)!==o(c,d,b)};
seatWords=(el,ink=inked())=>{
  el.classList.remove('pad');const q=el.q,big=q.big,P=[q.r[0]+q.r[2]/2,q.r[1]+q.r[3]/2],old=said().filter(e=>e!==el),bad=[...old.map(seat),...[...things.querySelectorAll('.word:not(.out),.note:not(.free):not(.out)')].map(stands)];
  if(shows(jarvis)){const [p,r,s,v]=stands(jarvis),m=Math.max(s,420);bad.push([p-m/2,r,m,v])}if(shows(card))bad.push(room());for(const e of [ask,task])if(shows(e))bad.push(stands(e));
  let mx=P[0],my=P[1];if(ink.length){mx=my=0;for(const p of ink){mx+=p[0]/ink.length;my+=p[1]/ink.length}}const ox=P[0]-mx,oy=P[1]-my,on=Math.hypot(ox,oy)||1,edge=big?null:shape(P);let best=null,alt=null,a=el.offsetWidth,b=el.offsetHeight;
  const look=(l,o,cost,near)=>{
    if(l<12||o<40||l+a>W()-12||o+b>H()-12)return;const r=[l,o,a,b];if(bad.some(x=>meet(r,x,7)))return;
    if(ink.some(p=>meet(p,r,big?8:6))){const hits=ink.reduce((n,p)=>n+meet(p,r,2),0)+cost/200;if(!alt||hits<alt.hits)alt={l,o,hits,from:P,far:0};return}
    const g=lies(r);cost+=g?230*g.full:0;const from=[clamp(P[0],l,l+a),clamp(P[1],o,o+b)],all=Math.hypot(from[0]-P[0],from[1]-P[1]),far=all&&reach(from,P,all,edge);
    if(!big&&far>26){for(const e of old)if(e.lead&&cross(from,P,...e.lead))cost+=160;for(const x of bad)if(cross(from,P,[x[0],x[1]],[x[0]+x[2],x[1]+x[3]])||cross(from,P,[x[0]+x[2],x[1]],[x[0],x[1]+x[3]]))cost+=400;let n=0;for(const p of ink)if(Math.abs((P[0]-from[0])*(p[1]+4-from[1])-(P[1]-from[1])*(p[0]+4-from[0]))/all<4&&(p[0]+4-from[0])*(P[0]-from[0])+(p[1]+4-from[1])*(P[1]-from[1])>0&&Math.hypot(p[0]+4-from[0],p[1]+4-from[1])<far)n++;cost+=11*n+Math.max(0,far-110)*.9}     // near what they name, even when the line has to pass a stroke on its way
    if(!best||cost<best.cost)best={l,o,cost,from,far,all}};
  const seek=()=>{if(big)for(let d=0;d<=420&&!best;d+=16)for(const [x,y] of d?[[0,-1],[0,1],[1,0],[-1,0],[1,-1],[-1,-1]]:[[0,0]])look(q.r[0]+x*d,q.r[1]+y*d,d);
  else for(let d=9;d<=(best?380:640)&&(!best||d<best.cost+30);d+=13)for(let k=0;k<20;k++){const t=k/20*2*Math.PI,x=Math.cos(t),y=Math.sin(t),away=d+Math.abs(x)*a/2+Math.abs(y)*b/2;look(P[0]+x*away-a/2,P[1]+y*away-b/2,d+16*(1-(x*ox+y*oy)/on)+(Math.abs(x)>.35&&Math.abs(y)>.35?5:0))}
  // Far away or on the Dock: then every small gap near by is looked at as well.
  if(!big&&(!best||best.cost>150))for(let l=P[0]-a-190;l<=P[0]+190;l+=11)for(let o=P[1]-b-190;o<=P[1]+190;o+=11)look(l,o,14+Math.hypot(clamp(P[0],l,l+a)-P[0],clamp(P[1],o,o+b)-P[1]));
  };
  seek();let g=best&&lies([best.l,best.o,a,b]);if(!g||g.full>.02){el.classList.add('pad');a=el.offsetWidth;b=el.offsetHeight;best=null;seek();g=best&&lies([best.l,best.o,a,b]);if(g&&g.full<=.02){el.classList.remove('pad');a=el.offsetWidth;b=el.offsetHeight}}     // on a full place the words need a ground of their own, and that takes room as well
  best=best||alt||{l:clamp(P[0]+20,12,W()-a-12),o:clamp(P[1]+20,40,H()-b-12),from:P,far:0};if(el.style.left)el.classList.add('moves');el.style.left=best.l+'px';el.style.top=best.o+'px';el.at=[best.l,best.o,a,b];
  g=lies([best.l,best.o,a,b]);const dark=!!g&&g.lum<.5;el.classList.toggle('lit',dark);el.style.setProperty('--g',paper(el.at,dark));el.classList.toggle('left',best.l+a<=P[0]-6);
  const was=el.line;was?.remove();el.line=el.lead=null;
  if(!big&&best.far>(best.far<best.all?20:30)){const f=best.from,u=[(P[0]-f[0])/best.all,(P[1]-f[1])/best.all];let n=best.far-(best.far<best.all?5:3);if(best.far===best.all)for(const p of ink){const x=p[0]+4-f[0],y=p[1]+4-f[1],t=x*u[0]+y*u[1];if(Math.abs(x*u[1]-y*u[0])<7&&t>14&&t>best.far-30&&t-7<n&&t<best.far)n=t-7}const s=[f[0]+u[0]*7,f[1]+u[1]*7],e=[f[0]+u[0]*n,f[1]+u[1]*n],m=[(s[0]+e[0])/2-u[1]*any(n*.07),(s[1]+e[1])/2+u[0]*any(n*.07)];if(n-7>=16){el.lead=[f,e];const h=lies([m[0]-24,m[1]-24,48,48]);el.line=stroke(path(sway(walk([s,m,e]))),{color:h&&h.lum<.5?'#c9ccd1':'#7d828a',w:1.6,ms:200,delay:120});el.line.firstChild.style.opacity=0}}
  const work=works.find(w=>w.els.includes(el));if(work){work.els=work.els.filter(e=>e!==was);if(el.line)work.els.push(el.line);frame(work)}
};
const pill=draw.note;
draw.note=q=>{
  if(!q.keep)return pill(q);const el=document.createElement('div'),[t,s]=String(q.text).split('|').map(x=>x.trim());el.className='note free done'+(q.big?' big':'');el.q=q;
  el.innerHTML=t.split(' ').map((x,i)=>`<u style="animation-delay:${60+i*40}ms">${esc(x)} </u>`).join('')+(s?`<small><u style="animation-delay:${140+t.split(' ').length*40}ms">${esc(s)}</u></small>`:'');things.append(el);
  // As wide as its words, and not as wide as it may be. Measured without the movement it comes with, which makes everything a little smaller.
  const high=()=>el.offsetHeight,was=high();el.style.animation='none';el.style.transform='none';const lines=[...el.querySelectorAll('u')].flatMap(u=>[...u.getClientRects()]);let w=Math.ceil(Math.max(...lines.map(r=>r.right))-Math.min(...lines.map(r=>r.left)))+1;el.style.width=w+'px';for(let i=0;i<12&&high()>was;i++)el.style.width=++w+'px';el.style.animation=el.style.transform='';seatWords(el);
};
})();
