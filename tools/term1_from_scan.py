"""Reconstruct Term 1 per-teacher data from the OneDrive file list (files.json) and the
blurred sample photos. Run once; output goes to the private dir (never committed)."""
import json, re, os, shutil, sys
from urllib.parse import quote
OD, PRIV = sys.argv[1], sys.argv[2]
T = 'Term1'; TID = '2026-27-T1'
BASE = 'https://emiratesschoolsese-my.sharepoint.com/personal/zeyad_aldabashi_moe_sch_ae/Documents/Shakbout Bin Sultan/Mathematics/2026-2027/'
link = lambda p: quote(BASE + p, safe=':/')
FOLD = {'Ayman AL Tarawnah':'ayman','Samir Alquenawi':'samir','ahmad almuslem':'ahmedk','Ahmad Omari':'ahmada','Mohammed AL Sakkaf':'sakkaf','Mohammad Hamdoni':'hamdoni','Raman':'raman','Medhat Mohammed':'medhat','Mina Kirolos':'mina'}
MON = ['2026-08-31','2026-09-07','2026-09-14','2026-09-21','2026-09-28','2026-10-05','2026-10-19','2026-10-26','2026-11-02','2026-11-09','2026-11-16','2026-11-23','2026-11-30','2026-12-07']
DATE_RE = [r'(20\d\d)-(\d\d)-(\d\d)', r'(20\d\d)(\d\d)(\d\d)_']
def week_of_date(y, m, d):
    s = f'{y}-{m}-{d}'; k = None
    for i, w in enumerate(MON):
        if s >= w: k = i
    return k if k is not None and s <= '2026-12-13' else None
