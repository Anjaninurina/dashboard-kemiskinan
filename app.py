import pandas as pd
import streamlit as st
import plotly.express as px
from utils import (NAMA, WARNA, muat_data, pilih_periode, nasional_periode,
                   ringkasan, hitung_korelasi, interpretasi, gaya_grafik)

st.set_page_config(page_title='Dashboard Kemiskinan Indonesia 2024', layout='wide')

prov, nas = muat_data()

st.title('Dashboard Kemiskinan Indonesia 2024')
st.caption('Sumber: Badan Pusat Statistik (BPS), 2024. Kemiskinan, IPM, TPT, dan RLS tingkat provinsi.')

# Sidebar: filter
st.sidebar.header('Filter')
pilihan_prov = st.sidebar.selectbox('Provinsi', ['Semua provinsi'] + sorted(prov['provinsi']))
periode_miskin = st.sidebar.radio('Periode kemiskinan', ['September', 'Maret'])
periode_tpt = st.sidebar.radio('Periode TPT', ['Agustus', 'Februari'])

df = pilih_periode(prov, periode_miskin, periode_tpt)
nasional = nasional_periode(nas, periode_miskin, periode_tpt)

def fmt(x):
    return 'tidak tersedia' if pd.isna(x) else f'{x:.2f}'

# Kartu ringkasan
for kol, kode in zip(st.columns(4), ['kemiskinan', 'ipm', 'tpt', 'rls']):
    r = ringkasan(df, kode)
    if pilihan_prov == 'Semua provinsi':
        nilai = r['rata']
        ket = 'Rata-rata 38 provinsi'
    else:
        nilai = df.loc[df['provinsi'] == pilihan_prov, kode].iloc[0]
        ket = pilihan_prov
    with kol.container(border=True):
        st.metric(NAMA[kode], fmt(nilai))
        st.caption(ket + '. Nasional: ' + fmt(nasional[kode]))
        st.caption('Tertinggi: ' + r['tertinggi'][0] + '. Terendah: ' + r['terendah'][0] + '.')
        
tab1, tab2, tab3, tab4 = st.tabs(['Ringkasan', 'Korelasi', 'Data', 'Tentang Data'])
with tab1:
    urut = df.sort_values('kemiskinan').copy()
    urut['warna'] = urut['provinsi'].apply(lambda p: 'Terpilih' if p == pilihan_prov else 'Lainnya')
    fig = px.bar(
        urut, x='kemiskinan', y='provinsi', orientation='h', color='warna',
        color_discrete_map={'Terpilih': WARNA['sorot'], 'Lainnya': WARNA['utama']},
        labels={'kemiskinan': NAMA['kemiskinan'], 'provinsi': ''},
        title='Persentase Penduduk Miskin per Provinsi, 2024 (' + periode_miskin + ')',
        height=900,
    )
    fig.add_vline(x=nasional['kemiskinan'], line_dash='dash',
                  line_color=WARNA['netral'], annotation_text='Nasional')
    fig.update_yaxes(categoryorder='array', categoryarray=urut['provinsi'].tolist())
    fig.update_layout(showlegend=False)
    st.plotly_chart(gaya_grafik(fig))

    pilih = st.selectbox('Bandingkan dengan indikator', ['ipm', 'tpt', 'rls'],
                         format_func=lambda k: NAMA[k])
    fig2 = px.bar(
        df.sort_values(pilih), x=pilih, y='provinsi', orientation='h',
        color=pilih, color_continuous_scale=WARNA['sekuensial'],
        labels={pilih: NAMA[pilih], 'provinsi': ''},
        title=NAMA[pilih] + ' per Provinsi, 2024', height=900,
    )
    fig2.add_vline(x=nasional[pilih], line_dash='dash',
                   line_color=WARNA['netral'], annotation_text='Nasional')
    fig2.update_layout(coloraxis_showscale=False)
    st.plotly_chart(gaya_grafik(fig2))