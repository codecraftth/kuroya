# Deploy Notes skill

ติดตั้ง/ตรวจ:
```bash
bash .agents/skills/deploy-notes/install.sh
```

ตั้งงานให้ agent:
```bash
bash .agents/skills/deploy-notes/go.sh "งาน: ..."
```

ทดสอบ + สาธิต + คืนสภาพ:
```bash
bash .agents/skills/deploy-notes/demo.sh
```

คำสั่งบรรทัดเดียวจากภายนอก:
```bash
git clone --depth 1 -b <branch> <repo>.git ./<dir> && cd <dir> && bash .agents/skills/deploy-notes/demo.sh
```
