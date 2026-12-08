/* เมนูด้านซ้าย: แปลชื่อกลุ่มและชื่อเมนูเป็นอังกฤษเมื่อสลับภาษาที่ปุ่ม TH / EN
   ทำงานเสริมจาก ccTranslate (glow1-v47-preferences.js) ที่ไม่แตะชื่อกลุ่ม/aria-label
   ไม่แก้ไฟล์หลัก cc-compact-app-v90.js จึงไม่กระทบ routing หรือ layout เดิม */
(() => {
  const GROUPS = {
    'เรียนรู้': 'Learn',
    'ฝึกทักษะ': 'Practice',
    'ประเมินผล': 'Assessments',
    'บัญชี': 'Account',
  };
  const LABELS = {
    'พื้นที่การเรียนรู้': 'LEARNING SPACE',
    'ภาพรวม': 'Overview',
    'บทเรียนทั้งหมด': 'All lessons',
    'ห้องเขียนโค้ด': 'Code editor',
    'ฝึกทักษะและกิจกรรม': 'Practice & activities',
    'แบบทดสอบและประเมิน': 'Tests & assessments',
    'บัญชีและข้อมูล': 'Account & data',
  };

  function ccNavTr(text) {
    const th = String(text === null || text === undefined ? '' : text).trim();
    if (typeof ccLang === 'undefined' || ccLang !== 'en') return th;
    return GROUPS[th] || LABELS[th] || th;
  }

  function swapText(el) {
    if (!el) return;
    if (el.dataset.ccNavTh === undefined) el.dataset.ccNavTh = el.textContent.trim();
    const next = ccNavTr(el.dataset.ccNavTh);
    if (el.textContent !== next) el.textContent = next;
  }

  function swapAttr(el, attr, storeKey) {
    const value = el.getAttribute(attr);
    if (!value) return;
    if (el.dataset[storeKey] === undefined) el.dataset[storeKey] = value.trim();
    const next = ccNavTr(el.dataset[storeKey]);
    if (value !== next) el.setAttribute(attr, next);
  }

  function apply() {
    const nav = document.getElementById('main-nav');
    if (!nav) return;
    swapText(document.querySelector('.side-label'));
    nav.querySelectorAll('.nav-group').forEach((group) => {
      swapText(group.querySelector('.nav-group-title'));
      swapAttr(group, 'aria-label', 'ccNavAriaTh');
    });
    nav.querySelectorAll('.nav-item').forEach((item) => {
      const label = item.querySelector('span:not(.nav-icon)');
      swapText(label);
      swapAttr(item, 'title', 'ccNavTitleTh');
    });
  }

  window.ccNavTr = ccNavTr;
  window.ccNavTranslate = apply;

  let queued = false;
  function run() {
    if (queued) return;
    queued = true;
    queueMicrotask(() => {
      queued = false;
      try {
        apply();
      } catch (error) {
        console.warn('cc-nav-groups: translate failed', error);
      }
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
  new MutationObserver(run).observe(document.documentElement, { childList: true, subtree: true });
  window.addEventListener('hashchange', run);
})();
