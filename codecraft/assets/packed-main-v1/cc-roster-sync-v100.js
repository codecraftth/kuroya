/* Publish only the current account's locally earned XP; admin state is verified by the server. */
(function(){'use strict';let busy=false;
async function ping(){
 if(busy||!navigator.onLine||!accountClient||!accountSession?.user?.id)return;
 let owner=accountSession.user.id;if(localStorage.getItem('cc-active-owner')!==owner)return;
 let xp=Number(G?.xp);if(!Number.isFinite(xp))return;xp=Math.max(0,Math.min(100000000,Math.floor(xp)));busy=true;
 try{let {error}=await accountClient.rpc('cc100_roster_ping',{p_xp:xp});if(error)throw error;if(accountSession?.user?.id===owner&&document.getElementById('cc50-roster-output'))cc50LoadRoster(true)}catch(e){console.warn('Roster status sync failed',e)}finally{busy=false}
}
window.addEventListener('cc99-auth-change',()=>setTimeout(ping,1000));window.addEventListener('cc75-admin-check',()=>setTimeout(ping,0));window.addEventListener('online',ping);document.addEventListener('visibilitychange',ping);setInterval(ping,25000);setTimeout(ping,1500);
})();
