"""Copy the ministry KPI results from the math tracker Excel into the private teacher JSONs.
usage: python3 kpi_from_excel.py <tracker.xlsx> <private_dir> <term_id> [term_name_ar]
Reads sheet «مؤشرات الأداء» (values as last saved by Excel), for the term selected in its C2
(or term_name_ar if given: the sheet must already show that term). Writes d["kpis"] = {"th": 0.8, "v": {code: ratio}}
into <private_dir>/terms/<term_id>/teachers/<key>.json, then run build.py to encrypt.
Runs only on Ayman's device: the Excel and the private folder never go to GitHub.
"""
import sys, os, json, openpyxl
KEYS = {'Ayman AL-Tarawneh':'ayman','Samir Mohammed':'samir','Ahmed Abdelkader':'ahmedk','Ahmad Alommari':'ahmada',
        'Mohammed Alsakkaf':'sakkaf','Mohammad Hamdoni':'hamdoni','Raman Khatwal':'raman','Medhat Sayed':'medhat','Mina Fali Kirolos':'mina'}
def main(x, P, tid, tname=None):
    wb = openpyxl.load_workbook(x, data_only=True); ws = wb['مؤشرات الأداء']
    if tname and ws['C2'].value != tname:
        sys.exit(f'Sheet shows {ws["C2"].value!r}, not {tname!r}: change C2, recalc and save in Excel first.')
    th = ws['G2'].value or 0.8
    hdr = {ws.cell(5, c).value: c for c in range(10, 19)}
    out = {k: {} for k in KEYS.values()}
    for r in range(6, 60):
        code = ws.cell(r, 1).value
        if not code or not ws.cell(r, 2).value or '.' not in str(code): continue
        for name, c in hdr.items():
            v = ws.cell(r, c).value
            if name in KEYS and isinstance(v, (int, float)): out[KEYS[name]][str(code)] = round(float(v), 3)
    if not any(out.values()) and ws.cell(7, 9).value is None:
        sys.exit('No calculated values: open the tracker in Excel, let it recalculate, save, then run again.')
    TD = os.path.join(P, 'terms', tid, 'teachers'); os.makedirs(TD, exist_ok=True)
    for k, v in out.items():
        f = os.path.join(TD, k + '.json')
        d = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
        d['kpis'] = {'th': th, 'v': v}
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('kpis written', {k: len(v) for k, v in out.items()})
if __name__ == '__main__':
    main(*sys.argv[1:5])
