import pandas as pd
import plotly.express as px
import json
import pydeck as pdk


def antarperiode(prov, nama_provinsi):
    baris = prov[prov['provinsi'] == nama_provinsi].iloc[0]

    data = pd.DataFrame({
        'Periode': ['Maret', 'September'],
        'Nilai': [
            baris['kemiskinan_maret'],
            baris['kemiskinan_sept']
        ]
    })

    fig = px.bar(
        data,
        x='Periode',
        y='Nilai',
        color_discrete_sequence=['#2563EB'],
        title='Kemiskinan ' + nama_provinsi +
              ': Maret vs September 2024 (%)'
    )

    return fig

def perbandingan_tpt(prov, nama_provinsi):
    baris = prov[prov['provinsi'] == nama_provinsi].iloc[0]

    data = pd.DataFrame({
        'Periode': ['Februari', 'Agustus'],
        'Nilai': [
            baris['tpt_feb'],
            baris['tpt_agt']
        ]
    })

    fig = px.bar(
        data,
        x='Periode',
        y='Nilai',
        color_discrete_sequence=['#F97316'],
        title='TPT ' + nama_provinsi +
              ': Februari vs Agustus 2024 (%)'
    )

    return fig

def peta_kemiskinan(periode="September"):
    # Baca data kemiskinan
    df = pd.read_csv("data/data_bersih.csv")

    # Baca GeoJSON
    with open(
        "data/geo/indonesia_provinsi_bersih.geojson",
        encoding="utf-8"
    ) as f:
        geojson = json.load(f)

    # Penyesuaian nama provinsi
    penyesuaian_nama = {
        "DAERAH ISTIMEWA YOGYAKARTA": "DI YOGYAKARTA",
        "KEPULAUAN BANGKA BELITUNG": "KEP. BANGKA BELITUNG",
        "KEPULAUAN RIAU": "KEP. RIAU",
    }

    # Tentukan kolom berdasarkan periode
    if periode == "Maret":
        kolom = "kemiskinan_maret"
    else:
        kolom = "kemiskinan_sept"

    # Siapkan data kemiskinan per provinsi
    data_provinsi = {}

    for _, row in df.iterrows():
        nama = row["provinsi"].strip().upper()
        nama = penyesuaian_nama.get(nama, nama)
        data_provinsi[nama] = row[kolom]

    nilai = [
        float(v)
        for v in data_provinsi.values()
        if pd.notna(v)
    ]

    nilai_min = min(nilai)
    nilai_max = max(nilai)

    # Fungsi warna gradasi
    def warna_gradasi(angka):
        if nilai_max == nilai_min:
            t = 0
        else:
            t = (angka - nilai_min) / (nilai_max - nilai_min)

        r = int(220 - (160 * t))
        g = int(240 - (150 * t))
        b = int(255 - (30 * t))

        return [r, g, b, 200]

    # Buat layer setiap provinsi
    layers = []

    for fitur in geojson["features"]:
        nama_geo = fitur["properties"]["PROVINSI"].strip().upper()
        nama_geo = penyesuaian_nama.get(nama_geo, nama_geo)

        angka = data_provinsi.get(nama_geo)

        if angka is None or pd.isna(angka):
            warna = [180, 180, 180, 180]
        else:
            warna = warna_gradasi(float(angka))

        fitur_tunggal = {
            "type": "FeatureCollection",
            "features": [fitur]
        }

        layers.append(
            pdk.Layer(
                "GeoJsonLayer",
                data=fitur_tunggal,
                pickable=True,
                filled=True,
                stroked=True,
                get_fill_color=warna,
                get_line_color=[40, 40, 40, 255],
                line_width_min_pixels=1
            )
        )

    # Pengaturan tampilan peta
    view = pdk.ViewState(
        latitude=-2.5,
        longitude=118,
        zoom=3.5,
        pitch=0,
        bearing=0
    )

    deck = pdk.Deck(
        layers=layers,
        initial_view_state=view,
        map_style=None,
        tooltip={"text": "{PROVINSI}"}
    )

    return deck

    # Pengaturan tampilan peta
    fig.update_geos(
    fitbounds="locations",
    projection_type="mercator",
    showcountries=True,
    showcoastlines=True,
    showland=True,
    landcolor="lightgray",
    showocean=True,
    oceancolor="white",
    bgcolor="white"
)

    fig.update_layout(
        height=600,
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar_title="Kemiskinan (%)"
    )

    return fig

def antarperiode_nasional(nas):
    data = pd.DataFrame({
        'Periode': ['Maret', 'September'],
        'Nilai': [
            nas['kemiskinan_maret'],
            nas['kemiskinan_sept']
        ]
    })

    fig = px.bar(
        data,
        x='Periode',
        y='Nilai',
        color_discrete_sequence=['#2563EB'],
        title='Kemiskinan Nasional: Maret vs September 2024 (%)'
    )

    return fig


def perbandingan_tpt_nasional(nas):
    data = pd.DataFrame({
        'Periode': ['Februari', 'Agustus'],
        'Nilai': [
            nas['tpt_feb'],
            nas['tpt_agt']
        ]
    })

    fig = px.bar(
        data,
        x='Periode',
        y='Nilai',
        color_discrete_sequence=['#F97316'],
        title='TPT Nasional: Februari vs Agustus 2024 (%)'
    )

    return fig