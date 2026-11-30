/* Admin access is activated by a server-side membership check for the current auth session.
   Level and gates below are presentation/access overrides, not recorded as exam passes or XP. */
(function(){'use strict';
const actualLevel=gLevel,locked=lessonLocked,languageIsLocked=languageLocked,prerequisite=prerequisitesComplete,cppCompleted=cppReady;
prerequisitesComplete=function(){return window.cc75Active?.()?true:prerequisite()};
cppReady=function(){return window.cc75Active?.()?true:cppCompleted()};
gLevel=function(){return window.cc75Active?.()?50:actualLevel()};
lessonLocked=function(id){return window.cc75Active?.()?false:locked(id)};
languageLocked=function(id){return window.cc75Active?.()?false:languageIsLocked(id)};
gMultiplier=function(){const level=actualLevel();return level===0?1:1+(level-1)*.125};
window.addEventListener('cc75-admin-check',()=>{if(typeof gBadges==='function')gBadges()});
})();
