const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)],LS=localStorage,R=document.documentElement;
let muted=LS.qaMute==='1',ac;
function tone(f,d=.12,t='sine'){if(muted)return;try{ac=ac||new AudioContext();const o=ac.createOscillator(),g=ac.createGain();o.type=t;o.frequency.value=f;g.gain.value=.05;o.connect(g);g.connect(ac.destination);o.start();g.gain.exponentialRampToValueAtTime(.0001,ac.currentTime+d);o.stop(ac.currentTime+d)}catch(e){}}
const fan=()=>[523,659,784,1047].forEach((f,i)=>setTimeout(()=>tone(f,.25),i*130));
function syncMute(){const b=$('#mute');if(b)b.textContent=muted?'🔇':'🔊'}
document.addEventListener('click',e=>{
 if(e.target.closest('#mute')){muted=!muted;LS.qaMute=muted?'1':'0';syncMute();tone(600)}
 if(e.target.closest('#theme')){R.dataset.theme=LS.qaTheme=R.dataset.theme==='dark'?'light':'dark'}
 if(e.target.closest('#accent')){const l=['purple','ocean','sunset'];R.dataset.accent=LS.qaAccent=l[(l.indexOf(R.dataset.accent)+1)%3]}
 const f=e.target.closest('.chipb');if(f){$$('.chipb').forEach(b=>b.classList.toggle('on',b===f));const k=f.dataset.f;$$('.rev').forEach(r=>r.hidden=k!=='ALL'&&r.dataset.s!==k)}
});
syncMute();
const nm=$('#name');if(nm){nm.value=LS.qaName||'';nm.addEventListener('input',()=>LS.qaName=nm.value)}
const qf=$('#quizform');
if(qf){
 const cards=$$('.qcard'),n=cards.length,limit=+qf.dataset.limit,t0=Date.now();let i=0;
 const show=k=>{i=k;cards.forEach((c,j)=>c.hidden=j!==i);$('#prev').disabled=i===0;$('#next').hidden=i===n-1;$('#finish').hidden=i!==n-1;
  $('#bar').style.width=(i+1)/n*100+'%';$('#qnum').textContent=`Question ${i+1} of ${n}`;count()};
 const count=()=>$('#answered').textContent=`${$$('input:checked',qf).length} of ${n} answered`;
 $('#next').onclick=()=>{tone(440);show(i+1)};$('#prev').onclick=()=>{tone(380);show(i-1)};
 qf.addEventListener('change',()=>{tone(620);count()});
 const send=()=>{$('#elapsed').value=Math.round((Date.now()-t0)/1000);HTMLFormElement.prototype.submit.call(qf)};
 $('#finish').onclick=()=>{const left=n-$$('input:checked',qf).length;if(!left||confirm(`${left} question(s) unanswered. Submit anyway?`))send()};
 if(limit){const T=$('#timer'),tick=()=>{const r=Math.max(0,limit-Math.round((Date.now()-t0)/1000));T.textContent=`${Math.floor(r/60)}:${String(r%60).padStart(2,'0')}`;T.classList.toggle('warn',r<=10);if(!r){clearInterval(iv);send()}};const iv=setInterval(tick,500);tick()}
 show(0);
}
const gs=$('#gsave');
if(gs){const g=JSON.parse(gs.dataset.game),h=JSON.parse(LS.qaHistory||'[]');if(!h.some(x=>x.id===g.id)){h.unshift(g);LS.qaHistory=JSON.stringify(h.slice(0,100))}fan()}
const hs=$('#hist');
if(hs){const h=JSON.parse(LS.qaHistory||'[]');if(h.length){$('.empty').hidden=true;const best=Math.max(...h.map(x=>x.score)),avg=Math.round(h.reduce((a,x)=>a+x.acc,0)/h.length);
 hs.innerHTML=`<div class="stats s7"><div class="glass stat"><strong>${h.length}</strong><span>Games</span></div><div class="glass stat"><strong>${best}</strong><span>Best score</span></div><div class="glass stat"><strong>${avg}%</strong><span>Avg accuracy</span></div></div><div class="ranks">`+
 h.map(x=>`<a class="glass rankc" href="/results/${x.id}" style="text-decoration:none"><div><strong>${x.cat} · ${x.diff}</strong><span class="muted small">${new Date(x.ts*1000).toLocaleString()} · ${x.correct}/${x.total} correct</span></div><span class="pts">${x.score}</span></a>`).join('')+`</div>`}}
