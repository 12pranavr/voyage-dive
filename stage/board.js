// The board: a drawing that explains something. Claude only says what is on it: a title, steps, doodles, words. Where everything stands, how big it is and which colour can be read there is decided here, by measuring.
// So nothing can lie on something else: every step has a cell of its own, and the board gets a place of its own on the screen.
(()=>{
document.head.insertAdjacentHTML('beforeend', `<style>
.board{position:absolute;z-index:22;--ink:#121315;--low:#666B73;--thin:#9BA1A8;color:var(--ink);line-height:1.25;text-align:left;letter-spacing:0}
.board.dk{--ink:#fff;--low:#B9BDC4;--thin:#8D939B}
.board.solid{box-sizing:border-box;background:#fff;border-radius:1.5em;padding:1.5em 1.7em 1.6em;box-shadow:0 20px 60px rgba(0,0,0,.36),0 0 0 1px rgba(0,0,0,.08)}
.board>*,.board section>*{animation:bin .3s ease-out both;animation-delay:var(--d,0ms)}
@keyframes bin{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
.board.out{opacity:0;transition:opacity .2s}
.board h2{margin:0;font-size:2.05em;font-weight:800;line-height:1.08;letter-spacing:-.012em;text-transform:uppercase}
.board .gl{margin:.35em 0 0;font-size:1em;font-weight:450;color:var(--low)}
.board h4{margin:1.7em 0 0;font-size:1.12em;font-weight:800;color:var(--c);text-transform:uppercase}
.board .row{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:1.4em 2.7em;margin-top:1.45em}
.board section{position:relative;min-width:0;display:grid;grid-template:"h" auto "p" auto "s" auto "g" auto/minmax(0,1fr);align-content:start}
.board h3{grid-area:h;margin:0 0 .45em;font-size:1.1em;font-weight:800;color:var(--c);text-transform:uppercase;white-space:nowrap}
.board h3 b{font-weight:800;margin-right:.5em}
.board .pic{grid-area:p;height:6.9em}.board .pic.no{display:none}.board .pic svg{display:block;width:100%;height:100%;overflow:visible}
.board svg{fill:none;stroke-linecap:round;stroke-linejoin:round}
.board .pic svg{stroke:var(--c);stroke-width:2.1;filter:url(#wob)}
.board .pic text{stroke:none;fill:var(--c);font-weight:700;text-anchor:middle;font-family:inherit}
.board strong{grid-area:s;margin-top:.55em;font-size:1.06em;font-weight:660}
.board small{grid-area:g;margin-top:.18em;font-size:.86em;line-height:1.32;color:var(--low)}
.board .ar{position:absolute;stroke:var(--thin);stroke-width:1.7;width:1.9em;height:1em;left:calc(100% + .4em)}
.board .loop{position:relative;height:2.7em;margin-top:.5em;color:var(--c);font-size:.92em;font-weight:640}
.board .loop svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;stroke:var(--c);stroke-width:1.8}
.board .loop span{position:absolute;left:0;right:0;top:1.62em;text-align:center}
.board .side{display:grid;grid-template-columns:repeat(var(--m,3),minmax(0,1fr));gap:.5em 2em;margin-top:1.5em;font-size:.95em;color:var(--low)}
.board .side b{color:var(--c);font-weight:800;margin-right:.45em;text-transform:uppercase}
.board .foot{margin:1.35em 0 0;font-size:1.12em;font-weight:640}
.board.tall .row{grid-template-columns:minmax(0,1fr);gap:1.5em}
.board.tall section{grid-template:"p h" auto "p s" auto "p g" 1fr/7em minmax(0,1fr);column-gap:1.1em}
.board.tall .pic{height:4.8em}.board.tall h3{margin:.1em 0 0}.board.tall strong{margin-top:.12em}
.board.tall .ar{left:2.55em;top:calc(100% + .28em)!important;transform:rotate(90deg)}
.board.tall .loop{height:1.5em}.board.tall .loop svg{display:none}.board.tall .loop span{top:0;text-align:left}.board.tall .loop span::before{content:"\\21BB  "}
.board.tall .side{grid-template-columns:minmax(0,1fr)}
.board.line h2{font-size:1.15em}.board.line .row{display:flex;gap:2.7em;margin-top:.5em}.board.line :is(.pic,small,.side){display:none}.board.line h3{margin:0}.board.line strong{font-size:.86em;margin-top:.1em;color:var(--low);font-weight:500}.board.line .ar{top:.2em!important}
.board.fig section{grid-template:"h h h" auto "l p r" 1fr "s s s" auto "g g g" auto/minmax(0,11.5em) minmax(0,1fr) minmax(0,11.5em);column-gap:1.7em}
.board.fig .pic{height:var(--ph,21em)}.board.fig .pic svg{stroke-width:1.5}
.board .lb{display:flex;flex-direction:column;justify-content:space-evenly;gap:.7em}.board .lb.l{grid-area:l;text-align:right}.board .lb.r{grid-area:r}
.board .lb div{font-weight:660;line-height:1.2}.board .lb div i{display:block;font-style:normal;font-weight:450;font-size:.84em;color:var(--low);margin-top:.1em}
.board .leads{position:absolute;inset:0;width:100%;height:100%;overflow:visible;stroke:var(--thin);stroke-width:1.3;pointer-events:none}
.note.dark{background:rgba(24,25,28,.95);color:#fff}
.note[data-to]::before{width:auto;height:auto;background:none;animation:none;top:7px;opacity:.75;font-weight:600}.note[data-to=l]::before{content:"\\2190"}.note[data-to=r]{padding:7px 32px 8px 14px}.note[data-to=r]::before{content:"\\2192";left:auto;right:12px}
</style>`);
document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0" style="position:absolute"><filter id="wob" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="1.7" xChannelSelector="R" yChannelSelector="G"/></filter></svg>');

// ---- the ground: how light and how full every part of the screen is (Jarvis reads that from its picture, on this Mac)
let floor=null;const FULL=3;
draw.ground=q=>{const [h,w]=q.n,nums=s=>Uint8Array.from(s,c=>parseInt(c,16));floor={x:q.at[0],y:q.at[1],c:q.c,h,w,lum:nums(q.lum),full:nums(q.full)}};
// What lies under a place: `lum` from dark 0 to light 1, `full` the share of it that has something in it, `mixed` how different its light is.
lies=lie;
function lie([x,y,w,h]){
  const f=floor;if(!f)return null;const a=clamp(Math.floor((x-f.x)/f.c),0,f.w-1),b=clamp(Math.floor((y-f.y)/f.c),0,f.h-1),c=clamp(Math.ceil((x+w-f.x)/f.c),a+1,f.w),d=clamp(Math.ceil((y+h-f.y)/f.c),b+1,f.h);let n=0,l=0,u=0,s=0;
  for(let j=b;j<d;j++)for(let i=a;i<c;i++){const k=j*f.w+i,v=f.lum[k]/15;n++;l+=v;s+=v*v;u+=f.full[k]>=FULL}
  return {lum:l/n,full:u/n,mixed:Math.sqrt(Math.max(0,s/n-(l/n)**2))};
}
const taken=but=>[...(shows(jarvis)?[stands(jarvis)]:[]),...(shows(card)?[room()]:[]),...[ask,task].filter(shows).map(stands),...things.querySelectorAll('.board:not(.out),.note:not(.out),.word:not(.out)')].filter(e=>e!==but).map(e=>e.length?e:stands(e)).concat([...marks.children].filter(g=>!g.classList.contains('out')).map(rect));
/** Every empty place on the screen that cannot be made larger, given to `see`. */
function empties(but,see){
  const f=floor;if(!f)return;const free=new Uint8Array(f.w*f.h),m=.6*f.c;
  for(let j=0;j<f.h;j++)for(let i=0;i<f.w;i++){const y=f.y+j*f.c;free[j*f.w+i]=f.full[j*f.w+i]<FULL&&y>=40&&y+f.c<=H()-6?1:0}
  for(const [x,y,w,h] of taken(but)){const a=Math.max(0,Math.floor((x-m-f.x)/f.c)),b=Math.max(0,Math.floor((y-m-f.y)/f.c)),c=Math.min(f.w,Math.ceil((x+w+m-f.x)/f.c)),d=Math.min(f.h,Math.ceil((y+h+m-f.y)/f.c));for(let j=b;j<d;j++)for(let i=a;i<c;i++)free[j*f.w+i]=0}
  const up=new Int32Array(f.w+1);
  for(let j=0;j<f.h;j++){const st=[];for(let i=0;i<=f.w;i++){up[i]=i<f.w&&free[j*f.w+i]?up[i]+1:0;let s=i;while(st.length&&st[st.length-1][1]>up[i]){const [p,h]=st.pop();see([f.x+p*f.c,f.y+(j-h+1)*f.c,(i-p)*f.c,h*f.c]);s=p}if(up[i]&&(!st.length||st[st.length-1][1]<up[i]))st.push([s,up[i]])}}
}
/** The shapes a board can have, with the room that each needs when its letters are 16 points high. */
function forms(q){
  const n=Math.max(...q.n),all=q.n.reduce((a,b)=>a+b,0),rows=q.n.length;if(all===1)return [['fig',760,470,1]];
  const wide=c=>['wide',c*176+(c-1)*43,96+q.n.reduce((a,m)=>a+Math.ceil(m/c),0)*216+(rows-1)*52+70,1,c];
  return [wide(n),...(n>3?[wide(Math.ceil(n/2))]:[]),['tall',360,96+all*100+40,.86],...(rows===1&&n>1?[['line',n*150+60,86,.5]]:[])];
}
/** The best free place: large, near what it is about, and quiet. Where there is none, a white sheet lies over the quietest part. */
function site(q,but){
  const near=q.near||[W()/2,H()/2],m=18;let best=null;
  empties(but,([x,y,w,h])=>{x+=m;y+=m;w-=2*m;h-=2*m;if(w<240||h<60)return;for(const [kind,a,b,v,cols] of forms(q)){const k=Math.min(1.6,w/a,h/b);if(k<(kind==='line'?.85:.7))continue;const far=Math.hypot(clamp(near[0],x,x+w)-near[0],clamp(near[1],y,y+h)-near[1])/W(),s=v*(.35+k)-.5*far;if(!best||s>best.s)best={s,kind,k,cols,r:[x,y,w,h],a:a*k,b:b*k}}});
  if(best){const [x,y,w,h]=best.r,g=lies(best.r);if(g.mixed<.2){const left=clamp(w-best.a>220?x+(w-best.a)/2:x+(w-best.a)/3,x,x+w-best.a),top=y+Math.max(0,Math.min((h-best.b)*.3,70));return {...best,x:left,y:top,w:best.a,h:y+h-top,dark:g.lum<.5}}}
  const sign=shows(jarvis)?stands(jarvis):[0,0,0,34],top=sign[1]+sign[3]+12,[kind,a,b]=forms(q)[0],low=H()-96,k=clamp(Math.min(W()*.8/a,(low-top)*.92/(b+50)),.62,1.15),w=a*k+3.4*16*k,h=Math.min(b*k+3.2*16*k,low-top),bad=taken(but);let at=null;
  for(let x=16;x<=W()-w-16;x+=36)for(let y=top;y<=Math.max(top,low-h)+1;y+=30){const g=lies([x,y,w,h]),hits=bad.filter(r=>meet([x,y,w,h],r,6)).length,s=(g?.full||0)+3*hits+.35*Math.hypot(x+w/2-near[0],y+h/2-near[1])/W();if(!at||s<at.s)at={s,x,y}}
  return {kind,k,x:at?.x??(W()-w)/2,y:at?.y??top,w,h:low-(at?.y??top),solid:true,dark:false};
}

// ---- colours: one for a light ground, one for a dark one
const TONES={blue:['#1668DC','#74B6FF'],purple:['#7B36DE','#C6A0FF'],orange:['#D65D08','#FFAC5E'],green:['#13823D','#63DE8F'],pink:['#CC2F70','#FF94C0'],teal:['#0A7C84','#5FD8DE'],red:['#CF2E2E','#FF8E85'],yellow:['#A87900','#FFD75A'],brown:['#87572A','#DDB383'],grey:['#5F6368','#BFC3C8'],black:['#17181A','#F5F5F3']},TURN=['blue','purple','orange','green','pink','teal','red','yellow'];
const tone=(b,c)=>(TONES[{'light blue':'blue',white:'black',gray:'grey'}[c]||c]||TONES.blue)[b.dark?1:0];

// ---- doodles. One shape after the other in a box of 120 x 80: r x,y w,h round | c x,y r (ry) | l a line | s a soft curve | p a path | d a dot | t x,y size words. * is filled a little, ~ is thin
const cog=(x,y,R,r,n)=>{let d='';for(let i=0;i<n;i++)for(const [o,q] of [[-.27,r],[-.17,R],[.17,R],[.27,r]]){const t=(i+o)/n*2*Math.PI-Math.PI/2;d+=(d?'L':'M')+(x+Math.cos(t)*q).toFixed(1)+' '+(y+Math.sin(t)*q).toFixed(1)}return d+'Z'};
const DOODLES={
photos:'~r 44,6 52,50 5;~r 36,13 52,50 5;*r 26,20 54,52 5;p M38 58V38l7 6h15l7-6V58q-14 11-29 0z;d 47,51;d 58,51',
cat:'*p M38 60V20l13 10h18l13-10V60Q60 82 38 60Z;d 51,45;d 69,45;l 57,53 60,56 63,53;s 60,56 56,62 51,60;s 60,56 64,62 69,60;~l 26,50 42,53;~l 26,60 42,58;~l 94,50 78,53;~l 94,60 78,58',
dog:'p M40 24q20-10 40 0v26q-4 20-20 20t-20-20z;*p M40 24q-14 0-15 16t9 13q6-3 6-14zM80 24q14 0 15 16t-9 13q-6-3-6-14z;d 52,40;d 68,40;*c 60,52 5 3.6;s 60,56 56,62 51,59;s 60,56 64,62 69,59',
brain:'*p M59 14c-8-8-22-4-22 7-10 0-14 12-7 18-8 7-3 20 8 20 2 10 16 12 21 4zM61 14c8-8 22-4 22 7 10 0 14 12 7 18 8 7 3 20-8 20-2 10-16 12-21 4z;~s 43,28 50,31 50,39;~s 38,47 46,45 50,52;~s 77,28 70,31 70,39;~s 82,47 74,45 70,52',
network:'~l 22,24 58,12 98,28;~l 22,24 58,40 98,28;~l 22,24 58,68 98,54;~l 22,56 58,12 98,54;~l 22,56 58,40 98,54;~l 22,56 58,68 98,28;*c 22,24 7;*c 22,56 7;*c 58,12 7;*c 58,40 7;*c 58,68 7;*c 98,28 7;*c 98,54 7',
chip:'r 36,16 48,48 6;*r 48,28 24,24 3;l 46,16 46,6;l 60,16 60,6;l 74,16 74,6;l 46,64 46,74;l 60,64 60,74;l 74,64 74,74;l 36,26 26,26;l 36,40 26,40;l 36,54 26,54;l 84,26 94,26;l 84,40 94,40;l 84,54 94,54',
robot:'*r 34,20 52,42 10;l 60,20 60,10;d 60,8;c 49,38 5;c 71,38 5;l 50,52 70,52;l 34,34 26,34 26,48 34,48;l 86,34 94,34 94,48 86,48',
person:'*c 60,22 13;p M32 72c0-19 12-29 28-29s28 10 28 29',
people:'c 34,28 9;p M14 66c0-14 9-21 20-21 5 0 9 1 12 4;c 86,28 9;p M106 66c0-14-9-21-20-21-5 0-9 1-12 4;*c 60,24 11;p M36 72c0-17 10-25 24-25s24 8 24 25',
happy:'*c 60,40 30;d 49,33;d 71,33;s 46,47 60,61 74,47',sad:'*c 60,40 30;d 49,34;d 71,34;s 47,57 60,47 73,57',
eye:'p M18 40Q60 2 102 40Q60 78 18 40Z;*c 60,40 14;d 60,40',
chat:'*p M22 10h70q8 0 8 8v28q0 8-8 8H52L36 68V54H22q-8 0-8-8V18q0-8 8-8z;~l 30,26 82,26;~l 30,39 64,39',
mail:'*r 20,14 80,52 6;l 22,19 60,46 98,19',phone:'*r 42,5 36,70 7;~l 42,16 78,16;~l 42,62 78,62;d 60,68.5',
monitor:'*r 18,7 84,50 5;l 60,57 60,72;l 46,72 74,72;l 31,44 47,33 60,39 84,19;l 74,19 84,19 84,29',laptop:'*r 30,12 60,42 4;p M16 66h88l-10-12H26z',
browser:'r 16,9 88,62 6;l 16,24 104,24;d 25,16.5;d 33,16.5;d 41,16.5;*r 26,33 30,28 2;~l 64,37 94,37;~l 64,47 94,47;~l 64,57 82,57',
chart:'l 22,8 22,68 104,68;l 32,56 50,40 64,48 94,18;l 82,18 94,18 94,30',falling:'l 22,8 22,68 104,68;s 30,14 38,42 58,55 98,60;d 98,60',
bars:'l 18,70 104,70;*r 28,48 14,22 2;*r 53,34 14,36 2;*r 78,16 14,54 2',pie:'c 60,40 30;*p M60 40V10A30 30 0 0 1 88 50Z;l 60,40 38,60',
check:'*r 30,6 60,68 6;l 40,22 45,27 53,17;l 62,22 80,22;l 40,41 45,46 53,36;l 62,41 80,41;l 41,55 52,66;l 52,55 41,66;l 62,60 80,60',
document:'*p M36 6h32l16 16v52H36z;l 68,6 68,22 84,22;~l 46,36 74,36;~l 46,48 74,48;~l 46,60 64,60',
book:'*p M60 20C48 10 30 10 18 14v50c12-4 30-4 42 6zM60 20c12-10 30-10 42-6v50c-12-4-30-4-42 6z;~l 28,28 48,30;~l 28,40 48,42;~l 72,30 92,28;~l 72,42 92,40',
pencil:'*p M30 72l4-19L81 6l14 14-46 47z;l 34,53 49,67;l 71,16 85,30',search:'*c 52,33 22;l 68,49 92,73;~s 39,32 42,23 50,20',
gear:'*p '+cog(60,40,33,24,8)+';c 60,40 9',
bulb:'*p M48 54c0-8-12-12-12-27a24 24 0 0 1 48 0c0 15-12 19-12 27z;l 49,62 71,62;l 53,70 67,70;~l 52,28 60,37 68,28;~l 60,37 60,54',
rocket:'*p M60 3c14 10 18 27 14 48H46C42 30 46 13 60 3z;c 60,27 6;p M45 38L32 52v11l14-8M75 38l13 14v11l-14-8;s 54,58 60,77 66,58',
target:'c 54,42 31;c 54,42 20;*c 54,42 8;l 54,42 98,8;l 88,6 88,16 100,18',flag:'l 38,74 38,6;*p M38 8h52l-13 15 13 15H38z',
clock:'*c 60,40 31;l 60,21 60,40 74,48',calendar:'*r 26,13 68,60 6;l 26,30 94,30;l 43,7 43,20;l 77,7 77,20;d 43,43;d 60,43;d 77,43;d 43,59;c 60,59 7;d 77,59',
money:'*r 14,18 92,44 5;c 60,40 13;t 60,46 17 ₹;d 27,40;d 93,40',coin:'*c 60,40 30;~c 60,40 23;t 60,50 29 ₹',
bag:'*p M34 26h52l6 48H28z;p M46 36V20a14 14 0 0 1 28 0v16',cart:'*p M32 22h70L91 52H40z;l 14,10 28,10 40,52;c 48,67 6;c 84,67 6',
shop:'*p M22 8h76l8 23H14z;l 22,31 22,72 98,72 98,31;r 33,45 20,27 1;r 63,43 25,17 2;~l 42,8 38,31;~l 60,8 60,31;~l 78,8 82,31',
house:'*p M28 36L60 9l32 27v37H28z;l 16,46 60,9 104,46;r 52,50 16,23 1',factory:'*p M14 72V38l24 14V38l24 14V38l24 14V9h16v63z;~r 26,58 8,7;~r 48,58 8,7;~r 70,58 8,7',
truck:'*r 10,16 58,42 4;p M68 29h20l16 15v14H68z;*c 30,63 8;*c 86,63 8;~l 76,37 86,37 93,44 76,44 76,37',
car:'*p M8 56V50q0-9 10-11l16-3 15-15q3-3 8-3h22q5 0 9 4l12 14 8 3q7 2 7 9v8z;*c 33,58 10;*c 87,58 10;~l 48,35 58,25 68,25 68,35 48,35;~l 74,35 74,25 81,25 89,35 74,35',
piston:'l 38,5 38,56;l 82,5 82,56;*r 41,18 38,20 3;~l 41,24 79,24;~l 41,29 79,29;l 60,34 70,62;*c 60,34 3;c 60,66 12;*c 70,62 4',
spark:'l 60,3 60,14;*r 51,14 18,20 2;r 54,34 12,10 1;l 60,44 60,51;p M66 44v10h-8;~l 52,58 44,68;~l 61,61 61,74;~l 70,57 79,66',
fuel:'*r 28,8 38,64 4;r 35,16 24,17 2;p M66 32h7q6 0 6 6v18q0 6 6 6t6-6V28L79 15',
camera:'*r 16,22 88,48 7;c 60,46 15;~c 60,46 8;l 42,22 48,11 72,11 78,22;d 92,33',clapper:'*r 22,32 76,41 4;*p M22 31L19 18l73-13 3 13z;~l 38,14 45,27;~l 57,11 64,24;~l 76,8 83,21',
play:'*r 16,10 88,60 8;*p M50 26l26 14-26 14z',music:'l 45,60 45,16 86,7 86,51;*c 36,60 9 7;*c 77,51 9 7',mic:'*r 48,5 24,42 12;p M36 34a24 24 0 0 0 48 0;l 60,58 60,73;l 46,73 74,73',
cloud:'*p M34 63a17 17 0 0 1 0-34 25 25 0 0 1 47-6 20 20 0 0 1 4 40z',server:'*r 30,7 60,19 4;*r 30,31 60,19 4;*r 30,55 60,19 4;d 41,16.5;d 41,40.5;d 41,64.5;~l 62,16.5 80,16.5;~l 62,40.5 80,40.5;~l 62,64.5 80,64.5',
database:'*c 60,16 28 9;p M32 16v46c0 5 12 10 28 10s28-5 28-10V16;~p M32 32c0 5 12 9 28 9s28-4 28-9;~p M32 47c0 5 12 9 28 9s28-4 28-9',
lock:'*r 35,34 50,39 6;p M44 34V23a16 16 0 0 1 32 0v11;d 60,50;l 60,50 60,61',key:'*c 36,40 16;c 36,40 5;l 52,40 104,40 104,53;l 89,40 89,51',
globe:'*c 60,40 31;~c 60,40 13 31;~l 29,40 91,40;~s 34,23 60,29 86,23;~s 34,57 60,51 86,57',heart:'*p M60 71C18 44 28 11 47 11q9 0 13 10 4-10 13-10c19 0 29 33-13 60z',
star:'*p M60 5l10 23 25 3-19 17 5 25-21-13-21 13 5-25-19-17 25-3z',trophy:'*p M42 7h36v21q0 18-18 18T42 28z;p M42 14H27q0 18 17 20M78 14h15q0 18-17 20;l 60,46 60,61;l 50,61 70,61;l 44,72 76,72',
sun:'*c 60,40 15;l 60,6 60,16;l 60,64 60,74;l 26,40 36,40;l 84,40 94,40;l 36,16 43,23;l 84,16 77,23;l 36,64 43,57;l 84,64 77,57',moon:'*p M76 60A31 31 0 1 1 62 9a25 25 0 0 0 14 51z',
plant:'l 60,73 60,36;*p M60 40C40 40 33 28 33 12c17 0 27 9 27 28zM60 52c17 0 28-8 28-24-16 0-28 7-28 24z;l 40,73 80,73',tree:'*p M60 6c19 0 28 13 22 25 9 10-2 23-14 21H52c-12 2-23-11-14-21C32 19 41 6 60 6z;l 55,52 55,73;l 65,52 65,73;~l 60,52 60,34',
drop:'*p M60 5c17 23 25 34 25 45a25 25 0 0 1-50 0C35 39 43 28 60 5z;~s 45,50 47,61 57,65',fire:'*p M60 3c4 17 25 23 25 46a25 25 0 0 1-50 0c0-11 6-15 8-25 5 4 7 8 7 13 8-9 12-20 10-34z;~s 52,68 50,56 60,46 69,58 66,69',
battery:'r 20,22 74,36 6;l 100,33 100,47;*r 27,29 15,22 2;*r 47,29 15,22 2;*r 67,29 15,22 2',bolt:'*p M69 3L35 45h21l-7 32 36-46H64z',
flask:'*p M54 8v22L29 65q-4 8 5 8h52q9 0 5-8L66 30V8z;l 48,8 72,8;~l 41,50 79,50;d 55,61;d 66,57',scales:'l 60,8 60,70;l 42,71 78,71;l 26,17 94,17;*p M26 17L13 45h26zM94 17L81 45h26z',
funnel:'*p M18 9h84L71 44v28l-22-9V44z;~l 30,22 90,22',box:'*p M60 7l39 17v34L60 74 21 58V24z;l 21,24 60,41 99,24;l 60,41 60,74',
thumb:'*p M50 34L62 7q11 0 9 15l-2 10h20q8 0 6 9l-5 23q-2 8-10 8H50z;r 28,34 15,38 3',question:'*c 60,40 31;p M49 31q1-11 11-11t11 10q0 7-7 10-4 2-4 8;d 60,59',
warning:'*p M60 7l40 65H20z;l 60,29 60,50;d 60,60',yes:'*c 60,40 31;l 46,41 56,52 76,29',no:'*c 60,40 31;l 49,29 71,51;l 71,29 49,51',
biscuit:'*c 60,40 31;d 48,28;d 66,24;d 76,41;d 55,44;d 66,58;d 43,54',coffee:'*p M30 27h50v24q0 21-25 21T30 51z;p M80 33h6q11 0 11 10t-11 10h-7;~s 45,19 41,13 45,6;~s 61,19 57,13 61,6',
loop:'p M88 32A30 30 0 0 0 33 27M32 48a30 30 0 0 0 55 5;l 32,12 33,28 49,28;l 88,68 87,52 71,52',plane:'*p M106 8L13 40l29 11 10 24 14-16 23 13z;~l 106,8 42,51 52,75',
steps:'l 14,72 36,72 36,56 58,56 58,40 80,40 80,24 104,24;l 92,16 92,2;*p M92 2h14l-4 5 4 5H92z',
};
const ALSO={examples:'photos',images:'photos',pictures:'photos',data:'database',training:'network',model:'network',ai:'robot',computer:'monitor',screen:'monitor',list:'check',checklist:'check',test:'check',idea:'bulb',lamp:'bulb',growth:'chart',error:'falling',user:'person',team:'people',customer:'person',video:'play',website:'browser',settings:'gear',engine:'piston',cylinder:'piston',electricity:'bolt',energy:'bolt',water:'drop',oil:'drop',mistake:'no',cross:'no',tick:'yes',paper:'document',file:'document',contract:'document',write:'pencil',time:'clock',price:'coin',payment:'money',cash:'money',store:'shop',home:'house',film:'clapper',movie:'clapper',photo:'camera',sound:'music',call:'phone',message:'chat',speech:'chat',email:'mail',internet:'globe',world:'globe',cookie:'biscuit',package:'box',product:'box',goal:'target',win:'trophy',growing:'plant',leaf:'plant',balance:'scales',repeat:'loop',launch:'rocket',stairs:'steps',filter:'funnel',security:'lock',magnifier:'search',danger:'warning',smile:'happy'};
const known=n=>{n=String(n||'').toLowerCase().trim();for(const k of [n,n.replace(/e?s$/,''),n.replace(/s$/,''),n.split(/[ -]/).pop()]){if(Object.hasOwn(DOODLES,k))return DOODLES[k];if(Object.hasOwn(ALSO,k))return DOODLES[ALSO[k]]}return null};
const KINDS={r:'rect',c:'circle',l:'line',s:'curve',p:'path',d:'dot',t:'text',box:'rect',oval:'circle',ellipse:'circle',arc:'curve',polyline:'line'};
/** One shape in words, as something that can be drawn. Nothing else gets through: numbers, and the letters of a path. */
function shape(s){
  const o={};s=s.trim();for(let m;m=s.match(/^(?:([*~])|(fill(?:ed)?|thin|thick|dash(?:ed)?|light blue|[a-z]+)\b)\s*/i);){const w=(m[2]||'').toLowerCase();if(m[1]==='*'||/^fill/.test(w))o.fill=1;else if(m[1]==='~'||w==='thin')o.thin=1;else if(w==='thick')o.thick=1;else if(/^dash/.test(w))o.dash=1;else if(w==='light blue'||w==='white'||w==='gray'||TONES[w])o.color=w;else break;s=s.slice(m[0].length)}
  const m=s.match(/^([a-z]+)\s*(.*)$/is);if(!m)return null;const k=KINDS[m[1].toLowerCase()]||m[1].toLowerCase(),v=(m[2].match(/-?\d*\.?\d+/g)||[]).map(Number),p=[];
  for(let i=0;i+1<v.length;i+=2)p.push([v[i],v[i+1]]);
  if(k==='path'){const d=m[2].trim();return /^M[\sMLHVCSQTAZ0-9.,+-]+$/i.test(d)?{...o,d}:null}
  if(k==='rect'&&v.length>3){const [x,y,w,h]=v,r=Math.min(v[4]??3,w/2,h/2);return {...o,d:`M${x+r} ${y}h${w-2*r}q${r} 0 ${r} ${r}v${h-2*r}q0 ${r} ${-r} ${r}h${2*r-w}q${-r} 0 ${-r} ${-r}v${2*r-h}q0 ${-r} ${r} ${-r}z`}}
  if(k==='circle'&&v.length>2){const [x,y,a,b=a]=v;return {...o,d:`M${x-a} ${y}a${a} ${b} 0 1 1 ${2*a} 0a${a} ${b} 0 1 1 ${-2*a} 0z`}}
  if(k==='dot'&&p.length)return {...o,dot:p[0]};
  if(k==='line'&&p.length>1){const shut=p.length>2&&p[0].join()===p[p.length-1].join();return {...o,d:'M'+p.slice(0,shut?-1:undefined).map(a=>a.join(' ')).join('L')+(shut?'z':'')}}
  if(k==='curve'&&p.length>1)return {...o,d:p.length>2?smooth(p):`M${p[0].join(' ')}L${p[1].join(' ')}`};
  if(k==='text'&&p.length){const t=m[2].match(/^\s*-?[\d.]+\s*,\s*-?[\d.]+\s+(?:(\d{1,2})\s+)?(.+)$/s);return t?{...o,text:t[2].replace(/^["“]|["”]$/g,'').slice(0,24),at:p[0],size:clamp(+t[1]||11,6,40)}:null}
  return null;
}

// ---- the board itself
let plan=null;
const add=(b,tag,cls,html,into=b.el)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;e.style.setProperty('--d',Math.max(0,Math.round(b.t-performance.now()))+'ms');into.append(e);return e};
/** One thing comes after the other, like from a pen. When Claude is faster than the pen, the pen hurries. */
const turn=(b,ms)=>{const now=performance.now();b.t=Math.max(b.t,now);const late=b.t-now;b.t+=late>1500?ms*.35:late>700?ms*.6:ms};
const live=()=>plan&&plan.el.isConnected&&!plan.el.classList.contains('out')?plan:null;
draw.board=q=>{
  q.n=(q.n||[3]).map(n=>clamp(+n||1,1,6)).slice(0,3);const s=site(q),el=document.createElement('div');el.className=`board ${s.kind}${s.solid?' solid':''}${s.dark?' dk':''}`;
  plan={el,q,...s,t:performance.now(),step:0,row:null,rows:0,sec:null};el.style.cssText=`left:${Math.round(s.x)}px;top:${Math.round(s.y)}px;width:${Math.round(s.w)}px;font-size:${(16*s.k).toFixed(2)}px`;things.append(el);
  if(q.title){add(plan,'h2','',esc(q.title));turn(plan,160)}if(q.grey){add(plan,'p','gl',esc(q.grey));turn(plan,120)}fit(plan);
};
function line(b){b.row=add(b,'div','row');b.many=b.q.n[Math.min(b.rows,b.q.n.length-1)];b.row.style.setProperty('--n',Math.min(b.many,b.cols||9));b.rows++;b.row.style.animation='none';return b.row}
draw.row=q=>{const b=live();if(!b)return;b.last=null;const h=add(b,'h4','',esc(q.title||''));h.style.setProperty('--c',tone(b,q.color||'purple'));if(q.grey)add(b,'p','gl',esc(q.grey));turn(b,160);line(b);fit(b)};
draw.step=q=>{
  const b=live();if(!b)return;const row=b.row||line(b),n=row.children.length+1;if(n>b.many){b.many=n;row.style.setProperty('--n',Math.min(n,b.cols||9))}
  const color=q.color||TURN[b.step%TURN.length],sec=document.createElement('section');sec.style.setProperty('--c',tone(b,color));b.sec=sec;
  if(b.last&&b.last.parentNode===row){const a=document.createElementNS(NS,'svg');a.setAttribute('class','ar');a.setAttribute('viewBox','0 0 36 16');a.innerHTML='<path d="M1 9Q16 6 33 8M26 2L34 8L26 14"/>';b.last.append(a);ink(b,a.firstChild,240)}
  row.append(sec);b.step++;const many=b.q.n.reduce((x,y)=>x+y,0)>1;
  if(q.title){add(b,'h3','',(many&&b.rows<2?`<b>${n}</b>`:'')+esc(q.title),sec);turn(b,130)}
  const pic=add(b,'div','pic no','',sec);pic.style.animation='none';const s=document.createElementNS(NS,'svg');b.box=b.kind==='fig'?[200,130]:[120,80];s.setAttribute('viewBox','0 0 '+b.box.join(' '));s.setAttribute('preserveAspectRatio',b.kind==='fig'?'xMidYMid meet':'xMinYMid meet');pic.append(s);b.svg=s;
  if(q.words)add(b,'strong','',esc(q.words),sec);if(q.grey)add(b,'small','',esc(q.grey),sec);b.last=sec;fit(b);
};
/** A stroke that grows. A path that is finished costs nothing more. */
function ink(b,p,ms){const L=p.getTotalLength?.()||0,delay=Math.max(0,b.t-performance.now());if(L<2){p.style.opacity=0;setTimeout(()=>p.style.opacity='',delay);return turn(b,40)}
  const d=clamp(ms||L*3.2,110,520);p.style.strokeDasharray=`${L} ${L+9}`;p.style.strokeDashoffset=L+4;const a=p.animate([{strokeDashoffset:L+4},{strokeDashoffset:0}],{duration:d,delay,easing:'cubic-bezier(.4,.1,.2,1)',fill:'forwards'});a.onfinish=()=>{p.style.strokeDasharray=p.style.strokeDashoffset='';if(p.dataset.dash)p.style.strokeDasharray='5 5';a.cancel()};
  if(p.dataset.fill)p.animate([{fillOpacity:0},{fillOpacity:.15}],{duration:260,delay:delay+d*.7,fill:'both'});turn(b,d*.55)}
function put(b,text,small){
  let into=b.svg;if(!into)return;const first=into.parentNode.classList.contains('no');into.parentNode.classList.remove('no');if(small&&b.kind==='fig'){into=document.createElementNS(NS,'g');into.setAttribute('transform','translate(10 5) scale(1.5)');b.svg.append(into)}
  for(const s of text.split(small?';':/\s*[|;]\s*/)){const o=shape(s);if(!o)continue;const c=o.color?tone(b,o.color):'',e=document.createElementNS(NS,o.text?'text':'path');
    if(o.text){e.setAttribute('x',o.at[0]);e.setAttribute('y',o.at[1]);e.setAttribute('font-size',o.size);e.textContent=o.text;if(c)e.style.fill=c;into.append(e);e.style.opacity=0;setTimeout(()=>e.style.opacity='',Math.max(0,b.t-performance.now()));turn(b,60);continue}
    if(o.dot){const [x,y]=o.dot;e.setAttribute('d',`M${x-1.6} ${y}a1.6 1.6 0 1 1 3.2 0a1.6 1.6 0 1 1-3.2 0z`);e.style.fill=c||'var(--c)';if(c)e.style.stroke=c;into.append(e);ink(b,e,60);continue}
    e.setAttribute('d',o.d);if(c)e.style.stroke=c;if(o.thin)e.style.strokeWidth=1.2;if(o.thick)e.style.strokeWidth=3.4;if(o.dash)e.dataset.dash=1;if(o.fill){e.style.fill=c||'var(--c)';e.style.fillOpacity=.15;e.dataset.fill=1}into.append(e);ink(b,e)}
  if(b.kind==='fig'){const B=b.svg.getBBox(),w=Math.max(B.width+8,110),h=Math.max(B.height+8,72);b.svg.setAttribute('viewBox',`${B.x+B.width/2-w/2} ${B.y+B.height/2-h/2} ${w} ${h}`)}     // the picture fills its place
  if(small&&first&&b.kind!=='fig'&&b.kind!=='tall'){const x=clamp(b.svg.getBBox().x-1.5,0,40);b.svg.setAttribute('viewBox',`${x} 0 120 80`)}
}
draw.pic=q=>{const b=live(),d=known(q.name);if(b&&d){if(!b.sec)draw.step({});put(b,d,true);fit(b)}};
draw.ink=q=>{const b=live();if(b){if(!b.sec)draw.step({});put(b,String(q.text||''));fit(b)}};
draw.loop=q=>{const b=live();if(!b?.row||b.row.children.length<2)return;const l=add(b,'div','loop',`<svg></svg><span>${esc(q.text||'')}</span>`);l.style.setProperty('--c',tone(b,q.color||'green'));l.row=b.row;b.row=null;b.loops=[...(b.loops||[]),l];turn(b,200);fit(b)};
draw.side=q=>{const b=live();if(!b)return;if(q.title){const h=add(b,'h4','',esc(q.title));h.style.setProperty('--c',tone(b,'black'))}const s=add(b,'div','side');const most=Math.floor(b.el.clientWidth/(16*b.k*12.5)),many=q.rows.length;s.style.setProperty('--m',many<=most?many:many===4?2:clamp(most,1,3));q.rows.forEach(([w,t],i)=>{const d=add(b,'div','',`<b>${esc(w)}</b>${esc(t||'')}`,s);d.style.setProperty('--c',tone(b,TURN[i%TURN.length]));turn(b,110)});b.row=null;fit(b)};
draw.foot=q=>{const b=live();if(!b)return;add(b,'p','foot',esc(q.text));turn(b,120);fit(b)};
/** Words at a part of a large picture. They stand in two columns beside it, in the order of their places, each with a thin line. */
draw.label=q=>{const b=live();if(!b?.sec)return;const w=b.box[0];let k=q.x<w/2?'l':'r';const at=k=>b.sec.querySelector('.lb.'+k);if((at(k)?.children.length||0)>4&&(at(k==='l'?'r':'l')?.children.length||0)<4)k=k==='l'?'r':'l';
  if(b.kind!=='fig'){return put(b,`text ${q.x},${q.y} 9 ${q.text}`)}
  const c=at(k)||add(b,'div','lb '+k,'',b.sec);c.style.animation='none';const e=add(b,'div','',esc(q.text)+(q.grey?`<i>${esc(q.grey)}</i>`:''),c);e.at=[q.x,q.y];turn(b,120);[...c.children].sort((a,z)=>a.at[1]-z.at[1]).forEach(x=>c.append(x));fit(b)};
/** Nothing stands over the edge: the letters get smaller until everything has its room. Then the arrows find their ends. */
function fit(b){
  const el=b.el,wide=()=>[...el.querySelectorAll('h3,h2')].some(h=>h.scrollWidth>h.clientWidth+1)||b.row&&b.kind==='line'&&b.row.scrollWidth>el.clientWidth+1,pics=[...el.querySelectorAll('.pic')];
  el.style.setProperty('--ph','21em');for(let i=0;i<3&&b.kind==='fig'&&el.offsetHeight>b.h;i++)el.style.setProperty('--ph',(21-1.5*(i+1))+'em');     // the letters give way before the drawing does
  for(let i=0;i<16&&(el.offsetHeight>b.h||wide())&&16*b.k>9.5;i++){b.k*=.96;el.style.fontSize=(16*b.k).toFixed(2)+'px'}
  for(const p of pics){const s=p.parentNode,a=s.querySelector('.ar'),t=p.offsetHeight?p:s.querySelector('h3')||p;if(a){a.style.top=t.offsetTop+t.offsetHeight/2-8*b.k+'px';const next=s.nextElementSibling;a.style.visibility=b.kind!=='tall'&&next&&next.offsetTop>s.offsetTop+4?'hidden':''}}
  for(const l of b.loops||[]){const c=[...l.row.children],R=l.getBoundingClientRect(),x=e=>{const r=e.getBoundingClientRect();return r.left-R.left+Math.min(r.width,8.4*16*b.k*.92)*.45},s=x(c[c.length-1]),t=x(c[0]),h=R.height*.52,r=9*b.k;l.firstChild.innerHTML=`<path d="M${s} 2V${h-r}Q${s} ${h} ${s-r} ${h}H${t+r}Q${t} ${h} ${t} ${h-r}V3M${t-5*b.k} ${9*b.k}L${t} 2L${t+5*b.k} ${9*b.k}"/>`}
  if(b.kind==='fig'&&b.sec){const S=b.sec.getBoundingClientRect(),M=b.svg.getScreenCTM();let g=b.sec.querySelector('.leads');if(!g){g=document.createElementNS(NS,'svg');g.setAttribute('class','leads');b.sec.append(g)}
    let d='';for(const e of b.sec.querySelectorAll('.lb>div')){const r=e.getBoundingClientRect(),left=e.parentNode.classList.contains('l'),x=(left?r.right+7*b.k:r.left-7*b.k)-S.left,y=r.top+r.height/2-S.top,X=M.a*e.at[0]+M.e-S.left,Y=M.d*e.at[1]+M.f-S.top;d+=`<path d="M${x} ${y}L${X} ${Y}"/><circle cx="${X}" cy="${Y}" r="${2.4*b.k}" style="fill:var(--thin);stroke:none"/>`}g.innerHTML=d}
  const w=works.find(w=>w.els.includes(el));if(w)frame(w);
}
})();
