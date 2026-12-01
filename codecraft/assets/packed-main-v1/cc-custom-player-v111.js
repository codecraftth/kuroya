/* Custom controls for the existing video; watch coverage is still handled separately. */
(()=>{'use strict';
const en=()=>typeof ccLang!=='undefined'&&ccLang==='en';
const tr=(th,eng)=>en()?eng:th;
const fmt=n=>{n=Number.isFinite(n)?Math.max(0,Math.floor(n)):0;return Math.floor(n/60)+':'+String(n%60).padStart(2,'0')};
const icons={play:'<path d="M8 5v14l11-7z"/>',pause:'<path d="M7 5h4v14H7zM14 5h4v14h-4z"/>',volume:'<path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 8c1.5 1 2 2.2 2 4s-.5 3-2 4M18 5c2.2 1.7 3.2 4 3.2 7s-1 5.3-3.2 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',mute:'<path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="m16 9 5 6m0-6-5 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',full:'<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',exit:'<path d="M4 9h5V4M15 4v5h5M20 15h-5v5M9 20v-5H4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'};
function svg(name){return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">'+icons[name]+'</svg>'}
let dispose=()=>{};
function mount(){dispose();dispose=()=>{};if(page!=='lesson'||current!=='variables')return;const shell=document.querySelector('.cc107-screen'),video=shell?.querySelector('video');if(!shell||!video)return;
const bar=document.createElement('div');bar.className='cc111-controls';bar.setAttribute('role','group');bar.setAttribute('aria-label',tr('ควบคุมวิดีโอ','Video controls'));
const seek=document.createElement('input');seek.type='range';seek.className='cc111-seek';seek.min='0';seek.max='210';seek.step='.1';seek.value='0';seek.setAttribute('aria-label',tr('เลื่อนตำแหน่งวิดีโอ','Seek video'));
const row=document.createElement('div');row.className='cc111-row';const play=document.createElement('button'),sound=document.createElement('button'),full=document.createElement('button');for(const b of [play,sound,full]){b.type='button';b.className='cc111-btn'}play.classList.add('cc111-play');sound.classList.add('cc111-sound');full.classList.add('cc111-full');const stamp=document.createElement('span');stamp.className='cc111-time';const spacer=document.createElement('span');spacer.className='cc111-spacer';const vol=document.createElement('input');vol.type='range';vol.className='cc111-volume';vol.min='0';vol.max='1';vol.step='.05';vol.setAttribute('aria-label',tr('ระดับเสียง','Volume'));row.append(play,stamp,spacer,sound,vol,full);bar.append(seek,row);shell.append(bar);
let listeners=[];function on(el,event,fn){el.addEventListener(event,fn);listeners.push(()=>el.removeEventListener(event,fn))}
function label(btn,th,eng){let v=tr(th,eng);btn.setAttribute('aria-label',v);btn.title=v}
function draw(){let duration=Number.isFinite(video.duration)&&video.duration>0?video.duration:210,position=Math.max(0,Math.min(duration,video.currentTime||0));seek.max=String(duration);seek.value=String(position);seek.style.setProperty('--played',`${100*position/duration}%`);seek.setAttribute('aria-valuetext',`${fmt(position)} / ${fmt(duration)}`);stamp.textContent=`${fmt(position)} / ${fmt(duration)}`;play.innerHTML=svg(video.paused?'play':'pause');label(play,video.paused?'เล่น':'หยุดชั่วคราว',video.paused?'Play':'Pause');let muted=video.muted||video.volume===0;sound.innerHTML=svg(muted?'mute':'volume');label(sound,muted?'เปิดเสียง':'ปิดเสียง',muted?'Unmute':'Mute');vol.value=String(video.muted?0:video.volume);vol.style.setProperty('--played',`${(video.muted?0:video.volume)*100}%`);let active=document.fullscreenElement===shell;full.innerHTML=svg(active?'exit':'full');label(full,active?'ออกจากเต็มจอ':'เต็มจอ',active?'Exit fullscreen':'Fullscreen')}
function toggle(){if(video.paused){let promise=video.play();if(promise?.catch)promise.catch(()=>{})}else video.pause();draw()}
function doSeek(){let n=Number(seek.value);if(Number.isFinite(n))video.currentTime=n;draw()}
function doVolume(){video.volume=Number(vol.value);video.muted=video.volume===0;draw()}
function doSound(){video.muted=!video.muted;if(!video.muted&&video.volume===0)video.volume=.8;draw()}
function doFull(){if(document.fullscreenElement===shell){document.exitFullscreen?.().catch(()=>{});return}if(shell.requestFullscreen){shell.requestFullscreen().catch(()=>{if(video.webkitEnterFullscreen)video.webkitEnterFullscreen()})}else if(video.webkitEnterFullscreen)video.webkitEnterFullscreen()}
on(play,'click',toggle);on(video,'click',toggle);on(seek,'input',doSeek);on(vol,'input',doVolume);on(sound,'click',doSound);on(full,'click',doFull);for(const e of ['timeupdate','durationchange','loadedmetadata','play','pause','volumechange','ended','seeked'])on(video,e,draw);on(document,'fullscreenchange',draw);draw();video.controls=false;
dispose=()=>{for(const f of listeners)f();bar.remove();video.controls=true};
}
const prior=render;render=function(...args){dispose();dispose=()=>{};const result=prior.apply(this,args);mount();return result};
})();
