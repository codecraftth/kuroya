/* Add an always-false fourth alternative only to formerly 3-option questions in the locked languages.
   A correct answer already exists among the first three, so this choice cannot also be correct. */
(()=>{'use strict';for(const [key,bank] of Object.entries(CC_EXAM_BANK)){if(!/^(cpp(?:-unit-.*)?|csharp(?:-more-.*)?|java-.*)$/.test(key))continue;for(const q of bank.choices){if(q.type==='choice'&&q.options.length===3){q.options.push('ไม่มีตัวเลือกใดเป็นคำตอบที่ถูกต้อง');q._cc105Added=true}}}})();
