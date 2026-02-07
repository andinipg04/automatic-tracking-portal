import streamlit as st
from supabase import create_client
import datetime

# --- KONEKSI SUPABASE ---
URL = "https://pctbfeykwlicuaoxusnb.supabase.co"
KEY = "sb_publishable_hoSqojmtQYb4PI_HLHRZig_gCOG4mgo"
supabase = create_client(URL, KEY)

st.set_page_config(page_title="DN Tracking Portal", layout="centered")

st.title("🚚 AUTOMATIC TRACKING PORTAL")
st.write("Khusus Forwarder: Masukkan nomor DN untuk update foto bukti.")

# --- FITUR PENCARIAN ---
dn_search = st.text_input("Masukkan Nomor DN SAP:", placeholder="Contoh: 4008123564")

# Pastikan inputan dipaksa jadi string (teks)
if dn_search:
    dn_clean = str(dn_search).strip() # Menghapus spasi jika tidak sengaja terketik
    query = supabase.table("dn_tracking").select("*").eq("dn_number", dn_clean).execute()
    
    if query.data:
        data_dn = query.data[0]
        st.info(f"DN Ditemukan untuk Customer: **{data_dn['customer_name']}**")
        st.write(f"Status Saat Ini: `{data_dn['status']}`")

        # --- FITUR KAMERA ---
        img_file = st.camera_input("Ambil Foto DN yang sudah di-TTD & Stempel")

        if img_file:
            st.warning("Sedang memproses upload...")
            try:
                # 1. Siapkan data
                file_content = img_file.getvalue()
                time_stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                file_name = f"{dn_search}_{time_stamp}.png"

                # 2. PROSES UPLOAD (Langsung jalankan)
                # Jika baris ini gagal, dia akan langsung lari ke bagian 'except' di bawah
                supabase.storage.from_("bukti-dn").upload(
                    path=file_name, 
                    file=file_content,
                    file_options={"content-type": "image/png"}
                )

                # 3. Jika sampai sini berarti upload BERHASIL, ambil link-nya
                public_url = supabase.storage.from_("bukti-dn").get_public_url(file_name)
                
                # 4. Update Tabel Database
                supabase.table("dn_tracking").update({
                    "status": "Delivered",
                    "photo_url": public_url
                }).eq("dn_number", dn_search).execute()
                
                st.success(f"✅ Berhasil! DN {dn_search} sudah update ke Delivered.")
                st.balloons()

            except Exception as e:
                # Jika ada error (termasuk error RLS tadi), akan muncul di sini
                st.error(f"Gagal memproses: {e}")
    else:
        st.error("Nomor DN tidak terdaftar di sistem. Silakan hubungi Admin.")