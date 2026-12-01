(()=>{
 'use strict';
 let layout=null,frame=0;
 const request=()=>{if(!frame)frame=requestAnimationFrame(update)};
 function update(){
  frame=0;
  const next=document.querySelector('.main:is(.view-lesson,.view-cppunit) .lesson-layout:has(.cc58-video)');
  if(layout!==next){layout?.classList.remove('cc116-video-focus');layout=next}
  if(!layout)return;
  const player=layout.querySelector('.cc107-player-shell:not([hidden]) .cc107-screen');
  const screen=(player&&player.getClientRects().length)?player:layout.querySelector('.cc105-empty:not([hidden])');
  if(!screen || innerWidth<=1150 || !screen.getClientRects().length){layout.classList.remove('cc116-video-focus');return}
  const r=screen.getBoundingClientRect(),active=layout.classList.contains('cc116-video-focus');
  const visible=active ? r.top<innerHeight+90 && r.bottom> -90 : r.top<innerHeight-80 && r.bottom>80;
  if(visible!==active){layout.classList.toggle('cc116-video-focus',visible);request()}
 }
 addEventListener('scroll',request,{passive:true});addEventListener('resize',request,{passive:true});
 new MutationObserver(request).observe(document.getElementById('app'),{childList:true,subtree:true,attributes:true,attributeFilter:['hidden']});
 request();
})();
