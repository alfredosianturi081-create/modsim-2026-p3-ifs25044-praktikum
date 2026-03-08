import streamlit as st
import simpy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ----------------------------------------------------
# STREAMLIT TITLE
# ----------------------------------------------------
st.title("Simulasi DES - Sistem Piket IT Del")
st.write("Model proses: memasukkan lauk → mengangkat ompreng → menambahkan nasi")

# ----------------------------------------------------
# INPUT USER
# ----------------------------------------------------
st.sidebar.header("Parameter Simulasi")

TOTAL_OMPRENG = st.sidebar.number_input("Jumlah Ompreng", min_value=1, value=180)
JUMLAH_PETUGAS = st.sidebar.number_input("Jumlah Petugas", min_value=1, value=7)

WAKTU_LAUK = (30, 60)
WAKTU_ANGKAT = (20, 60)
WAKTU_NASI = (30, 60)

# ----------------------------------------------------
# DATA STORAGE
# ----------------------------------------------------
waktu_mulai = []
waktu_selesai = []
waktu_tunggu = []

# ----------------------------------------------------
# PROSES DES
# ----------------------------------------------------
def proses_ompreng(env, nama, petugas):
    datang = env.now
    
    # Tahap 1
    with petugas.request() as req:
        yield req
        yield env.timeout(np.random.uniform(*WAKTU_LAUK))
    
    # Tahap 2
    with petugas.request() as req:
        yield req
        yield env.timeout(np.random.uniform(*WAKTU_ANGKAT))
        
    # Tahap 3
    with petugas.request() as req:
        yield req
        yield env.timeout(np.random.uniform(*WAKTU_NASI))

    selesai = env.now
    
    waktu_mulai.append(datang)
    waktu_selesai.append(selesai)
    waktu_tunggu.append(selesai - datang)

def generator_ompreng(env, petugas):
    for i in range(TOTAL_OMPRENG):
        env.process(proses_ompreng(env, f"Ompreng-{i+1}", petugas))
        yield env.timeout(0)

# ----------------------------------------------------
# RUN SIMULATION BUTTON
# ----------------------------------------------------
if st.button("Jalankan Simulasi"):
    env = simpy.Environment()
    petugas = simpy.Resource(env, capacity=JUMLAH_PETUGAS)

    env.process(generator_ompreng(env, petugas))
    env.run()

    df = pd.DataFrame({
        "mulai": waktu_mulai,
        "selesai": waktu_selesai,
        "durasi_total": waktu_tunggu
    })

    st.success("Simulasi selesai!")

    # ----------------------------------------------------
    # HASIL ANALISIS
    # ----------------------------------------------------
    total_waktu = df["selesai"].max()
    rata_waktu = df["durasi_total"].mean()
    utilisasi = df["durasi_total"].sum() / (JUMLAH_PETUGAS * total_waktu)

    st.subheader("📌 Hasil Simulasi")
    st.write(f"**Total Ompreng:** {TOTAL_OMPRENG}")
    st.write(f"**Jumlah Petugas:** {JUMLAH_PETUGAS}")
    st.write(f"**Total Waktu Selesai:** {total_waktu/60:.2f} menit")
    st.write(f"**Rata-rata Durasi:** {rata_waktu:.2f} detik")
    st.write(f"**Utilisasi Petugas:** {utilisasi*100:.2f}%")

    st.subheader("📄 DataFrame Hasil Simulasi")
    st.dataframe(df)

    # ----------------------------------------------------
    # GRAPH: HISTOGRAM DURASI
    # ----------------------------------------------------
    st.subheader("📊 Distribusi Durasi Ompreng")

    fig1, ax1 = plt.subplots()
    ax1.hist(df["durasi_total"], bins=25)
    ax1.set_xlabel("Detik")
    ax1.set_ylabel("Frekuensi")
    ax1.set_title("Distribusi Durasi Total Ompreng")
    st.pyplot(fig1)

    # ----------------------------------------------------
    # GRAPH: TIMELINE OMRENG SELESAI
    # ----------------------------------------------------
    st.subheader("📈 Timeline Penyelesaian Ompreng")

    fig2, ax2 = plt.subplots(figsize=(10, 3))
    ax2.scatter(df.index, df["selesai"], s=8)
    ax2.set_xlabel("Ompreng ke-")
    ax2.set_ylabel("Detik")
    ax2.set_title("Timeline Penyelesaian Ompreng")
    st.pyplot(fig2)

else:
    st.warning("Klik tombol **Jalankan Simulasi** untuk memulai.")
