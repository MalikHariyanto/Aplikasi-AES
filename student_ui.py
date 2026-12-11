"""Small additions inside the existing input/results panels."""
import hashlib
import pandas as pd
import streamlit as st
from student_batch import (load_question_bank,empty_template,parse_student_workbook,
                          score_student,comparison_rows,student_totals,TRAITS)
from ui_results import result_html

def render_student_upload(get_scorer,get_setting,add_history):
    bank=load_question_bank()
    st.caption('1 siswa · 10 soal · soal dan kunci sudah tersedia')
    with st.expander('Lihat soal dan kunci jawaban'):
        n=st.selectbox('Nomor soal',list(range(1,11)),key='bank_preview_number')
        q=next(q for q in bank['questions'] if q['number']==n)
        st.write(q['question']);st.caption('Kunci jawaban');st.write(q['reference'])
    st.download_button('Unduh template jawaban siswa',empty_template(bank),
                       file_name='Template_Satu_Siswa_10_Soal.xlsx',
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                       key='download_student_template',use_container_width=True)
    uploaded=st.file_uploader('File jawaban satu siswa',type=['xlsx'],accept_multiple_files=False,
                             help='10 baris: nomor soal, jawaban, dan empat skor guru. Maksimal 20 MB.',key='single_student_workbook')
    rows=None
    if uploaded is not None:
        identity=hashlib.sha256(uploaded.getvalue()).hexdigest()
        if st.session_state.get('student_upload_identity')!=identity:
            if (st.session_state.get('aes_latest') or {}).get('mode')=='Satu siswa · 10 soal':
                st.session_state['aes_latest']=None
            st.session_state['student_upload_identity']=identity
        try:
            rows=parse_student_workbook(uploaded.getvalue(),bank)
            st.caption('✓ 10 jawaban dan skor guru valid · satu siswa')
            with st.expander('Periksa isi file'):
                st.dataframe(pd.DataFrame(rows).drop(columns=['ID_Siswa']),hide_index=True,use_container_width=True)
        except ValueError as e:st.error(str(e))
    st.caption('Skor guru hanya untuk pembanding hasil. Soal dan kunci dipasangkan berdasarkan nomor soal.')
    run=st.button('Nilai 10 jawaban',key='process_uploaded_files',type='primary',disabled=rows is None,use_container_width=True)
    if run:
        token=get_setting('HF_TOKEN')
        if not token:st.error('HF_TOKEN belum diatur pada App settings → Secrets.');return
        try:
            with st.spinner('Memuat model refit S3 Residual LMF…'):
                scorer=get_scorer(get_setting('HF_REPO_ID','Mahasena/AES-LMF'),token)
            bar=st.progress(0,text='Menilai 10 jawaban…')
            records=score_student(scorer,rows,bank,lambda n,total:bar.progress(n/total,text=f'Soal {n}/{total} selesai'))
            st.session_state['aes_latest']={'mode':'Satu siswa · 10 soal','records':records}
            add_history(records)
            good=sum(r['prediction'] is not None for r in records)
            if good==10:st.success('10 jawaban selesai dinilai.')
            else:st.warning(f'{good}/10 jawaban selesai. Periksa soal yang gagal sebelum memakai total siswa.')
        except Exception as e:
            st.error('Model belum berhasil dimuat atau penilaian gagal.')
            with st.expander('Detail teknis'):st.code(str(e))

def render_student_results(records):
    st.caption('SATU SISWA · 10 SOAL')
    totals=student_totals(records)
    if totals:
        left,right=st.columns(2)
        left.metric('Total guru',f"{totals['guru']} / 100")
        right.metric('Total model',f"{totals['model']} / 100")
    else:st.warning('Total siswa belum lengkap karena ada jawaban yang gagal dinilai.')
    n=st.selectbox('Hasil soal', [r['question_number'] for r in records],key='student_result_number')
    r=next(r for r in records if r['question_number']==n)
    pred=r.get('prediction')
    if pred:st.markdown(result_html(pred),unsafe_allow_html=True)
    else:st.error(r.get('error','Jawaban belum berhasil dinilai.'))
    models={t['trait']:t['category_score'] for t in pred['traits']} if pred else {}
    comparison=[]
    for key,(col,maximum) in TRAITS.items():
        comparison.append({'Aspek':col.removeprefix('Skor_'),'Guru':r['teacher_scores'][key],'Model':models.get(key),'Maks.':maximum})
    comparison.append({'Aspek':'Total soal','Guru':sum(r['teacher_scores'].values()),'Model':sum(models.values()) if pred else None,'Maks.':10})
    st.dataframe(pd.DataFrame(comparison),hide_index=True,use_container_width=True)
    with st.expander('Lihat perbandingan seluruh soal'):
        st.dataframe(pd.DataFrame(comparison_rows(records)),hide_index=True,use_container_width=True)

def set_manual_question():
    bank=load_question_bank();n=st.session_state.get('manual_question_number',1)
    q=next(q for q in bank['questions'] if q['number']==n)
    st.session_state['manual_question']=q['question'];st.session_state['manual_reference']=q['reference']
