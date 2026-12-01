(()=>{'use strict';
 const box=document.querySelector('.cc-mascot');if(!box)return;
 const img=box.querySelector('.cc-mascot__image'), toggle=box.querySelector('.cc-mascot__switch'), close=box.querySelector('.cc-mascot__hide'),show=box.querySelector('.cc-mascot__show');
 const paths={teacher:'assets/images/mascot/teacher.webp',chibi:'assets/images/mascot/chibi.webp'}; const mq=matchMedia('(max-width:700px)');let manual=false,mode=mq.matches?'chibi':'teacher';
 try{manual=!!localStorage.getItem('cc-mascot-mode');mode=localStorage.getItem('cc-mascot-mode')||mode;if(!paths[mode]){manual=false;mode=mq.matches?'chibi':'teacher'}box.classList.toggle('is-hidden',localStorage.getItem('cc-mascot-hidden')==='1')}catch(e){}
 function paint(){box.classList.toggle('is-chibi',mode==='chibi');img.src=paths[mode];toggle.setAttribute('aria-label',mode==='teacher'?'เปลี่ยนเป็นตัวละครจิบิ':'เปลี่ยนเป็นตัวละครเต็มตัว');toggle.title=toggle.getAttribute('aria-label')}
 toggle.addEventListener('click',()=>{mode=mode==='teacher'?'chibi':'teacher';manual=true;try{localStorage.setItem('cc-mascot-mode',mode)}catch(e){}paint()});
 close.addEventListener('click',()=>{box.classList.add('is-hidden');try{localStorage.setItem('cc-mascot-hidden','1')}catch(e){}show.focus()});
 show.addEventListener('click',()=>{box.classList.remove('is-hidden');try{localStorage.removeItem('cc-mascot-hidden')}catch(e){}close.focus()});
 mq.addEventListener('change',()=>{if(!manual){mode=mq.matches?'chibi':'teacher';paint()}});paint();
})();
