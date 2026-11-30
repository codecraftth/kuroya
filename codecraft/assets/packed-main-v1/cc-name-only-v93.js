/* Name-only roster opt-in. Does not enable full profile sharing. */
(function(){'use strict';
 const t=(th,en)=>typeof ccLang!=='undefined'&&ccLang==='en'?en:th;
 const s={owner:null,enabled:null,busy:false,timer:null,chain:Promise.resolve(),message:'',generation:0};
 const owner=()=>accountSession?.user?.id||null;
 const localName=()=>{try{return (localStorage.getItem('codecraft-portfolio-name')||'').trim().slice(0,60)}catch(e){return ''}};
 function paint(){
  let host=document.getElementById('cc-profile-edit-dialog'); if(!host)return;
  let el=host.querySelector('.cc93-name-only');
  if(!el){el=document.createElement('section');el.className='cc93-name-only';el.innerHTML='<p></p><button type="button" data-enable></button> <button type="button" data-disable></button> <button type="button" data-retry></button><p role="status" aria-live="polite"></p>';host.append(el);el.querySelector('[data-enable]').onclick=enable;el.querySelector('[data-disable]').onclick=disable;el.querySelector('[data-retry]').onclick=update;}
  el.querySelector('p').textContent=t('แสดงเฉพาะชื่อโปรไฟล์ในรายชื่อสถานะ ให้ผู้ที่เข้าสู่ระบบเห็น แยกจากการเผยแพร่รูปและประวัติ','Show only your profile name in the status list to signed-in users. This is separate from sharing your photo and bio.');
  let a=el.querySelector('[data-enable]'),b=el.querySelector('[data-disable]'),r=el.querySelector('[data-retry]');
  a.textContent=t('แสดงชื่อในสถานะ','Show name in status'); b.textContent=t('หยุดแสดงชื่อในสถานะ','Stop showing name in status'); r.textContent=t('ลองส่งชื่ออีกครั้ง','Retry sending name');
  a.hidden=!owner()||s.enabled!==false;b.hidden=!owner()||s.enabled!==true;r.hidden=!owner()||!s.message||s.enabled!==true;a.disabled=b.disabled=r.disabled=s.busy;
  el.querySelector('[role=status]').textContent=s.message||(!owner()?t('เข้าสู่ระบบเพื่อเลือกการแสดงชื่อ','Sign in to choose name visibility'):s.enabled===null?t('กำลังตรวจสถานะชื่อ...','Checking name visibility...'):s.enabled?t('แสดงชื่อในสถานะแล้ว เมื่อแก้ชื่อจะส่งชื่อใหม่','Name shown in status. Name edits are sent automatically.'):t('ยังไม่แสดงชื่อในสถานะ','Name not shown in status'));
 }
 async function check(){let id=owner();if(id===s.owner){paint();return} s.owner=id;s.enabled=null;s.message='';s.generation++;clearTimeout(s.timer);s.chain=Promise.resolve();s.busy=false;paint();if(!id)return;
  try{let {data,error}=await accountClient.rpc('cc93_name_get');if(error)throw error;if(s.owner!==id)return;s.enabled=typeof data==='string';paint()}
  catch(e){if(s.owner===id){s.message=t('ตรวจสถานะชื่อไม่ได้ กรุณาเชื่อมต่อและเปิดหน้านี้ใหม่','Could not check name visibility. Reconnect and reopen this page.');paint()}}
 }
 function enqueue(fn){s.chain=s.chain.then(fn,fn);return s.chain}
 async function enable(){let id=owner(),name=localName();if(!id||id!==s.owner||s.busy||s.enabled!==false)return;if(!name){s.message=t('กรุณากรอกชื่อโปรไฟล์ก่อน','Enter a profile name first.');paint();return}
  if(!confirm(t('ให้ผู้เข้าสู่ระบบคนอื่นเห็นเฉพาะชื่อ “'+name+'” ในรายชื่อสถานะหรือไม่? การเผยแพร่รูปและประวัติใช้การตั้งค่าแยกกัน','Show only the name “'+name+'” to signed-in users in the status list? Photo and bio use separate settings.')))return;
  s.busy=true;s.message='';paint();await enqueue(async()=>{try{if(owner()!==id)return;let {error}=await accountClient.rpc('cc93_name_enable',{p_name:name});if(error)throw error;if(owner()!==id)return;s.enabled=true;if(localName()!==name){clearTimeout(s.timer);s.timer=setTimeout(update,100)}refresh()}catch(e){if(owner()===id)s.message=t('ส่งชื่อไม่สำเร็จ กรุณาลองอีกครั้ง','Could not share name. Try again.')}finally{if(owner()===id){s.busy=false;paint()}}});
 }
 async function disable(){let id=owner();if(!id||id!==s.owner||s.busy||s.enabled!==true)return;clearTimeout(s.timer);s.busy=true;s.message='';paint();await enqueue(async()=>{try{if(owner()!==id)return;let {error}=await accountClient.rpc('cc93_name_disable');if(error)throw error;if(owner()!==id)return;s.enabled=false;refresh()}catch(e){if(owner()===id)s.message=t('หยุดแสดงชื่อไม่สำเร็จ กรุณาลองอีกครั้ง','Could not stop sharing name. Try again.')}finally{if(owner()===id){s.busy=false;paint()}}});
 }
 function update(){let id=owner(),name=localName();if(!id||id!==s.owner||s.enabled!==true)return;if(!name){s.message=t('ชื่อว่างอยู่ กรุณากรอกชื่อเพื่ออัปเดต หรือกดหยุดแสดงชื่อ','Enter a name to update, or stop showing your name.');paint();return}let gen=s.generation;s.message='';paint();enqueue(async()=>{if(owner()!==id||s.enabled!==true||gen!==s.generation)return;try{let {data,error}=await accountClient.rpc('cc93_name_update',{p_name:name});if(error)throw error;if(owner()!==id)return;if(data!==true){s.enabled=false;s.message=t('การแสดงชื่อถูกปิด กรุณาเปิดใหม่หากต้องการ','Name sharing was stopped. Enable it again if desired.')}else refresh()}catch(e){if(owner()===id)s.message=t('ส่งชื่อใหม่ไม่สำเร็จ กรุณาลองอีกครั้ง','Could not send the updated name. Please retry.')}paint()});}
 function refresh(){if(document.getElementById('cc50-roster-output'))cc50LoadRoster(true)}
 const previous=window.cc64Changed;window.cc64Changed=function(field){previous?.(field);if(field==='name'&&s.owner===owner()&&s.enabled===true){clearTimeout(s.timer);s.timer=setTimeout(update,700)}};
 const previousRender=render;render=function(){previousRender();if(page==='account')check()};
})();
