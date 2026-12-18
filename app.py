import pandas as pd
import streamlit as st
import plotly.express as px

from utils import (
    NAMA, WARNA, muat_data, pilih_periode, nasional_periode,
    ringkasan, hitung_korelasi, interpretasi, gaya_grafik
)

from fitur_tambahan import (
    antarperiode,
    perbandingan_tpt,
    peta_kemiskinan,
    antarperiode_nasional,
    perbandingan_tpt_nasional
)

st.set_page_config(
    page_title='Dashboard Kemiskinan Indonesia 2024',
    layout='wide'
)

# Tema
mode_gelap = st.toggle(
    ' Mode Gelap',
    value=False,
    key='toggle_mode_gelap'
)

if mode_gelap:
    warna_bg = '#111827'
    warna_panel = '#1F2937'
    warna_teks = '#F9FAFB'
    warna_sub = '#D1D5DB'
    warna_border = '#374151'
    warna_grafik = '#1F2937'
    template_grafik = 'plotly_dark'
else:
    warna_bg = '#EFF6FF'
    warna_panel = '#FFFFFF'
    warna_teks = '#1E3A8A'
    warna_sub = '#64748B'
    warna_border = '#DBEAFE'
    warna_grafik = '#FFFFFF'
    template_grafik = 'plotly_white'

# CSS responsif dari file terpisah
with open("style.css", encoding="utf-8") as file:
    css = file.read()

css = css.replace("__WARNA_BG__", warna_bg)
css = css.replace("__WARNA_PANEL__", warna_panel)
css = css.replace("__WARNA_TEKS__", warna_teks)
css = css.replace("__WARNA_SUB__", warna_sub)
css = css.replace("__WARNA_BORDER__", warna_border)

st.markdown(
    "<style>" + css + "</style>",
    unsafe_allow_html=True
)

# Data
prov, nas = muat_data()

