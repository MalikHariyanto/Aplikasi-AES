"""Dashboard presentation based exclusively on current session records."""
from html import escape
from math import isfinite
from ui_results import TRAITS, result_html

def statistics_html(history):
    scores = [float(item["Skor"]) for item in history
              if item.get("Status") == "Berhasil" and item.get("Skor") is not None]
    if not all(isfinite(s) and 0 <= s <= 10 for s in scores):
        raise ValueError("Skor riwayat tidak valid.")
    average = f"{sum(scores) / len(scores):.2f}" if scores else "—"
    values = [(str(len(history)), "Jawaban", ""), (str(len(scores)), "Selesai", ""),
              (average, "Rata-rata skor", " / 10" if scores else "")]
    return '<div class="dash-stats">' + ''.join(
        f'<div class="dash-stat"><b>{value}<small>{unit}</small></b><span>{label}</span></div>'
        for value, label, unit in values) + '</div>'

def latest_success(latest, saved=None):
    records = (latest or {}).get("records", [])
    return next((r for r in reversed(records) if r.get("prediction") is not None), saved)

def last_result_html(record):
    if record is None:
        return '<div class="dash-last-empty"><span class="dash-empty-mark">—</span><b>Belum ada hasil</b><span>Hasil pertama akan tampil di sini.</span></div>'
    prediction = record["prediction"]
    result_html(prediction)  # Reuse the four-trait/range/finite contract of the results panel.
    traits = {t["trait"].lower(): t for t in prediction["traits"]}
    total = sum(int(t["category_score"]) for t in traits.values())
    bars = []
    for key, (label, _, color) in TRAITS.items():
        trait = traits[key]
        value, maximum = int(trait["category_score"]), int(trait["maximum"])
        bars.append(f'<div class="dash-trait"><span>{label}</span><div class="dash-track"><i style="width:{value/maximum*100:g}%;background:{color}"></i></div><span>{value}/{maximum}</span></div>')
    return (f'<div class="dash-last-layout"><div class="dash-last-total"><div class="dash-ring" style="--angle:{total*36}deg" role="img" aria-label="Jumlah kategori {total} dari 10"><strong>{total}</strong><small>/ 10</small></div></div><div class="dash-traits">' + ''.join(bars) + '</div></div>')

def activity_html(history):
    if not history:
        return '<div class="dash-activity-empty">Belum ada penilaian pada sesi ini.</div>'
    rows = []
    for item in history[:5]:
        success = item.get("Status") == "Berhasil"
        score = item.get("Skor")
        display = f'{float(score):g} <small>/ 10</small>' if success and score is not None else '—'
        def text(key):
            return escape(str(item.get(key, "—")), quote=True)
        rows.append(f'<tr><td class="dash-doc">{text("Dokumen")}</td><td>{text("Metode")}</td><td>{text("Waktu")}</td><td><span class="dash-status {"" if success else "dash-failed"}">{text("Status")}</span></td><td class="dash-activity-score">{display}</td></tr>')
    return '<div class="dash-table-scroll"><table class="dash-table"><thead><tr><th>Jawaban</th><th>Metode</th><th>Waktu</th><th>Status</th><th>Skor</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
