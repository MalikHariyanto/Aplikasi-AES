"""Technical fixtures only; no trained model scores are simulated in production."""
import copy,io,sys,types
from unittest.mock import patch
from pathlib import Path
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from student_batch import (TRAITS,COLUMNS,load_question_bank,workbook_bytes,
                          parse_student_workbook,score_student,comparison_rows,student_totals,empty_template)
ROOT=Path(__file__).resolve().parents[1]

def rows():
    return [{'ID_Siswa':'TEST_ONLY','Nomor_Soal':n,'Jawaban':f'Jawaban ilustrasi {n}',
             'Skor_Isi':0,'Skor_Organisasi':1,'Skor_Kebahasaan':2,'Skor_Mekanik':1} for n in range(1,11)]
def prediction():
    return {'traits':[{'trait':k,'minimum':0,'maximum':m,'continuous_score':float(v),'category_score':v}
                      for (k,(_,m)),v in zip(TRAITS.items(),[3,1,2,2])], 'total_category_score':8,'maximum_total':10}
def test_round_trip_and_pairing_without_teacher_input():
    b=load_question_bank();r=rows();raw=workbook_bytes(r[::-1],b['bank_id']);parsed=parse_student_workbook(raw,b)
    assert parsed==r
    class Scorer:
        calls=[]
        def predict(self,*args):self.calls.append(args);return prediction()
    scorer=Scorer();before=copy.deepcopy(parsed);out=score_student(scorer,parsed,b)
    assert parsed==before
    assert scorer.calls==[(q['question'],q['reference'],f"Jawaban ilustrasi {q['number']}") for q in b['questions']]
    assert student_totals(out)=={'guru':40,'model':80,'maksimum':100}
    assert comparison_rows(out)[0]['Isi guru']==0
    changed=copy.deepcopy(parsed)
    for row in changed:row['Skor_Isi']=4
    again=score_student(Scorer(),changed,b)
    assert [r['prediction'] for r in again]==[r['prediction'] for r in out]
    assert student_totals(again)['guru']==80

@pytest.mark.parametrize('damage',['missing','duplicate','multiple','score','formula','blank','bank'])
def test_malformed_rejected(damage):
    b=load_question_bank();r=rows();identity=b['bank_id']
    if damage=='missing':r.pop()
    if damage=='duplicate':r[1]['Nomor_Soal']=1
    if damage=='multiple':r[0]['ID_Siswa']='OTHER'
    if damage=='score':r[0]['Skor_Organisasi']=3
    if damage=='formula':r[0]['Skor_Isi']='=2+2'
    if damage=='blank':r[0]['Jawaban']=' '
    if damage=='bank':identity='other'
    with pytest.raises(ValueError):parse_student_workbook(workbook_bytes(r,identity),b)

def test_partial_cannot_show_complete_total():
    b=load_question_bank()
    class Scorer:
        n=0
        def predict(self,*a):
            self.n+=1
            if self.n==3:raise ValueError('fixture error')
            return prediction()
    out=score_student(Scorer(),rows(),b)
    assert len(out)==10 and student_totals(out) is None
    assert comparison_rows(out)[2]['Total model'] is None

def test_template_requires_scores_and_answers():
    b=load_question_bank()
    with pytest.raises(ValueError):parse_student_workbook(empty_template(b),b)

def test_comparison_ui_and_excel():
    module=types.ModuleType('inference');module.load_aes_inference=lambda *a:None
    with patch.dict(sys.modules,{'inference':module}):
        app=AppTest.from_file(str(ROOT/'app.py')).run()
        assert not app.exception
        assert len(app.get('file_uploader'))==1
        assert len(app.text_area)==3 and app.text_area[0].disabled and app.text_area[1].disabled
        app.selectbox(key='manual_question_number').select(10).run()
        assert app.text_area[0].value==load_question_bank()['questions'][9]['question']
        records=score_student(type('Scorer',(),{'predict':lambda self,*a:prediction()})(),rows(),load_question_bank())
        app.session_state['aes_latest']={'mode':'Satu siswa · 10 soal','records':records}
        app.run();assert not app.exception
        assert [m.value for m in app.metric]==['40 / 100','80 / 100']
        app.selectbox(key='student_result_number').select(10).run();assert not app.exception
        assert app.dataframe[0].value.iloc[-1]['Guru']==4
        # Use AST definitions so rendering top-level app need not execute again.
        import ast
        tree=ast.parse((ROOT/'app.py').read_text())
        fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='build_excel_report')
        scope={'pd':pd,'io':io,'TRAIT_LABELS':{k:k.title() for k in TRAITS},'comparison_rows':comparison_rows,'student_totals':student_totals}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'export','exec'),scope)
        raw=scope['build_excel_report'](records);xl=pd.ExcelFile(io.BytesIO(raw))
        assert set(xl.sheet_names)=={'Ringkasan','Rincian Skor','Guru dan Model','Total Siswa'}
        totals=pd.read_excel(io.BytesIO(raw),sheet_name='Total Siswa').iloc[0]
        assert totals['guru']==40 and totals['model']==80
        assert len(pd.read_excel(io.BytesIO(raw),sheet_name='Guru dan Model'))==10
