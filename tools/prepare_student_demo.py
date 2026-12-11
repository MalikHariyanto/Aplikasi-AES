"""Extract one anonymous TEST student privately; publish only the question/reference bank."""
import argparse,json,sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from student_batch import bank_digest,workbook_bytes,TRAITS,parse_student_workbook

def prepare(source, bank_path, output):
    columns=['Tahap','ID siswa','Nomor soal','Soal','Kunci jawaban','Jawaban',*[k+'_guru' for k in TRAITS]]
    d=pd.read_excel(source,sheet_name='Semua Jawaban',usecols=columns)
    test=d[d['Tahap'].eq('Uji')]
    group=next((g for _,g in test.groupby('ID siswa',sort=True) if len(g)==10 and sorted(g['Nomor soal'].astype(int))==list(range(1,11)) and g['Jawaban'].notna().all()),None)
    if group is None:raise ValueError('Tidak ditemukan siswa uji dengan 10 jawaban lengkap.')
    group=group.sort_values('Nomor soal')
    questions=[{'number':int(r['Nomor soal']),'question':str(r['Soal']),'reference':str(r['Kunci jawaban'])} for _,r in group.iterrows()]
    bank={'version':1,'bank_id':bank_digest(questions),'questions':questions}
    rows=[]
    for _,r in group.iterrows():
        row={'ID_Siswa':'SISWA_UJI_001','Nomor_Soal':int(r['Nomor soal']),'Jawaban':str(r['Jawaban'])}
        row.update({col:int(r[k+'_guru']) for k,(col,_) in TRAITS.items()});rows.append(row)
    raw=workbook_bytes(rows,bank['bank_id']);parse_student_workbook(raw,bank)
    bank_path.parent.mkdir(parents=True,exist_ok=True);bank_path.write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(raw)
    print('Bank 10 soal/kunci dibuat; demo privat: 1 siswa uji anonim, 10 jawaban dengan skor guru. Tidak memuat prediksi tersimpan.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--bank',type=Path,default=Path('data/soal_kunci.json'));p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare(a.source,a.bank,a.output)
