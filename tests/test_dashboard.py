"""Dashboard behavior uses session fixtures, never model substitutes in production."""
import sys
import types
from unittest.mock import patch
from pathlib import Path

from streamlit.testing.v1 import AppTest
from dashboard_view import statistics_html, latest_success, last_result_html, activity_html

ROOT = Path(__file__).resolve().parents[1]

def fixture_record(score=0):
    traits=[dict(trait=k,minimum=0,maximum=m,continuous_score=float(score),category_score=score)
        for k,m in [('isi',4),('organisasi',2),('kebahasaan',2),('mekanik',2)]]
    return dict(file_name='QA <script> test', status='Berhasil', prediction=dict(traits=traits),
                characters=20, mode='Input manual', error='')

def test_empty_dashboard_has_no_invented_values():
    assert 'Belum ada hasil' in last_result_html(None)
    html=statistics_html([])
    assert html.count('<b>0<small>')==2
    assert '—' in html
    assert 'Belum ada penilaian' in activity_html([])

def test_statistics_exclude_failure_and_keep_zero():
    history=[{'Status':'Berhasil','Skor':0},{'Status':'Gagal','Skor':None},
             {'Status':'Berhasil','Skor':10}]
    html=statistics_html(history)
    assert '<b>3<small>' in html and '<b>2<small>' in html
    assert '5.00' in html

def test_latest_success_after_failed_batch():
    saved=fixture_record()
    fail={'prediction':None,'error':'failure'}
    assert latest_success({'records':[fail]},saved) is saved
    newest=fixture_record(1)
    assert latest_success({'records':[saved,newest,fail]},saved) is newest

def test_last_result_zero_and_sum_are_derived_from_four_traits():
    record=fixture_record()
    assert 'Jumlah kategori 0 dari 10' in last_result_html(record)
    record=fixture_record(2)
    record['prediction']['total_category_score']=999  # Never trust a stale summary value.
    html=last_result_html(record)
    assert 'Jumlah kategori 8 dari 10' in html
    assert '--angle:288deg' in html
    assert '999' not in html
    assert html.count('class="dash-trait"') == 4

def test_activity_escapes_document_metadata_and_limits_rows():
    history=[{'Dokumen':'<img src=x onerror=alert(1)>','Metode':'<script>',
              'Status':'Gagal','Skor':None,'Waktu':'09-12-2026 12:00'}]*7
    html=activity_html(history)
    assert '<img' not in html and '<script>' not in html
    assert '&lt;img' in html and '&lt;script&gt;' in html
    assert html.count('<tr>')==6  # Header plus latest five records.

def test_dashboard_routes_manual_upload_and_history_and_opens_review():
    module=types.ModuleType('inference');module.load_aes_inference=lambda *a:None
    with patch.dict(sys.modules,{'inference':module}):
        app=AppTest.from_file(str(ROOT/'app.py')).run()
        app.button(key='nav_dashboard').click().run()
        assert not app.exception
        app.button(key='dashboard_upload').click().run()
        assert app.session_state['aes_input_method']=='upload'
        assert app.session_state['aes_page']=='Penilaian Esai'
        assert not app.exception
        app.button(key='nav_dashboard').click().run()
        app.button(key='dashboard_manual').click().run()
        assert app.session_state['aes_input_method']=='manual'
        app.button(key='nav_dashboard').click().run()
        record=fixture_record(1)
        record['prediction'].update(total_category_score=4,maximum_total=10)
        app.session_state['aes_latest']={'mode':'Input manual','records':[record]}
        app.run()
        app.button(key='dashboard_review').click().run()
        assert not app.exception
        assert len(app.get('dialog'))==1
        app.button(key='dashboard_history').click().run()
        assert app.session_state['aes_page']=='Riwayat Penilaian'
        assert not app.exception
