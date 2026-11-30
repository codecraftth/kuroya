/* Display the local owner's profile photo in the header and suppress routine sharing panels. */
(function(){'use strict';
const style=document.createElement('style');
style.textContent=`
.cc94-auto-status:not(.cc95-error),.cc70-photo-control:not(.cc95-error),.cc64-sharing:not(.cc95-error){display:none!important}
.cc94-auto-status.cc95-error>p:first-child{display:none!important}
.top-avatar{overflow:hidden;flex:0 0 34px}
.top-avatar img{display:block;width:100%;height:100%;object-fit:cover;border-radius:50%}
@media(max-width:760px){.top-avatar{display:grid!important;flex:0 0 34px}}
`;
document.head.append(style);
let badPhoto='';
function update(){
 const avatar=document.querySelector('.top-avatar');
 if(avatar){
  let photo='';
  try{let id=accountSession?.user?.id,active=localStorage.getItem('cc-active-owner');if(id&&id===active){let value=JSON.parse(localStorage.getItem('codecraft-profile-custom-v22')||'{}').photo;if(typeof value==='string'&&value.length<160000&&/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(value))photo=value}}catch(e){}
  if(photo===badPhoto)photo='';
  const current=avatar.querySelector('img');
  if(photo){if(!current||current.getAttribute('src')!==photo){const image=document.createElement('img');image.alt='';image.onerror=()=>{badPhoto=photo;if(image.isConnected)avatar.textContent='C'};image.src=photo;avatar.replaceChildren(image)}}else if(avatar.textContent!=='C'||current)avatar.textContent='C';
 }
 for(const selector of ['.cc94-auto-status','.cc70-photo-control','.cc64-sharing']){
  const panel=document.querySelector(selector);if(!panel)continue;
  const status=panel.querySelector('[role="status"]');const text=status?.textContent||'';
  const retry=panel.querySelector('[data-retry]');
  let error=/ไม่ได้|ไม่สำเร็จ|ขัดข้อง|could not|failed|error/i.test(text)||!!(retry&&!retry.hidden);
  panel.classList.toggle('cc95-error',error);
 }
}
let pending=false;function schedule(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;update()})}}
const originalRender=render;render=function(){originalRender.apply(this,arguments);update()};
const oldChanged=window.cc64Changed;window.cc64Changed=function(field){oldChanged?.apply(this,arguments);if(field==='photo')update()};
new MutationObserver(schedule).observe(document.body,{childList:true,characterData:true,subtree:true});
window.addEventListener('storage',schedule);window.addEventListener('pageshow',schedule);update();
})();