F = json.load(open(os.path.join(OD, 'files.json')))
pick = json.load(open(os.path.join(OD, 'pick.json')))
excl = lambda p: '2025-2026' in p or '/Training/' in p or 'Math_Department_Official_Marks' in p or 'Seating Plan' in p or 'Attendance' in p or 'Math Academic Trackers' in p
out = {}
for folder, key in FOLD.items():
    rows = [r for r in F if r[0].startswith(f'{T}/{folder}/') and not excl(r[0])]
    rel = lambda p: p[len(f'{T}/{folder}/'):]
    weeks = [{'w': w, 'v': [0]*9, 'files': []} for w in MON]
    term = {'plan': False, 'support': False, 'quiz': False, 'feedback': False, 'analysis': False, 'parent': False, 'init': False}
    dated = {'feedback': set(), 'parent': set(), 'init': set()}
    evidence = []
    for p, size, mod, cr in rows:
        r = rel(p); low = r.lower(); name = r.split('/')[-1]
        m = re.search(r'week\s*0?(\d+)', low)
        wk = int(m.group(1)) - 1 if m else None
        if wk is not None and not (0 <= wk < 14): wk = None
        is_sen = ' sen' in low or 'sen ' in low or 'support' in low or 'remedial' in low or 'ضعاف' in r or 'علاجي' in r
        if wk is not None and (r.startswith('Lesson Plans/') or r.startswith('Tasks & Worksheets/') or re.match(r'(\w+ - )?[Ww]eek', r)):
            W = weeks[wk]
            if r.startswith('Lesson Plans/') or 'lesson plan' in low or low.endswith('.pptx'): W['v'][0] = 1
            if r.startswith('Tasks & Worksheets/') or 'worksheet' in low or 'ورقة' in r:
                W['v'][3 if is_sen else 2] = 1
            if is_sen: W['v'][3] = 1
            if len(W['files']) < 20 and (low.endswith('.pdf') or low.endswith('.docx')):
                W['files'].append({'n': name, 'u': link(p)})
            continue
        top = r.split('/')[0]
        if top == 'Weekly Syllabus Breakdown': term['plan'] = True
        elif top in ('SEN', 'Support Plans'): term['support'] = True
        elif top == 'Assessment Plans': term['quiz'] = True
        elif top == 'Result Analysis': term['analysis'] = True
        elif top == 'Initiatives': term['init'] = True
        cat = None
        if 'parent' in low or 'ولي' in r or 'أهل' in r: cat, ck = ('التواصل مع الأهل', 'parent')
        elif 'initiative' in low or 'مبادر' in r or 'charter' in low: cat, ck = ('المبادرات', 'init')
        elif top == 'Evidence - Class Environment & Projects & Feedback' or 'تغذية' in r: cat, ck = ('التغذية الراجعة والبيئة الصفية', 'feedback')
        if cat and top != 'Initiatives':
            term[ck] = True
            dt = None
            for rx in DATE_RE:
                mm = re.search(rx, name)
                if mm: dt = mm.groups(); break
            if dt:
                k = week_of_date(*dt)
                if k is not None: dated[ck].add(k)
            if not re.search(r'\.(jpe?g|png|heic)$', low) and len(evidence) < 40:
                evidence.append({'cat': cat, 'title': re.sub(r'\.\w+$', '', name)[:90], 'date': f'{dt[0]}-{dt[1]}-{dt[2]}' if dt else '', 'link': link(p)})
    # term-level deliverables count across the teaching weeks that have any weekly work
    active = [i for i, W in enumerate(weeks) if W['v'][0] or W['v'][2]]
    for i, W in enumerate(weeks):
        on = i in active
        if term['plan']: W['v'][1] = 1
        if term['support'] and on: W['v'][3] = 1
        if term['quiz'] and on: W['v'][4] = 1
        for j, ck in ((5, 'feedback'), (7, 'parent'), (8, 'init')):
            if i in dated[ck] or (term[ck] and on): W['v'][j] = 1
        if term['analysis'] and on: W['v'][6] = 1
        W['notes'] = 'مُعاد بناؤه من الملفات الموجودة على ون درايف القسم (الفصل الأول).' if on else 'لا ملفات أسبوعية مرفوعة لهذا الأسبوع.'
    # photos
    imgs = []
    for i, (tf, sub, p) in enumerate(pick):
        if FOLD.get(tf) != key or not os.path.exists(os.path.join(OD, 'blur', f'{i}.jpg')): continue
        if i in (14, 15, 16): continue
        name = p.split('/')[-1]; dt = None
        for rx in DATE_RE:
            mm = re.search(rx, name)
            if mm: dt = mm.groups(); break
        low = p.lower()
        cat = 'التواصل مع الأهل' if ('parent' in low or 'ولي' in p) else 'المبادرات' if ('initiative' in low or 'charter' in low) else 'التغذية الراجعة والبيئة الصفية'
        sub2 = sub.split('/')[-1]
        fn = f'{i:02d}.jpg'
        d = os.path.join(PRIV, 'terms', TID, 'img', key); os.makedirs(d, exist_ok=True)
        shutil.copy(os.path.join(OD, 'blur', f'{i}.jpg'), os.path.join(d, fn))
        imgs.append({'cat': cat, 'title': sub2 if sub2 != 'Evidence - Class Environment & Projects & Feedback' else 'دليل صفّي', 'date': f'{dt[0]}-{dt[1]}-{dt[2]}' if dt else '', 'file': fn, 'link': link(p)})
    weeks = weeks[:11]  # weeks 12-14 = revision and final exams (no weekly uploads expected)
    doc = {'key': key, 'weeks': weeks, 'evidence': imgs + evidence, 'reconstructed': True,
           'source': 'Shakbout Bin Sultan / Mathematics / 2026-2027 / Term1 / ' + folder}
    json.dump(doc, open(os.path.join(PRIV, 'terms', TID, 'teachers', key + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pct = [round(100 * sum(W['v']) / 9) for W in weeks]
    print(f'{key:8s} photos={len(imgs):2d} ev={len(evidence):2d} ', pct)
