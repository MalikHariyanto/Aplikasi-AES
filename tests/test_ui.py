"""Technical UI fixtures, not predictions of the trained research model."""
import copy
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest
from ui_results import result_html

ROOT = Path(__file__).resolve().parents[1]

def prediction(values=(3, 1, 2, 2)):
    return {'traits': [dict(trait=key, minimum=0, maximum=maximum,
        continuous_score=float(score)-.1, category_score=score)
        for key, maximum, score in zip(('isi','organisasi','kebahasaan','mekanik'),(4,2,2,2),values)],
        'total_category_score':sum(values),'maximum_total':10}

def test_ring_is_share_of_total_not_per_trait_percentage():
    html = result_html(prediction())
    assert 'stroke-dasharray="30 70"' in html
    assert 'stroke-dasharray="10 90"' in html
    assert 'stroke-dashoffset="-60"' in html
    assert html.count('class="aes-ring-segment"') == 4
    assert 'Jumlah skor kategori 8 dari 10' in html
    assert html.count('class="aes-trait-card"') == 4
    assert '<th>Kategori</th>' in html

def test_empty_ring_and_full_ring():
    assert 'aes-ring-segment' not in result_html(prediction((0,0,0,0)))
    assert 'Jumlah skor kategori 10 dari 10' in result_html(prediction((4,2,2,2)))

def test_presentation_does_not_mutate_or_clip_continuous():
    p = prediction()
    p['traits'][0]['continuous_score'] = 4.12345
    old = copy.deepcopy(p)
    assert '4.1235' in result_html(p)
    assert p == old

@pytest.mark.parametrize('value', [float('nan'),float('inf')])
def test_nonfinite_rejected(value):
    p = prediction()
    p['traits'][0]['continuous_score'] = value
    with pytest.raises(ValueError):
        result_html(p)

def test_invalid_categories_rejected():
    with pytest.raises(ValueError):
        result_html(prediction((5,1,2,2)))

def test_streamlit_empty_validation_navigation_and_result():
    # UI only; backend replacement cannot be reached in production.
    module = types.ModuleType('inference')
    module.load_aes_inference = lambda *a: None
    with patch.dict(sys.modules, {'inference':module}):
        app = AppTest.from_file(str(ROOT/'app.py')).run()
        assert not app.exception
        assert len(app.text_area) == 3
        app.button(key='score_manual').click().run()
        assert app.warning and not app.exception
        app.session_state['aes_latest'] = {'mode':'Input manual','records':[{
            'file_name':'Fixture technique','prediction':prediction(),
            'status':'Berhasil','characters':42,'mode':'Input manual','error':'','created_at':'2026-12-09 12:00:00'}]}
        app.run()
        assert not app.exception
        assert any('aes-compact-result' in m.value for m in app.markdown)
        app.button(key='nav_dashboard').click().run()
        assert not app.exception

def test_details_are_closed_by_default():
    html = result_html(prediction())
    assert '<details class="aes-result-details">' in html
    assert '<details open' not in html
    assert 'Lihat rincian penilaian' in html

def test_summary_has_no_continuous_prediction_labels():
    summary = result_html(prediction()).split('<details')[0]
    assert 'kontinu' not in summary.lower()
    assert 'Prediksi' not in summary
