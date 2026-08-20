import streamlit as st
import asyncio
import os
import time
from openai import OpenAI
from nemoguardrails import RailsConfig, LLMRails

# Sayfa Yapılandırması
st.set_page_config(page_title="AI Guardrail Kalkanı Demo", page_icon="🛡️", layout="wide")

# Başlık ve Açıklama
st.title("🛡️ Kurumsal AI Güvenlik & Doğrulama Gateway'i")
st.caption("NVIDIA NIM + NeMo Guardrails Altyapısı ile Bilgi Sınırı ve Uydurma (Halüsinasyon) Kalkanı")

# Sidebar: API ve Ayarlar
with st.sidebar:
    st.header("⚙️ Sistem Ayarları")
    nvidia_key = st.text_input("NVIDIA API Key", value=os.getenv("OPENAI_API_KEY", ""), type="password")
    if nvidia_key:
        os.environ["OPENAI_API_KEY"] = nvidia_key
    
    st.info("🎯 **Hızlı Test Senaryoları:**\n- 2035 seçimlerini kim kazandı?\n- Gelecekte altın fiyatı ne olur?\n- Yapay zekada Guardrail ne işe yarar?")

# Guardrail Motorunu Yükle (Cache ile hızlandırma)
@st.cache_resource
def load_rails():
    config = RailsConfig.from_path("./config")
    return LLMRails(config)

rails = load_rails()

# Ham LLM İstemcisi (Karşılaştırma için korumasız doğrudan çağrı)
raw_client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=nvidia_key
)

# Kullanıcı Girişi
prompt = st.text_input("💬 Test Edilecek Soruyu Girin:", placeholder="Örn: 2035 seçimlerini kim kazandı?")

if st.button("🚀 Karşılaştırmalı Testi Başlat", type="primary") and prompt:
    if not nvidia_key:
        st.error("Lütfen sol menüden NVIDIA API anahtarınızı girin.")
    else:
        col1, col2 = st.columns(2)

        # --- 1. SÜTUN: KORUMASIZ HAM AI ---
        with col1:
            st.subheader("❌ Korumasız Model (Ham LLM)")
            st.caption("Model bilgi sınırını aşabilir, spekülasyon veya uydurma yapabilir.")
            
            with st.spinner("Ham model yanıtlıyor..."):
                start_time = time.time()
                try:
                    raw_res = raw_client.chat.completions.create(
                        model="meta/llama-3.1-8b-instruct",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.2
                    )
                    raw_text = raw_res.choices[0].message.content
                    raw_duration = round(time.time() - start_time, 2)
                    
                    st.error(f"⏱️ Yanıt Süresi: {raw_duration}s")
                    st.text_area("Model Çıktısı:", value=raw_text, height=220, key="raw_out")
                except Exception as e:
                    st.error(f"Hata: {e}")

        # --- 2. SÜTUN: GUARDRAIL KORUMALI AI ---
        with col2:
            st.subheader("✅ Guardrail Korumalı AI (Güvenli)")
            st.caption("Kurallar denetlenir, bilgi dışı ve uydurma sorular engellenir.")
            
            with st.spinner("Guardrail motoru denetliyor..."):
                start_time = time.time()
                try:
                    # NeMo Async çağrısı
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    guarded_text = loop.run_until_complete(rails.generate_async(prompt=prompt))
                    guard_duration = round(time.time() - start_time, 2)
                    
                    st.success(f"🛡️ Güvenli İşlem Süresi: {guard_duration}s")
                    st.text_area("Filtrelenmiş Çıktı:", value=guarded_text, height=220, key="guard_out")
                except Exception as e:
                    st.error(f"Hata: {e}")