"""Build the «download all templates» ZIP files of the portal library.
usage: python3 tools/make_zips.py   (run from the repo root after changing templates/ or the DL list)
Reads the DL list in index.html and writes templates/zips/<category>.zip
(all.zip has one sub-folder per category).
"""
import re, os, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = {'school': 'نماذج المدرسة الموحدة', 'plan': 'التخطيط والتدريس', 'lead': 'الاجتماعات',
          'parents': 'أولياء الأمور', 'tt': 'جداول المعلمين - الفصل الثاني'}
def rows():
    h = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    s = h[h.index('const DL=['):]; s = s[:s.index('];\n')]
    return re.findall(r"\['[^']*','[^']*','[^']*','[^']*','[^']*','[^']*','([^']*)','([^']*)'\]", s)
def main():
    R = rows(); T = os.path.join(ROOT, 'templates'); Z = os.path.join(T, 'zips')
    os.makedirs(Z, exist_ok=True)
    for f in os.listdir(Z):
        if f.endswith('.zip'): os.remove(os.path.join(Z, f))
    sizes = {}
    for cat in ['all'] + list(FOLDER):
        out = os.path.join(Z, cat + '.zip'); n = 0
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            for k, name in R:
                if cat != 'all' and k != cat: continue
                arc = (FOLDER[k] + '/' + name) if cat == 'all' else name
                z.write(os.path.join(T, name), arc); n += 1
        sizes[cat] = {'files': n, 'mb': round(os.path.getsize(out) / 1048576, 1)}
    print(sizes)
if __name__ == '__main__': main()
