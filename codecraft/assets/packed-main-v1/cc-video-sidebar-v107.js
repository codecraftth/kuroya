/* Chapter sidebar and device-local resume. Resume position is not watched coverage. */
(()=>{'use strict';
const tr=(th,en)=>typeof ccLang!=='undefined'&&ccLang==='en'?en:th;
const clock=v=>{v=Math.max(0,Math.floor(Number(v)||0));return Math.floor(v/60)+':'+String(v%60).padStart(2,'0')};
const owner=()=>{try{return accountSession?.user?.id||'guest'}catch(_){return 'guest'}};
const positionKey=id=>'cc-video-resume:c-variables-v1:'+id;
function positionFromPrevious(id){try{let a=JSON.parse(localStorage.getItem('cc-video-coverage:c-variables-v1:'+id)||'{}').ranges;if(!Array.isArray(a)||!a.length)return 0;let first=a.filter(x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite)).sort((a,b)=>a[0]-b[0])[0];return first&&first[0]<=.6?Math.max(0,Math.min(210,first[1])):0}catch(_){return 0}}
function readPosition(id){try{let v=JSON.parse(localStorage.getItem(positionKey(id))||'null');if(v&&v.version===1&&Number.isFinite(v.position)&&v.position>=0&&v.position<=210)return v.position}catch(_){}return positionFromPrevious(id)}
let dispose=()=>{};
function mount(){dispose();dispose=()=>{};if(page!=='lesson'||current!=='variables')return;
 const section=document.querySelector('.cc102-video'),video=section?.querySelector('video'),progress=section?.querySelector('.cc105-video-progress'),chapters=section?.querySelector('.cc104-chapters'),language=section?.querySelector('.cc105-video-language');if(!section||!video||!progress||!chapters)return;
 const user=owner();let restoring=true,lastSave=0;
 let toolbar=document.createElement('div');toolbar.className='cc107-toolbar';let now=document.createElement('span');now.className='cc107-current';let toggle=document.createElement('button');toggle.type='button';toggle.className='cc107-toggle';toggle.setAttribute('aria-controls','cc107-sidebar');toolbar.append(now,toggle);language?.after(toolbar);
 let shell=document.createElement('div');shell.className='cc107-player-shell';let screen=document.createElement('div');screen.className='cc107-screen';let side=document.createElement('aside');side.className='cc107-sidebar';side.id='cc107-sidebar';side.setAttribute('aria-label',tr('Chapters และความคืบหน้าวิดีโอ','Chapters and video progress'));video.before(shell);shell.append(screen,side);screen.append(video);side.append(progress,chapters);
 let note=document.createElement('p');note.className='cc107-note';note.textContent=tr('ดูสะสมคิดจากช่วงที่เล่นจริง จึงอาจต่างจากตำแหน่งคลิปเมื่อข้ามช่วง','Watched progress counts played sections, so it may differ from the video position after seeking.');progress.append(note);
 let panelOpen=true;try{panelOpen=localStorage.getItem('cc-video-sidebar-open')!=='0'}catch(_){}
 function showPanel(open){panelOpen=open;shell.classList.toggle('is-collapsed',!open);side.hidden=!open;toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?tr('ซ่อน Chapters ›','Hide chapters ›'):tr('แสดง Chapters ‹','Show chapters ‹');try{localStorage.setItem('cc-video-sidebar-open',open?'1':'0')}catch(_){}}
 function highlight(){let pos=Number(video.currentTime)||0;now.textContent=tr('ตำแหน่งคลิป ','Video position ')+clock(pos)+' / 3:30';chapters.querySelectorAll('.cc104-chapter').forEach(button=>{let a=Number(button.dataset.start),b=Number(button.dataset.end),active=pos>=a&&(pos<b||(b===210&&pos>=210));button.classList.toggle('is-current',active);if(active)button.setAttribute('aria-current','true');else button.removeAttribute('aria-current')})}
 function save(force=false){if(restoring||owner()!==user||video.seeking||!Number.isFinite(video.currentTime))return;let nowTime=Date.now();if(!force&&nowTime-lastSave<800)return;lastSave=nowTime;try{localStorage.setItem(positionKey(user),JSON.stringify({version:1,position:Math.max(0,Math.min(210,video.currentTime))}))}catch(_){} }
 function onTime(){highlight();save()}
 function onSeeked(){if(restoring)restoring=false;highlight();save(true)}
 function onPause(){highlight();save(true)}
 function onHidden(){if(document.hidden)save(true)}
 function onLeave(){save(true)}
 function restore(){let pos=readPosition(user);if(owner()!==user)return;if(pos>.01&&Number.isFinite(video.duration)){try{video.currentTime=Math.min(pos,video.duration);if(!video.seeking){restoring=false;highlight();save(true)}return}catch(_){}}restoring=false;highlight();save(true)}
 function onLanguage(){let show=!video.hidden;shell.hidden=!show;toolbar.hidden=!show}
 toggle.addEventListener('click',()=>showPanel(!panelOpen));video.addEventListener('timeupdate',onTime);video.addEventListener('seeked',onSeeked);video.addEventListener('pause',onPause);video.addEventListener('ended',onPause);video.addEventListener('loadedmetadata',restore);document.addEventListener('visibilitychange',onHidden);window.addEventListener('pagehide',onLeave);language?.addEventListener('click',onLanguage);
 showPanel(panelOpen);onLanguage();highlight();if(video.readyState>=1)restore();
 dispose=()=>{save(true);video.removeEventListener('timeupdate',onTime);video.removeEventListener('seeked',onSeeked);video.removeEventListener('pause',onPause);video.removeEventListener('ended',onPause);video.removeEventListener('loadedmetadata',restore);document.removeEventListener('visibilitychange',onHidden);window.removeEventListener('pagehide',onLeave);language?.removeEventListener('click',onLanguage);note.remove();if(shell.parentNode){if(screen.contains(video))shell.before(video);if(side.contains(progress))video.after(progress);if(side.contains(chapters)){if(progress.isConnected)progress.after(chapters);else video.after(chapters)}}shell.remove();toolbar.remove()};
}
const prior=render;render=function(...args){dispose();dispose=()=>{};let result=prior.apply(this,args);mount();return result};window.addEventListener('cc99-auth-change',()=>{dispose();dispose=()=>{}},true);window.addEventListener('cc99-auth-change',()=>queueMicrotask(()=>{if(page==='lesson'&&current==='variables')render()}));
})();
