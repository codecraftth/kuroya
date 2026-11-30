(()=>{'use strict';
 const root=document.getElementById('app');if(!root)return;
 const base='assets/mascot-v121/';let sound=true,audio=null,frame=0,activePanel=null;
 try{sound=localStorage.getItem('cc121-sound')!=='off'}catch(e){}
 const locale=()=>document.documentElement.lang==='en'||(typeof ccLang!=='undefined'&&ccLang==='en');
 const msg={hello:['สวัสดีค่ะ กดฉันหรือเลือกปุ่มด้านล่างได้เลยนะคะ','Hello! Tap me or choose a button below.'],tip:['ลองอ่านทีละหัวข้อ แล้วทดลองเขียนโค้ดตามดูนะคะ','Read one section at a time, then try the code yourself.'],cheer:['เก่งมากค่ะ ค่อย ๆ เรียนไปด้วยกันนะคะ สู้ ๆ!','Great work! Keep learning one step at a time.'],found:['เจอข้อความที่น่าจะเกี่ยวข้องในบทนี้ค่ะ: ','I found a possibly relevant passage in this lesson: '],missing:['ยังหาคำตอบในบทนี้ไม่เจอค่ะ ลองพิมพ์ชื่อหัวข้อหรือคำสั้น ๆ อีกครั้งนะคะ','No match in this lesson. Try a shorter keyword or section title.']};
 function str(k){return msg[k][locale()?1:0]}
 function speak(panel,key,pose,text){
  let face=panel.querySelector('.cc121-avatar'),img=face.querySelector('img'),bubble=panel.querySelector('.cc121-message');img.src=base+pose+'.webp';bubble.textContent=text||str(key);
  face.classList.remove('is-reacting','is-speaking');void face.offsetWidth;face.classList.add('is-reacting');setTimeout(()=>face.classList.remove('is-reacting'),550);
  if(audio){audio.pause();audio=null}if(!sound)return;
  audio=new Audio(base+key+'.mp3');let current=audio;face.classList.add('is-speaking');const done=()=>{face.classList.remove('is-speaking');if(audio===current)audio=null};current.addEventListener('ended',done,{once:true});current.addEventListener('error',done,{once:true});const promise=current.play();if(promise)promise.catch(done);
 }
 const exclude='.cc56-pre,.cc58-video,.lesson-check,form,fieldset,pre,code,[class*="quiz"],[class*="exam"],.cc121-companion';
 function findAnswer(q){
  let article=document.querySelector('.main:is(.view-lesson,.view-cppunit) .lesson-layout article');if(!article)return null;
  const clean=s=>s.toLowerCase().replace(/[^\p{L}\p{N}+#_.]+/gu,' ').trim();q=clean(q);if(q.length<2)return null;
  const stop=new Set(['คือ','อะไร','อย่างไร','ยังไง','ไหม','มั้ย','อธิบาย','หน่อย','ครับ','ค่ะ','เรื่อง','บทเรียน','the','what','how','please','about','is','are']);
  let parts=q.split(/\s+/).filter(x=>x.length>=2&&!stop.has(x));
  try{let seg=new Intl.Segmenter('th',{granularity:'word'});parts.push(...Array.from(seg.segment(q)).filter(x=>x.isWordLike).map(x=>x.segment).filter(x=>x.length>=3&&!stop.has(x)))}catch(e){}
  parts=[...new Set(parts)];if(!parts.length)return null;
  let best=null,score=0;for(const p of article.querySelectorAll('p')){if(p.closest(exclude))continue;let text=p.textContent.replace(/\s+/g,' ').trim();if(text.length<20||text.length>1100)continue;let content=clean(text),n=parts.reduce((v,x)=>v+(content.includes(x)?Math.min(x.length,12):0),0);if(n>score){score=n;best=text}}
  return score>=3&&best?(best.length>250?best.slice(0,247)+'…':best):null;
 }
 function install(){frame=0;if(activePanel&&!activePanel.isConnected){if(audio)audio.pause();audio=null;activePanel=null}let main=document.querySelector('.main:is(.view-lesson,.view-cppunit) .lesson-layout'),aside=main?.querySelector(':scope > .lesson-aside');if(!aside||aside.querySelector('.cc121-companion'))return;
  const en=locale(),panel=document.createElement('section');panel.className='cc121-companion';panel.setAttribute('aria-label',en?'Lesson companion':'เพื่อนช่วยเรียนในบทนี้');
  panel.innerHTML=`<div class="cc121-top"><span class="cc121-kicker">CODECRAFT FRIEND</span><button type="button" class="cc121-sound"></button></div><button type="button" class="cc121-avatar" aria-label="${en?'Tap the character':'กดตัวละครเพื่อทักทาย'}"><img src="${base}smile.webp" alt=""></button><p class="cc121-message" role="status" aria-live="polite"></p><div class="cc121-buttons"><button type="button" data-say="tip">${en?'Study tip':'แนะนำ'}</button><button type="button" data-say="cheer">${en?'Cheer me on':'ให้กำลังใจ'}</button></div><form class="cc121-form"><input aria-label="${en?'Search this lesson':'ถามจากเนื้อหาในบทเรียน'}" placeholder="${en?'Ask this lesson…':'ถามจากบทนี้…'}" maxlength="180"><button class="cc121-send" type="submit">${en?'Ask':'ถาม'}</button></form><small class="cc121-note">${en?'Searches this lesson on this device; not AI. Voice is in Thai.':'ค้นจากเนื้อหาในบทนี้บนเครื่อง ไม่ใช่ AI · เสียงภาษาไทย'}</small>`;
  aside.append(panel);activePanel=panel;panel.querySelector('.cc121-message').textContent=str('hello');const soundbtn=panel.querySelector('.cc121-sound');function soundLabel(){soundbtn.textContent=sound?(en?'Sound on':'เสียงเปิด'):(en?'Sound off':'เสียงปิด');soundbtn.setAttribute('aria-pressed',String(sound))}soundLabel();
  soundbtn.addEventListener('click',()=>{sound=!sound;try{localStorage.setItem('cc121-sound',sound?'on':'off')}catch(e){}if(!sound&&audio){audio.pause();audio=null;panel.querySelector('.cc121-avatar').classList.remove('is-speaking')}soundLabel()});
  panel.querySelector('.cc121-avatar').addEventListener('click',()=>speak(panel,'hello','smile'));
  panel.querySelector('[data-say=tip]').addEventListener('click',()=>speak(panel,'tip','teach'));
  panel.querySelector('[data-say=cheer]').addEventListener('click',()=>speak(panel,'cheer','smile'));
  panel.querySelector('form').addEventListener('submit',e=>{e.preventDefault();let val=panel.querySelector('input').value.trim();if(!val){panel.querySelector('input').focus();return}let found=findAnswer(val);speak(panel,found?'found':'not-found',found?'teach':'think',found?str('found')+found:str('missing'))});
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(install)}new MutationObserver(schedule).observe(root,{childList:true,subtree:true});addEventListener('hashchange',schedule);schedule();
})();