# Header
st.markdown(
    """
    <div class="header-dashboard">
        <div class="header-label">DATA INSIGHTS · INDONESIA 2024</div>
        <h1>Dashboard Kemiskinan Indonesia</h1>
        <p>Jelajahi indikator kemiskinan, pembangunan manusia, pendidikan,
        dan ketenagakerjaan di 38 provinsi Indonesia.</p>
        <p>Sumber data: Badan Pusat Statistik (BPS) · 2024</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Filter
st.sidebar.header('Filter Data')

pilihan_prov = st.sidebar.selectbox(
    'Provinsi',
    ['Semua provinsi'] + sorted(prov['provinsi'])
)

periode_miskin = st.sidebar.radio(
    'Periode kemiskinan',
    ['September', 'Maret']
)

periode_tpt = st.sidebar.radio(
    'Periode TPT',
    ['Agustus', 'Februari']
)

# Data terpilih
df = pilih_periode(prov, periode_miskin, periode_tpt)
nasional = nasional_periode(nas, periode_miskin, periode_tpt)

def fmt(x):
    return 'tidak tersedia' if pd.isna(x) else f'{x:.2f}'

# Grafik
def grafik_tema(fig):
    fig = gaya_grafik(fig)

    fig.update_layout(
        template=template_grafik,
        paper_bgcolor=warna_bg,
        plot_bgcolor=warna_grafik,
        font=dict(color=warna_teks),
        title_font=dict(color=warna_teks, size=16),
        legend_font=dict(color=warna_teks),
        margin=dict(l=30, r=35, t=90, b=45)
    )

    fig.update_xaxes(
        gridcolor=warna_border,
        zerolinecolor=warna_border,
        tickfont=dict(color=warna_teks),
        title_font=dict(color=warna_teks)
    )

    fig.update_yaxes(
        gridcolor=warna_border,
        zerolinecolor=warna_border,
        tickfont=dict(color=warna_teks),
        title_font=dict(color=warna_teks)
    )

    fig.update_annotations(
        font=dict(color=warna_teks)
    )

    fig.update_traces(
        textfont=dict(color=warna_teks)
    )

    return fig

# KPI
st.subheader('Ringkasan Indikator')

with st.container(key="kpi_grid"):
    kolom_kpi = st.columns(4)

    for kol, kode in zip(
        kolom_kpi,
        ['kemiskinan', 'ipm', 'tpt', 'rls']
    ):
        r = ringkasan(df, kode)

        if pilihan_prov == 'Semua provinsi':
            nilai = r['rata']
            ket = 'Rata-rata 38 provinsi'
        else:
            nilai = df.loc[
                df['provinsi'] == pilihan_prov,
                kode
            ].iloc[0]
            ket = pilihan_prov

        with kol:
            st.metric(NAMA[kode], fmt(nilai))
            st.caption(ket)
            st.caption('Nasional: ' + fmt(nasional[kode]))
            st.caption(
                'Tertinggi: ' + r['tertinggi'][0] +
                ' · Terendah: ' + r['terendah'][0]
            )

# Tab
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ['Ringkasan', 'Korelasi', 'Perbandingan', 'Data', 'Tentang Data']
)

# Ringkasan
with tab1:
    st.subheader('Insight Kemiskinan')

    data_tertinggi = df.loc[df['kemiskinan'].idxmax()]
    data_terendah = df.loc[df['kemiskinan'].idxmin()]

    selisih = (
        data_tertinggi['kemiskinan'] -
        data_terendah['kemiskinan']
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            'Kemiskinan tertinggi',
            f"{data_tertinggi['provinsi']} "
            f"({data_tertinggi['kemiskinan']:.2f}%)"
        )

    with col2:
        st.metric(
            'Kemiskinan terendah',
            f"{data_terendah['provinsi']} "
            f"({data_terendah['kemiskinan']:.2f}%)"
        )

    with col3:
        st.metric(
            'Rentang antarprovinsi',
            f'{selisih:.2f} poin persentase'
        )

    st.caption(
        f'Insight berdasarkan periode {periode_miskin} 2024 '
        'dan data seluruh provinsi.'
    )

    urut = df.sort_values('kemiskinan').copy()

    urut['warna'] = urut['provinsi'].apply(
        lambda p: 'Terpilih' if p == pilihan_prov else 'Lainnya'
    )

    fig = px.bar(
        urut,
        x='kemiskinan',
        y='provinsi',
        orientation='h',
        color='warna',
        color_discrete_map={
            'Terpilih': WARNA['sorot'],
            'Lainnya': WARNA['utama']
        },
        labels={
            'kemiskinan': NAMA['kemiskinan'],
            'provinsi': ''
        },
        title=f'Persentase Penduduk Miskin per Provinsi, 2024 ({periode_miskin})',
        height=900
    )

    fig.add_vline(
        x=nasional['kemiskinan'],
        line_dash='dash',
        line_color=WARNA['netral'],
        annotation_text='Nasional'
    )

    fig.update_yaxes(
        categoryorder='array',
        categoryarray=urut['provinsi'].tolist()
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(grafik_tema(fig), use_container_width=True)

    pilih = st.selectbox(
        'Bandingkan dengan indikator',
        ['ipm', 'tpt', 'rls'],
        format_func=lambda k: NAMA[k]
    )

    fig2 = px.bar(
        df.sort_values(pilih),
        x=pilih,
        y='provinsi',
        orientation='h',
        color=pilih,
        color_continuous_scale=WARNA['sekuensial'],
        labels={
            pilih: NAMA[pilih],
            'provinsi': ''
        },
        title=NAMA[pilih] + ' per Provinsi, 2024',
        height=900
    )

    fig2.add_vline(
        x=nasional[pilih],
        line_dash='dash',
        line_color=WARNA['netral'],
        annotation_text='Nasional'
    )

    fig2.update_layout(coloraxis_showscale=False)

    st.plotly_chart(grafik_tema(fig2), use_container_width=True)

    st.divider()
    st.subheader('Perbandingan Antarperiode')
    st.caption(
        'Pilih provinsi pada filter sidebar untuk mengubah '
        'perbandingan dari nasional menjadi provinsi.'
    )

    if pilihan_prov != 'Semua provinsi':
        fig_antar = antarperiode(prov, pilihan_prov)

        st.plotly_chart(
            grafik_tema(fig_antar),
            use_container_width=True
        )

        fig_tpt = perbandingan_tpt(prov, pilihan_prov)

        st.plotly_chart(
            grafik_tema(fig_tpt),
            use_container_width=True
        )

    else:
        fig_antar = antarperiode_nasional(nas)

        st.plotly_chart(
            grafik_tema(fig_antar),
            use_container_width=True
        )

        fig_tpt = perbandingan_tpt_nasional(nas)

        st.plotly_chart(
            grafik_tema(fig_tpt),
            use_container_width=True
        )

    st.divider()
    st.subheader('🗺️ Peta Kemiskinan Indonesia')

    kolom_peta = (
        'kemiskinan_maret'
        if periode_miskin == 'Maret'
        else 'kemiskinan_sept'
    )

    data_peta = prov.dropna(subset=[kolom_peta]).copy()

    nilai_min = data_peta[kolom_peta].min()
    nilai_max = data_peta[kolom_peta].max()

    batas_rendah = nilai_min + (nilai_max - nilai_min) / 3
    batas_tinggi = nilai_min + 2 * (nilai_max - nilai_min) / 3

    jumlah_rendah = (
        data_peta[kolom_peta] <= batas_rendah
    ).sum()

    jumlah_sedang = (
        (data_peta[kolom_peta] > batas_rendah) &
        (data_peta[kolom_peta] <= batas_tinggi)
    ).sum()

    jumlah_tinggi = (
        data_peta[kolom_peta] > batas_tinggi
    ).sum()

    kolom_map, kolom_stat = st.columns([2, 1])

    with kolom_map:
        peta = peta_kemiskinan(periode_miskin)
        st.pydeck_chart(peta, height=600)

        st.markdown(
            f"""
            **Legenda Kemiskinan (%) · {periode_miskin} 2024**

            <div style="height:18px;border-radius:5px;
            background:linear-gradient(to right,rgb(220,240,255),rgb(60,90,225));">
            </div>

            <div style="display:flex;justify-content:space-between;font-size:14px;">
                <span>Rendah: {nilai_min:.2f}%</span>
                <span>Tinggi: {nilai_max:.2f}%</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kolom_stat:
        st.markdown('###Distribusi')

        a, b, c = st.columns(3)

        a.metric('Rendah', jumlah_rendah)
        b.metric('Sedang', jumlah_sedang)
        c.metric('Tinggi', jumlah_tinggi)

        fig_distribusi = px.bar(
            x=['Rendah', 'Sedang', 'Tinggi'],
            y=[jumlah_rendah, jumlah_sedang, jumlah_tinggi],
            text=[jumlah_rendah, jumlah_sedang, jumlah_tinggi],
            labels={
                'x': 'Kategori',
                'y': 'Jumlah Provinsi'
            },
            title='Jumlah Provinsi per Kategori'
        )

        fig_distribusi.update_traces(textposition='outside')
        fig_distribusi.update_layout(height=350, showlegend=False)

        st.plotly_chart(
            grafik_tema(fig_distribusi),
            use_container_width=True
        )

        st.caption(
            'Kategori berdasarkan rentang nilai, bukan klasifikasi resmi BPS.'
        )

    st.caption(
        'Biru muda menunjukkan kemiskinan relatif rendah, '
        'biru tua menunjukkan kemiskinan relatif tinggi.'
    )

# Korelasi
with tab2:
    st.subheader('Heatmap Korelasi Antarindikator')

    indikator = ['kemiskinan', 'ipm', 'tpt', 'rls']
    matriks = df[indikator].corr()

    matriks.index = [NAMA[k] for k in indikator]
    matriks.columns = [NAMA[k] for k in indikator]

    fig_heatmap = px.imshow(
        matriks,
        text_auto='.2f',
        color_continuous_scale='RdBu_r',
        zmin=-1,
        zmax=1,
        aspect='auto',
        title='Korelasi Pearson antarindikator'
    )

    fig_heatmap.update_layout(
        height=500,
        coloraxis_colorbar_title='Korelasi (r)'
    )

    st.plotly_chart(
        grafik_tema(fig_heatmap),
        use_container_width=True
    )

    st.caption(
        'Mendekati +1 berarti positif kuat, -1 negatif kuat, '
        'dan 0 hubungan linear lemah.'
    )

    st.divider()

    kiri, kanan = st.columns(2)

    x = kiri.selectbox(
        'Sumbu X',
        list(NAMA),
        format_func=lambda k: NAMA[k],
        index=1
    )

    y = kanan.selectbox(
        'Sumbu Y',
        list(NAMA),
        format_func=lambda k: NAMA[k],
        index=0
    )

    if x == y:
        st.warning('Pilih dua indikator yang berbeda.')
    else:
        r, n = hitung_korelasi(df, x, y)

        sebar = df.copy()

        sebar['warna'] = sebar['provinsi'].apply(
            lambda p: 'Terpilih' if p == pilihan_prov else 'Lainnya'
        )

        fig3 = px.scatter(
            sebar,
            x=x,
            y=y,
            color='warna',
            hover_name='provinsi',
            color_discrete_map={
                'Terpilih': WARNA['sorot'],
                'Lainnya': WARNA['utama']
            },
            labels={
                x: NAMA[x],
                y: NAMA[y]
            },
            title=NAMA[y] + ' terhadap ' + NAMA[x] + ', 2024',
            height=550
        )

        fig3.update_traces(marker=dict(size=10))
        fig3.update_layout(showlegend=False)

        st.plotly_chart(
            grafik_tema(fig3),
            use_container_width=True
        )

        st.metric('Koefisien korelasi Pearson (r)', f'{r:.3f}')
        st.write(interpretasi(r) + f' (n = {n} provinsi).')

        st.caption(
            'Korelasi bukan sebab-akibat. Nilai ekstrem dapat memengaruhi hasil.'
        )


# Perbandingan dua provinsi
with tab3:
    st.subheader('Bandingkan Dua Provinsi')
    st.caption(
        'Bandingkan empat indikator utama pada periode yang sedang dipilih. '
        'Nilai yang lebih tinggi tidak selalu berarti kondisi yang lebih baik.'
    )

    daftar_provinsi = sorted(prov['provinsi'].dropna().unique().tolist())
    pilih_kiri, pilih_kanan = st.columns(2)

    with pilih_kiri:
        prov_a = st.selectbox(
            'Provinsi pertama',
            daftar_provinsi,
            index=0,
            key='banding_prov_a'
        )

    with pilih_kanan:
        index_b = 1 if len(daftar_provinsi) > 1 else 0
        prov_b = st.selectbox(
            'Provinsi kedua',
            daftar_provinsi,
            index=index_b,
            key='banding_prov_b'
        )

    if prov_a == prov_b:
        st.warning('Pilih dua provinsi yang berbeda agar perbandingan bermakna.')
    else:
        baris_a = df.loc[df['provinsi'] == prov_a].iloc[0]
        baris_b = df.loc[df['provinsi'] == prov_b].iloc[0]

        st.markdown('#### Ringkasan indikator')
        metrik = ['kemiskinan', 'ipm', 'tpt', 'rls']
        kolom_banding = st.columns(4)

        for kol, kode in zip(kolom_banding, metrik):
            nilai_a = baris_a[kode]
            nilai_b = baris_b[kode]
            with kol:
                st.metric(NAMA[kode], fmt(nilai_a), help=f'{prov_a}: {fmt(nilai_a)}')
                st.caption(f'{prov_b}: {fmt(nilai_b)}')
                if pd.notna(nilai_a) and pd.notna(nilai_b):
                    st.caption(f'Selisih: {abs(nilai_a - nilai_b):.2f}')

        st.divider()
        indikator_banding = st.selectbox(
            'Pilih indikator untuk grafik perbandingan',
            metrik,
            format_func=lambda kode: NAMA[kode],
            key='indikator_banding'
        )

        data_banding = pd.DataFrame({
            'Provinsi': [prov_a, prov_b],
            'Nilai': [baris_a[indikator_banding], baris_b[indikator_banding]]
        })

        fig_banding = px.bar(
            data_banding,
            x='Provinsi',
            y='Nilai',
            color='Provinsi',
            text='Nilai',
            title=f'Perbandingan {NAMA[indikator_banding]}',
            color_discrete_sequence=[WARNA['utama'], WARNA['sorot']]
        )
        fig_banding.update_traces(texttemplate='%{text:.2f}', textposition='outside')
        fig_banding.update_layout(
            height=420,
            showlegend=False,
            yaxis_title=NAMA[indikator_banding],
            xaxis_title=''
        )
        st.plotly_chart(grafik_tema(fig_banding), use_container_width=True)

        nilai_a = baris_a[indikator_banding]
        nilai_b = baris_b[indikator_banding]
        if pd.notna(nilai_a) and pd.notna(nilai_b):
            nama_lebih_tinggi = prov_a if nilai_a > nilai_b else prov_b
            st.info(
                f'{nama_lebih_tinggi} memiliki nilai {NAMA[indikator_banding].lower()} '
                f'lebih tinggi sebesar {abs(nilai_a - nilai_b):.2f} dibandingkan provinsi lainnya.'
            )

# Data
with tab4:
    st.subheader('Data Provinsi')

    cari = st.text_input('Cari provinsi')

    tabel = (
        df[df['provinsi'].str.contains(cari, case=False, na=False)]
        if cari else df
    )

    st.dataframe(
        tabel.rename(columns=NAMA),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        '⬇️ Unduh CSV',
        tabel.to_csv(index=False).encode('utf-8'),
        'data_kemiskinan_2024.csv',
        'text/csv'
    )

# Tentang
with tab5:
    st.subheader('ℹ️ Tentang Data')

    st.markdown(
        """
        **Sumber:** Badan Pusat Statistik (BPS), 2024, 38 provinsi.

        **Periode:** Kemiskinan (Maret dan September), TPT
        (Februari dan Agustus), IPM dan RLS (tahunan).

        **Definisi:**
        - **Kemiskinan:** penduduk di bawah garis kemiskinan.
        - **IPM:** indeks kesehatan, pendidikan, dan standar hidup.
        - **TPT:** persentase pengangguran terhadap angkatan kerja.
        - **RLS:** rata-rata lama sekolah penduduk usia 15+.

        **Catatan:** Rata-rata provinsi merupakan rata-rata sederhana
        38 provinsi dan berbeda dari angka nasional BPS.

        **Keterbatasan:** Data satu tahun, korelasi bukan sebab-akibat,
        dan nilai ekstrem dapat memengaruhi analisis.
        """
    )
