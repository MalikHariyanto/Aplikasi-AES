"""One-student/ten-question input contract; teacher scores never enter predict()."""
import hashlib
import io
import json
import zipfile
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment

TRAITS = {'isi': ('Skor_Isi', 4), 'organisasi': ('Skor_Organisasi', 2),
          'kebahasaan': ('Skor_Kebahasaan', 2), 'mekanik': ('Skor_Mekanik', 2)}
COLUMNS = ['ID_Siswa', 'Nomor_Soal', 'Jawaban', *[v[0] for v in TRAITS.values()]]
MAX_BYTES = 20 * 1024 * 1024

def bank_digest(questions):
    return hashlib.sha256(json.dumps(questions, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def load_question_bank(path=None):
    path = path or Path(__file__).parent / 'data' / 'soal_kunci.json'
    bank = json.loads(Path(path).read_text())
    questions = bank['questions']
    if sorted(q['number'] for q in questions) != list(range(1, 11)):
        raise ValueError('Bank harus berisi tepat soal 1–10.')
    if bank['bank_id'] != bank_digest(questions):
        raise ValueError('Identitas bank soal tidak cocok.')
    if any(not str(q['question']).strip() or not str(q['reference']).strip() for q in questions):
        raise ValueError('Soal dan kunci wajib terisi.')
    return bank

def workbook_bytes(rows, bank_id):
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine='openpyxl') as w:
        pd.DataFrame(rows, columns=COLUMNS).to_excel(w, index=False, sheet_name='Jawaban Siswa')
        pd.DataFrame([{'Bank_ID': bank_id}]).to_excel(w, index=False, sheet_name='Identitas Bank')
        for sh in w.book:
            sh.freeze_panes = 'A2'
            sh.auto_filter.ref = sh.dimensions
            for c in sh[1]:c.font = Font(bold=True)
        w.book['Jawaban Siswa'].column_dimensions['C'].width = 85
        for row in w.book['Jawaban Siswa'].iter_rows(min_row=2):
            for c in row:
                # Treat uploaded/example text as literal, never an Excel formula.
                if isinstance(c.value, str):c.data_type = 's'
                c.alignment = Alignment(wrap_text=True, vertical='top')
    return out.getvalue()

def empty_template(bank):
    return workbook_bytes([{'ID_Siswa': 'SISWA_001', 'Nomor_Soal': n} for n in range(1,11)], bank['bank_id'])

def parse_student_workbook(raw, bank):
    if not raw or len(raw) > MAX_BYTES:raise ValueError('File kosong atau melebihi 20 MB.')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if len(archive.infolist())>200 or sum(x.file_size for x in archive.infolist())>50*1024*1024:
                raise ValueError('Isi Excel terlalu besar. Gunakan template satu siswa.')
        # Read formula cells as formulas: cached results must not disguise input changes.
        w = load_workbook(io.BytesIO(raw), read_only=True, data_only=False)
        if not {'Jawaban Siswa','Identitas Bank'} <= set(w.sheetnames):
            raise ValueError('Gunakan template: sheet Jawaban Siswa dan Identitas Bank diperlukan.')
        meta = list(w['Identitas Bank'].values)
        if len(meta)!=2 or meta[0] != ('Bank_ID',) or meta[1] != (bank['bank_id'],):
            raise ValueError('File berasal dari bank soal berbeda. Unduh template bank aktif.')
        sh = w['Jawaban Siswa']
        if sh.max_row > 100 or sh.max_column > 30:raise ValueError('File harus berisi satu siswa dan 10 jawaban.')
        values=list(sh.values);headers=list(values[0])
        if headers != COLUMNS:raise ValueError('Kolom tidak sesuai template satu siswa.')
        data=[dict(zip(headers,row)) for row in values[1:] if any(v is not None for v in row)]
        if len(data)!=10:raise ValueError('Wajib tepat 10 jawaban, masing-masing soal 1–10.')
        ids={str(r['ID_Siswa']).strip() for r in data if r['ID_Siswa'] is not None}
        if len(ids)!=1 or any(r['ID_Siswa'] is None or not str(r['ID_Siswa']).strip() for r in data):
            raise ValueError('File hanya boleh berisi satu ID siswa yang sama.')
        numbers=[]
        for row in data:
            n=row['Nomor_Soal']
            if isinstance(n,bool) or not isinstance(n,(int,float)) or n!=int(n):raise ValueError('Nomor soal harus bilangan 1–10.')
            row['Nomor_Soal']=int(n);numbers.append(int(n))
            if not isinstance(row['Jawaban'],str) or not row['Jawaban'].strip():raise ValueError(f'Jawaban soal {n} belum terisi.')
            for _,(col,maximum) in TRAITS.items():
                v=row[col]
                if isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<=maximum or v!=int(v):
                    raise ValueError(f'{col} soal {n} harus kategori 0–{maximum}.')
                row[col]=int(v)
        if sorted(numbers)!=list(range(1,11)):raise ValueError('Nomor soal harus unik dan lengkap 1–10.')
        return sorted(data,key=lambda r:r['Nomor_Soal'])
    except ValueError:raise
    except Exception as e:raise ValueError('Excel tidak dapat dibaca. Gunakan template .xlsx yang valid.') from e
    finally:
        if 'w' in locals():w.close()

def score_student(scorer, rows, bank, progress=None):
    by_number={q['number']:q for q in bank['questions']};records=[]
    for i,row in enumerate(rows,1):
        number=row['Nomor_Soal'];q=by_number[number]
        record={'file_name':f'Soal {number}', 'mode':'Satu siswa · 10 soal', 'question_number':number,
                'student_id':str(row['ID_Siswa']), 'bank_id':bank['bank_id'],
                'teacher_scores':{key:row[col] for key,(col,_) in TRAITS.items()},
                'characters':len(row['Jawaban']), 'prediction':None, 'error':'', 'status':'Gagal'}
        try:
            record['prediction']=scorer.predict(q['question'],q['reference'],row['Jawaban'])
            record['status']='Berhasil'
        except Exception as e:record['error']=str(e)
        records.append(record)
        if progress:progress(i,len(rows))
    return records

def comparison_rows(records):
    result=[]
    for r in records:
        teacher=r['teacher_scores'];pred=r.get('prediction')
        categories={t['trait']:t['category_score'] for t in pred['traits']} if pred else {}
        row={'ID siswa':r['student_id'],'Nomor soal':r['question_number'],'Status':r['status']}
        for k,(col,_) in TRAITS.items():
            label=col.removeprefix('Skor_')
            row[label+' guru']=teacher[k];row[label+' model']=categories.get(k)
        row['Total guru']=sum(teacher.values());row['Total model']=sum(categories.values()) if pred else None
        result.append(row)
    return result

def student_totals(records):
    if len(records)!=10 or any(not r.get('prediction') for r in records):return None
    rows=comparison_rows(records)
    return {'guru':sum(r['Total guru'] for r in rows),'model':sum(r['Total model'] for r in rows),'maksimum':100}
