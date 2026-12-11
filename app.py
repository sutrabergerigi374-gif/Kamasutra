import datetime
import io
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import requests
import streamlit as st

# 1. Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="CEXP-CLOUD LOV Container Viewer",
    page_icon="📦",
    layout="wide",
)

# 2. Tampilan sederhana + kaca. Menu Streamlit tetap disembunyikan.
hide_streamlit_style = """
    <style>
    #MainMenu {visibility: hidden !important; display: none !important;}
    header {visibility: hidden !important; display: none !important;}
    footer {visibility: hidden !important; display: none !important;}
    footer[data-testid="stFooter"] {display: none !important; visibility: hidden !important;}
    .stDeployButton {display: none !important;}
    div[data-testid="stToolbar"] {visibility: hidden !important; height: 0px !important;}
    div[data-testid="stDecoration"] {visibility: hidden !important; width: 0px !important; height: 0px !important;}
    div[data-testid="stStatusWidget"] {visibility: hidden !important; display: none !important;}
    .stApp > footer {display: none !important; visibility: hidden !important;}
    [data-testid="stAppViewBlockContainer"] + div {display: none !important;}
    div[class*="viewerBadge"] {display: none !important;}
    div[class*="stAppViewerBadges"] {display: none !important;}
    iframe[title="Streamlit App Viewer"] {display: none !important;}

    .stApp {
        background:
            radial-gradient(820px 420px at 0% -10%, rgba(126, 176, 255, 0.45), transparent 60%),
            radial-gradient(720px 420px at 100% 0%, rgba(255, 196, 150, 0.38), transparent 55%),
            linear-gradient(165deg, #eef3fb 0%, #f8f5f2 48%, #e8eef8 100%);
        color: #1c2430;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
        max-width: 1080px;
    }
    h1 {
        letter-spacing: -0.03em;
        font-size: 1.8rem !important;
        margin-bottom: 0.15rem;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.46) !important;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.72) !important;
        border-radius: 20px !important;
        box-shadow: 0 12px 32px rgba(40, 60, 90, 0.08);
        padding: 0.4rem 0.2rem 0.2rem;
    }
    div[data-testid="stMetric"],
    div[data-testid="stExpander"],
    div[data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.5) !important;
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.75) !important;
        border-radius: 16px !important;
    }
    div[data-testid="stMetric"] {
        padding: 0.7rem 0.9rem;
        box-shadow: 0 8px 22px rgba(40, 60, 90, 0.06);
    }
    div[data-baseweb="select"] > div,
    div[data-testid="stTextInput"] input,
    div[data-testid="stDateInput"] > div > div {
        background: rgba(255, 255, 255, 0.62) !important;
        border-radius: 12px !important;
    }
    .stButton > button {
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.8);
        background: rgba(255, 255, 255, 0.5);
        backdrop-filter: blur(12px);
        font-weight: 650;
        min-height: 2.7rem;
    }
    .stButton > button[kind="primary"] {
        background: rgba(27, 74, 122, 0.9);
        color: white;
        border-color: transparent;
    }
    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.7);
        background: rgba(255, 255, 255, 0.4);
    }
    </style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

st.title("Alfastore — LOV Container")
st.caption(
    "1. Pilih toko dan tanggal.  2. Muat faktur.  3. Pilih nomor faktur untuk melihat kontainer."
)

# Kamus / Dictionary Store ID dan Nama Toko
STORE_OPTIONS = {
    "M1U8": "M1U8 - KARANGTALUN TLA",
    "M953": "M953 - KALIDAWIR TLG",
    "M885": "M885 - JABON TULUNGAGUNG",
    "M1S6": "M1S6 - NGUNUT KRAJAN TLA",
    "M1S4": "M1S4 - TUGU TULUNGAGUNG",
    "M750": "M750 - KALANGAN TULUNGAGUNG",
    "M1Z4": "M1Z4 - PAKISREJO TLA",
    "M898": "M898 - KALIWUNGU T.A",
    "M888": "M888 - KACANGAN TULUNGAGUNG",
    "M2A7": "M2A7 - PANDEAN TLA",
    "M1Z3": "M1Z3 - KSO+ NGUNUT",
    "2MC5": "2MC5 - NGUNUT BARU TLA",
    "M1T7": "M1T7 - SAMBIDOPLANG TLA",
    "M2C1": "M2C1 - SUMBERAGUNG TLA",
    "M812": "M812 - REJOTANGAN TLG",
    "M1Z7": "M1Z7 - SELOREJO TLA",
    "2M71": "2M71 - KALIWUNGU BARU",
    "M1Y5": "M1Y5 - BALESONO TLA",
}

with st.container(border=True):
    col_input1, col_input2, col_input3 = st.columns([2, 1, 1])

    with col_input1:
        selected_store_label = st.selectbox(
            "Toko",
            options=list(STORE_OPTIONS.values()),
            index=8,  # Default M888 KACANGAN TULUNGAGUNG
        )

    with col_input2:
        selected_date = st.date_input(
            "Tanggal", value=datetime.date.today()
        )

    with col_input3:
        filter_val = st.text_input(
            "Filter", value="", help="Nilai filter jika ada", placeholder="Opsional"
        )

    btn_load = st.button("Muat daftar faktur", type="primary", use_container_width=True)

# Mengambil Kode Store ID (4 karakter pertama) dan Format Tanggal
store_id = selected_store_label.split(" - ")[0]
date_str = selected_date.strftime("%Y-%m-%d")

# Endpoint API
endpoint_list = "/prd/api/lpb/tablet/lpb/get_faktur/"
endpoint_detail = "/to/api/lpb/tablet/lpb/detail_faktur_unchecking/"

# Header API (Menggunakan identitas sistem standar)
headers = {
    "User-Agent": (
        "Dalvik/2.1.0 (Linux; U; Android 11; RMX1971 Build/RKQ1.201217.002)"
    ),
    "Accept": "application/json",
    "Content-Type": "application/json",
    "App-Name": "LPB-CLOUD",
    "Version-App": "V.2024.10.15",
    "Version-Code": "11",
    "App-Uid": "10269",
    "User-Id": "24123825",
    "Store-Id": store_id,
    "Api-Key": "iVOZX9MLmKrj1L8R23uF1aryMR1vGMXG",
    "Platform": "ANDROID",
    "Host": "app.alfastore.co.id",
    "Connection": "Keep-Alive",
    "Accept-Encoding": "gzip",
}


# Fungsi Format Rupiah Presisi
def format_rupiah_murni(val):
    try:
        if pd.isna(val) or val == "":
            return "Rp 0"
        clean_val = str(val).split(".")[0]
        num = int("".join(filter(str.isdigit, clean_val)))
        return f"Rp {num:,}".replace(",", ".")
    except Exception:
        return str(val)


# Fungsi Pembuat File Excel Rapi
def buat_excel_rapi(df_summary, df_detail, no_faktur, store_label):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        # Sheet 1: Ringkasan LOV Container (mulai baris ke-4 agar ada kop laporan)
        if df_summary is not None and not df_summary.empty:
            df_summary.to_excel(
                writer, index=False, sheet_name="Ringkasan_LOV", startrow=3
            )

        # Sheet 2: Detail Semua Item (mulai baris ke-4)
        df_detail.to_excel(
            writer, index=False, sheet_name="Detail_Item", startrow=3
        )

        # Styling untuk semua sheet yang terbentuk
        workbook = writer.book
        header_fill = PatternFill(
            start_color="1F4E78", end_color="1F4E78", fill_type="solid"
        )
        header_font = Font(color="FFFFFF", bold=True, size=11)
        title_font = Font(bold=True, size=13, color="1F4E78")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for sheet_name in workbook.sheetnames:
            ws = workbook[sheet_name]

            # Tulis Judul & Info PO di baris 1 & 2
            ws["A1"] = f"LAPORAN {sheet_name.replace('_', ' ').upper()}"
            ws["A1"].font = title_font
            ws["A2"] = f"Toko: {store_label} | No. Faktur: {no_faktur}"
            ws["A2"].font = Font(italic=True, size=10)

            # Styling Header Tabel (Baris ke-4)
            for cell in ws[4]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(
                    horizontal="center", vertical="center"
                )
                cell.border = thin_border

            # Styling Isi Data & Auto-fit Lebar Kolom
            for col_idx, col in enumerate(ws.columns, start=1):
                max_length = 0
                col_letter = get_column_letter(col_idx)

                for cell in col:
                    # Beri border untuk baris tabel (baris >= 4)
                    if cell.row >= 4:
                        cell.border = thin_border
                        if cell.row > 4:
                            cell.alignment = Alignment(vertical="center")

                    # Hitung panjang karakter (abaikan kop baris 1 & 2)
                    if cell.row >= 4 and cell.value is not None:
                        max_length = max(max_length, len(str(cell.value)))

                # Atur lebar kolom dengan ruang ekstra
                ws.column_dimensions[col_letter].width = max_length + 4

            # Bekukan header agar nyaman saat di-scroll di Excel
            ws.freeze_panes = "A5"

    return output.getvalue()


if btn_load:
    url = f"https://app.alfastore.co.id{endpoint_list}"
    params = {"storeId": store_id, "date": date_str, "filter": filter_val}

    with st.spinner("Menghubungkan ke server..."):
        try:
            response = requests.get(
                url, headers=headers, params=params, timeout=15
            )

            if response.status_code == 200:
                res_json = response.json()
                items = res_json.get("data", [])

                if isinstance(items, list) and len(items) > 0:
                    st.success(
                        f"Daftar faktur siap. Toko: **{selected_store_label}** · Tanggal: {date_str}"
                    )
                    st.session_state["faktur_items"] = items
                    st.session_state["store_id"] = store_id
                    st.session_state["store_label"] = selected_store_label
                else:
                    st.warning(
                        "Data kosong dari server untuk toko dan tanggal ini."
                    )
                    if "faktur_items" in st.session_state:
                        del st.session_state["faktur_items"]

            elif response.status_code == 204:
                st.warning(
                    "Tidak ada faktur untuk toko dan tanggal ini."
                )
                if "faktur_items" in st.session_state:
                    del st.session_state["faktur_items"]

            else:
                st.error(
                    f"Gagal mengambil data. Status Code: {response.status_code}"
                )

        except Exception as e:
            st.error(f"Terjadi kesalahan koneksi: {e}")

# Tampilkan data jika sudah dimuat
if "faktur_items" in st.session_state:
    items = st.session_state["faktur_items"]
    current_store = st.session_state["store_id"]
    current_label = st.session_state.get("store_label", current_store)

    df_list = pd.DataFrame(items)

    if "total_faktur" in df_list.columns:
        df_list["total_faktur"] = df_list["total_faktur"].apply(
            format_rupiah_murni
        )

    with st.container(border=True):
        st.subheader(f"PO kiriman · {current_label}")
        st.dataframe(df_list, use_container_width=True, hide_index=True)

        list_faktur = [item.get("faktur") for item in items if "faktur" in item]

        if list_faktur:
            pick_col, open_col = st.columns([3, 1])
            with pick_col:
                selected_faktur = st.selectbox("Nomor faktur", list_faktur)
            with open_col:
                st.markdown("<div style='height:1.7rem'></div>", unsafe_allow_html=True)
                buka_lov = st.button("Buka isi", type="primary", use_container_width=True)
        else:
            selected_faktur = None
            buka_lov = False
            st.info("Tidak ada faktur yang tersedia untuk dipilih.")

    if list_faktur:
        selected_row = next(
            (item for item in items if item.get("faktur") == selected_faktur),
            {},
        )
        raw_total_faktur = selected_row.get("total_faktur", 0)
        formatted_total_rp = format_rupiah_murni(raw_total_faktur)

        if buka_lov:
            detail_url = f"https://app.alfastore.co.id{endpoint_detail}"
            detail_params = {
                "storeId": current_store,
                "faktur": selected_faktur,
            }

            with st.spinner(
                f"Memuat LOV Container untuk Faktur {selected_faktur}..."
            ):
                try:
                    det_response = requests.post(
                        detail_url,
                        headers=headers,
                        params=detail_params,
                        timeout=15,
                    )

                    if det_response.status_code == 200:
                        det_json = det_response.json()
                        det_items = det_json.get("data", [])

                        if isinstance(det_items, list) and len(det_items) > 0:
                            df_detail = pd.DataFrame(det_items)

                            if "conv2" in df_detail.columns:
                                df_detail = df_detail.drop(columns=["conv2"])

                            st.session_state["df_detail"] = df_detail
                            st.session_state["faktur_active"] = selected_faktur
                            st.session_state["formatted_total_rp"] = (
                                formatted_total_rp
                            )
                        else:
                            st.info("Detail data kosong.")
                    elif det_response.status_code == 204:
                        st.warning(
                            "Detail data faktur ini kosong."
                        )
                    else:
                        st.error(
                            f"Gagal mengambil detail. Status: {det_response.status_code}"
                        )

                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")

        if (
            "df_detail" in st.session_state
            and st.session_state.get("faktur_active") == selected_faktur
        ):
            df_detail = st.session_state["df_detail"]
            formatted_total_rp = st.session_state["formatted_total_rp"]

            st.success(f"Isi PO **{selected_faktur}** sudah dimuat.")

            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric("Jenis item", f"{len(df_detail)} PLU")
            col_m2.metric("Total faktur", formatted_total_rp)

            if "kontainer" in df_detail.columns:
                total_knt = len(df_detail["kontainer"].dropna().unique())
                col_m3.metric("Kontainer", f"{total_knt}")
            else:
                col_m3.metric("Kontainer", "-")

            # Hitung ringkasan LOV terlebih dahulu agar bisa ikut di-export ke Excel
            lov_summary = pd.DataFrame()
            qty_col = (
                "qty_ship"
                if "qty_ship" in df_detail.columns
                else (
                    "qty_pick"
                    if "qty_pick" in df_detail.columns
                    else df_detail.columns[0]
                )
            )
            if "kontainer" in df_detail.columns:
                lov_summary = (
                    df_detail.groupby("kontainer")
                    .agg(
                        Item=("plu", "count"),
                        Qty=(qty_col, "sum"),
                    )
                    .reset_index()
                )
                lov_summary.columns = ["Container", "Item", "Qty"]

            excel_data = buat_excel_rapi(
                df_summary=lov_summary,
                df_detail=df_detail,
                no_faktur=selected_faktur,
                store_label=current_label,
            )

            st.download_button(
                label="Unduh Excel",
                data=excel_data,
                file_name=f"LOV_{current_store}_{selected_faktur}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

            search_query = st.text_input(
                "Cari barang di PO ini",
                value="",
                placeholder="Kode PLU atau nama barang",
            )

            if search_query.strip():
                q = search_query.strip().lower()

                mask = pd.Series(False, index=df_detail.index)
                if "plu" in df_detail.columns:
                    mask = mask | df_detail["plu"].astype(
                        str
                    ).str.lower().str.contains(q)
                if "descp" in df_detail.columns:
                    mask = mask | df_detail["descp"].astype(
                        str
                    ).str.lower().str.contains(q)

                df_search_res = df_detail[mask]

                if not df_search_res.empty:
                    st.success(f"{len(df_search_res)} item ditemukan.")
                    st.dataframe(
                        df_search_res, use_container_width=True, hide_index=True
                    )
                else:
                    st.warning(
                        f"'{search_query}' tidak ada di PO ini."
                    )

            if "kontainer" in df_detail.columns and not lov_summary.empty:
                tab_ringkas, tab_satu, tab_semua = st.tabs(
                    ["Ringkasan", "Satu kontainer", "Semua kontainer"]
                )

                with tab_ringkas:
                    st.dataframe(
                        lov_summary, use_container_width=True, hide_index=True
                    )

                with tab_satu:
                    daftar_kontainer = lov_summary["Container"].tolist()
                    pilihan_kontainer = st.selectbox(
                        "Kontainer", daftar_kontainer
                    )

                    if pilihan_kontainer:
                        df_sub = df_detail[
                            df_detail["kontainer"].astype(str)
                            == str(pilihan_kontainer)
                        ]
                        st.caption(
                            f"{pilihan_kontainer} · {len(df_sub)} item"
                        )
                        st.dataframe(
                            df_sub, use_container_width=True, hide_index=True
                        )

                with tab_semua:
                    daftar_kontainer = lov_summary["Container"].tolist()
                    for kontainer in daftar_kontainer:
                        df_sub_exp = df_detail[
                            df_detail["kontainer"].astype(str) == str(kontainer)
                        ]
                        jml_item = len(df_sub_exp)
                        total_qty_sub = pd.to_numeric(
                            df_sub_exp[qty_col], errors="coerce"
                        ).sum()

                        label_expander = (
                            f"{kontainer}  ·  {jml_item} item  ·  qty {total_qty_sub:,.0f}"
                        )

                        with st.expander(label_expander):
                            st.dataframe(
                                df_sub_exp, use_container_width=True, hide_index=True
                            )

else:
    st.info("Pilih toko dan tanggal, lalu klik Muat daftar faktur.")
