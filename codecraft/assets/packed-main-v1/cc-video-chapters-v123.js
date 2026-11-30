/* Chapter navigation and device-local watch coverage. This is a learning aid, not an anti-cheating control. */
(()=>{'use strict';
const DURATION=182.8, THRESHOLD=.6;
const chapters=[
 [0,13,'เปิดบทเรียน','Introduction'],[13,31,'ตัวแปรคืออะไร','What is a variable?'],
 [31,70,'ชนิดข้อมูล 4 ประเภท','Four data types'],[70,94,'การประกาศตัวแปร','Declaring variables'],
 [94,121,'ตัวอย่างโปรแกรมภาษา C','C program example'],[121,152,'ลองทดสอบความเข้าใจ','Check your understanding'],
 [152,166,'สรุปชนิดข้อมูล','Summary'],[166,182.8,'ส่งท้ายบทเรียน','Conclusion']
];
const isEn=()=>typeof ccLang!=='undefined'&&ccLang==='en';
const text=(th,en)=>isEn()?en:th;
function owner(){try{return accountSession?.user?.id||'guest'}catch(_){return 'guest'}}
function key(id){return 'cc-video-coverage:c-variables-v2:'+id}
function normalize(input){let arr=(Array.isArray(input)?input:[]).filter(a=>Array.isArray(a)&&a.length===2&&a.every(Number.isFinite)&&a[1]>a[0]).map(a=>[Math.max(0,Math.min(DURATION,a[0])),Math.max(0,Math.min(DURATION,a[1]))]).filter(a=>a[1]>a[0]).sort((a,b)=>a[0]-b[0]);let out=[];for(let [a,b] of arr){let last=out[out.length-1];if(last&&a<=last[1]+.12)last[1]=Math.max(last[1],b);else out.push([a,b])}return out}
function read(k){try{let d=JSON.parse(localStorage.getItem(k)||'{}');return normalize(d.ranges)}catch(_){return []}}
function covered(ranges,a,b){return ranges.reduce((s,[x,y])=>s+Math.max(0,Math.min(y,b)-Math.max(x,a)),0)}
function complete(r){return covered(r,0,DURATION)>=DURATION-THRESHOLD && chapters.every(([a,b])=>covered(r,a,b)>=b-a-.30)}
function clock(v){return Math.floor(v/60)+':'+String(Math.floor(v%60)).padStart(2,'0')}
let cleanup=()=>{};
function install(){
 cleanup();cleanup=()=>{};
 if(page!=='lesson'||current!=='variables')return;
 const section=document.querySelector('.cc102-video'),video=section?.querySelector('video'),exam=document.querySelector('.lesson-check'),form=exam?.querySelector('form');
 if(!section||!video||!exam)return;
 section.querySelectorAll('.cc104-chapters').forEach(el=>el.remove());
 const user=owner(),storageKey=key(user);let ranges=read(storageKey),last=null,buttons=[];
 // Keep an already-completed old lesson unlocked, but do not map partial progress onto a different video.
 if(!ranges.length){try{const old=JSON.parse(localStorage.getItem('cc-video-coverage:c-variables-v1:'+user)||'{}').ranges||[];const good=old.filter(x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite)&&x[1]>x[0]).sort((a,b)=>a[0]-b[0]);let end=0;for(const [a,b] of good){if(a>end+.12)break;end=Math.max(end,b)}if(end>=209.4){ranges=[[0,DURATION]];localStorage.setItem(storageKey,JSON.stringify({version:1,ranges}))}}catch(_){}}
 const container=document.createElement('div');container.className='cc104-chapters';
 const head=document.createElement('div');head.className='cc104-chapters-head';
 const title=document.createElement('h3');title.textContent=text('ช่วงในวิดีโอ','Video chapters');
 const amount=document.createElement('span');amount.className='cc104-amount';head.append(title,amount);
 const progress=document.createElement('progress');progress.max=DURATION;progress.setAttribute('aria-label',text('เวลาวิดีโอที่ดูครบแล้ว','Watched video coverage'));
 const help=document.createElement('p');help.className='cc104-help';help.textContent=text('เลือกช่วงไหนก่อนก็ได้ ดูให้ครบทุกช่วงเพื่อปลดล็อกแบบทดสอบท้ายบท ความคืบหน้าวิดีโอบันทึกในเบราว์เซอร์นี้','Choose any chapter. Watch all sections to unlock the lesson test. Watch progress is saved in this browser.');
 const list=document.createElement('div');list.className='cc104-chapter-list';
 chapters.forEach(([start,end,th,en],i)=>{const button=document.createElement('button');button.type='button';button.className='cc104-chapter';button.dataset.start=String(start);button.dataset.end=String(end);const num=document.createElement('span');num.className='cc104-number';num.textContent=String(i+1).padStart(2,'0');const body=document.createElement('span');body.className='cc104-chapter-text';const label=document.createElement('strong');label.textContent=isEn()?en:th;const detail=document.createElement('small');body.append(label,detail);button.append(num,body);button.addEventListener('click',()=>{last=null;video.currentTime=start;video.play().catch(()=>{});video.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'})});list.append(button);buttons.push({button,detail,start,end})});
 container.append(head,progress,help,list);section.append(container);
 const notice=document.createElement('div');notice.className='cc104-gate';notice.setAttribute('role','status');
 const titleGate=document.createElement('strong'),gateText=document.createElement('p'),back=document.createElement('button');back.type='button';back.className='cc104-back';back.textContent=text('ไปที่วิดีโอ','Go to video');back.addEventListener('click',()=>section.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'}));notice.append(titleGate,gateText,back);if(form)form.before(notice);
 let lastLabel='';
 function update(){let sum=Math.min(DURATION,covered(ranges,0,DURATION)),done=complete(ranges),pct=done?100:Math.floor(sum/DURATION*100);progress.value=sum;amount.textContent=done?text('ดูครบแล้ว','Complete'):text(`ดูแล้ว ${pct}%`,`Watched ${pct}%`);buttons.forEach(({button,detail,start,end})=>{let amount=covered(ranges,start,end),finished=amount>=end-start-.30;button.classList.toggle('is-watched',finished);detail.textContent=`${clock(start)} – ${clock(end)} · ${finished?text('ดูครบแล้ว','Watched'):text(`ดูแล้ว ${Math.floor(Math.min(1,amount/(end-start))*100)}%`,`Watched ${Math.floor(Math.min(1,amount/(end-start))*100)}%`)}`});if(form){form.hidden=!done;form.inert=!done}notice.hidden=done;titleGate.textContent=text('แบบทดสอบท้ายบทถูกล็อก','Lesson test locked');gateText.textContent=text(`ดูวิดีโอให้ครบทุกช่วงก่อน จึงจะทำแบบทดสอบได้ (ดูแล้ว ${pct}%)`,`Watch every chapter to unlock this test (${pct}% watched).`);let str=done?'done':String(pct);if(str!==lastLabel)lastLabel=str}
 function save(){try{ranges=normalize(ranges.concat(read(storageKey)));localStorage.setItem(storageKey,JSON.stringify({version:1,ranges}))}catch(_){}update()}
 function reset(){last=null}
 function mark(allowPaused=false){if(owner()!==user){reset();return}const now=performance.now(),pos=Math.max(0,Math.min(DURATION,video.currentTime));if(video.seeking){reset();return}if(video.paused&&!allowPaused)return;if(last&&pos>last.pos){let delta=pos-last.pos,elapsed=(now-last.time)/1000,rate=Math.max(.1,Math.min(4,video.playbackRate||1));if(elapsed>0&&delta<=elapsed*rate+.30&&elapsed<5){ranges=normalize(ranges.concat([[last.pos,pos]]));save()}}last={pos,time:now}}
 function onPlaying(){last={pos:Math.max(0,Math.min(DURATION,video.currentTime)),time:performance.now()}}
 function onTime(){mark(false)}
 function onPause(){mark(true);reset()}
 function onSeeked(){if(!video.paused)onPlaying();else reset()}
 function onStorage(e){if(e.key===storageKey){ranges=normalize(ranges.concat(read(storageKey)));update()}}
 video.addEventListener('playing',onPlaying);video.addEventListener('timeupdate',onTime);video.addEventListener('seeking',reset);video.addEventListener('seeked',onSeeked);video.addEventListener('pause',onPause);video.addEventListener('ratechange',onSeeked);video.addEventListener('ended',onPause);window.addEventListener('storage',onStorage);update();
 cleanup=()=>{video.removeEventListener('playing',onPlaying);video.removeEventListener('timeupdate',onTime);video.removeEventListener('seeking',reset);video.removeEventListener('seeked',onSeeked);video.removeEventListener('pause',onPause);video.removeEventListener('ratechange',onSeeked);video.removeEventListener('ended',onPause);window.removeEventListener('storage',onStorage);container.remove();notice.remove();if(form){form.hidden=false;form.inert=false}};
}
const previousRender=render;render=function(...args){let result=previousRender.apply(this,args);install();return result};
window.addEventListener('cc99-auth-change',()=>{if(page==='lesson'&&current==='variables')install()});
})();
