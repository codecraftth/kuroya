/* Sync the current owner's actual XP. Admin Lv.50 is a session display override, not XP. */
(function(){'use strict';let busy=false,queued=false,timer=null;
function schedule(delay=350){clearTimeout(timer);timer=setTimeout(ping,delay)}
async function ping(){
 if(busy){queued=true;return}
 if(!navigator.onLine||!accountClient||!accountSession?.user?.id)return;
 let owner=accountSession.user.id;if(localStorage.getItem('cc-active-owner')!==owner)return;
 let xp=Number(G?.xp);if(!Number.isFinite(xp))return;xp=Math.max(0,Math.min(100000000,Math.floor(xp)));busy=true;queued=false;
 try{let {error}=await accountClient.rpc('cc100_roster_ping',{p_xp:xp});if(error)throw error;if(accountSession?.user?.id===owner&&document.getElementById('cc50-roster-output'))await cc50LoadRoster(true)}catch(e){console.warn('Roster status sync failed',e)}finally{busy=false;if(queued)schedule(400)}
}
const save=gSave;gSave=function(...args){let result=save.apply(this,args);schedule();return result};
window.addEventListener('cc99-auth-change',()=>schedule(1000));window.addEventListener('cc75-admin-check',()=>schedule(0));window.addEventListener('online',()=>schedule(0));document.addEventListener('visibilitychange',()=>{if(!document.hidden)schedule(0)});window.addEventListener('storage',e=>{if(e.key===G_KEY)schedule()});setInterval(ping,25000);schedule(1500);
})();
