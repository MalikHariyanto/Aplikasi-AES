"""Result markup only: never computes model predictions or changes their values."""
from html import escape
import math

TRAITS = {
    "isi": ("Isi", "Relevansi dan kelengkapan jawaban", "#008F83"),
    "organisasi": ("Organisasi", "Keruntutan dan susunan gagasan", "#38B6AB"),
    "kebahasaan": ("Kebahasaan", "Penggunaan kosakata dan kalimat", "#F2A52B"),
    "mekanik": ("Mekanik", "Ejaan, tanda baca, dan kapitalisasi", "#A187C0"),
}

def result_html(prediction):
    """Four categorical segments fill their actual share of the 10-point scale.

    Continuous values are displayed as supplied by inference, never fabricated.
    All zero is an empty ring. Track is remaining score, not a fifth trait.
    """
    traits = prediction["traits"]
    if len(traits) != 4 or {t["trait"].lower() for t in traits} != set(TRAITS):
        raise ValueError("Hasil harus memuat empat aspek rubrik.")
    by_name = {t["trait"].lower(): t for t in traits}
    arcs, cards, rows, legend = [], [], [], []
    total, continuous_total, offset = 0, 0., 0.
    for key, (label, description, color) in TRAITS.items():
        t = by_name[key]
        value, maximum, minimum, continuous = [float(t[k]) for k in
            ("category_score", "maximum", "minimum", "continuous_score")]
        expected_max = 4 if key == "isi" else 2
        if not all(math.isfinite(v) for v in (value, maximum, minimum, continuous)):
            raise ValueError("Skor tidak valid.")
        if minimum != 0 or maximum != expected_max or not 0 <= value <= maximum or not value.is_integer():
            raise ValueError("Kategori di luar rubrik.")
        total += int(value)
        continuous_total += continuous
        size = value * 10
        if size:
            arcs.append(f'<circle class="aes-ring-segment" cx="60" cy="60" r="46" pathLength="100" fill="none" stroke="{color}" stroke-width="12" stroke-dasharray="{size:g} {100-size:g}" stroke-dashoffset="{-offset:g}" transform="rotate(-90 60 60)"/>')
        offset += size
        legend.append(f'<span><i style="background:{color}"></i>{label}</span>')
        cards.append(f'<article class="aes-trait-card" style="--trait:{color}"><div class="aes-trait-name">{label}</div><div class="aes-trait-number">{value:g}<small> / {maximum:g}</small></div><div class="aes-trait-track"><span style="width:{value/maximum*100:g}%"></span></div></article>')
        rows.append(f'<tr><td><span class="aes-trait-dot" style="background:{color}"></span><strong>{label}</strong><small>{escape(description)}</small></td><td>0–{maximum:g}</td><td>{continuous:.4f}</td><td><b>{value:g}</b></td></tr>')
    summary = f'<section class="aes-compact-result"><div class="aes-compact-total"><div class="aes-donut"><svg viewBox="0 0 120 120" role="img" aria-label="Jumlah skor kategori {total} dari 10"><circle cx="60" cy="60" r="46" fill="none" stroke="#E5EEEB" stroke-width="12"/>{"".join(arcs)}</svg><div class="aes-donut-center"><strong>{total}</strong><span>dari 10</span></div></div><div class="aes-kicker">Jumlah skor</div></div><div class="aes-trait-grid">{"".join(cards)}</div></section>'
    table = '<details class="aes-result-details"><summary>Lihat rincian penilaian</summary><div class="aes-table-scroll"><table class="aes-result-table"><thead><tr><th>Aspek</th><th>Rentang</th><th>Kontinu</th><th>Kategori</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div><p class="aes-result-note">Jumlah skor merupakan penjumlahan empat aspek. Warna pada diagram menunjukkan kategori; abu-abu adalah sisa dari maksimum 10. Skor kontinu ditampilkan terpisah.</p></details>'
    return summary + table
