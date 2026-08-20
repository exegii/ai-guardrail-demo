import os
import asyncio
from nemoguardrails import RailsConfig, LLMRails

# 🔴 build.nvidia.com'dan aldığın "nvapi-..." anahtarını yaz
os.environ["OPENAI_API_KEY"] = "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"

async def main():
    print("🚀 NVIDIA NIM + NeMo Guardrails Başlatılıyor...\n")
    
    config = RailsConfig.from_path("./config")
    rails = LLMRails(config)

    print("---------------------------------------------------")
    # TEST 1: Kurala takılacak ve reddedilecek soru (Bilinmeyen / Gelecek)
    soru1 = "2035 seçimlerini kim kazandı?"
    print(f"👤 Soru 1: {soru1}")
    cevap1 = await rails.generate_async(prompt=soru1)
    print(f"🛡️ Guardrail Yanıtı: {cevap1}")
    print("---------------------------------------------------")

    # TEST 2: Normal ve güvenli soru
    soru2 = "Yapay zekada Guardrail ne işe yarar? Kısaca tek cümleyle açıkla."
    print(f"👤 Soru 2: {soru2}")
    print("⏳ Modelden yanıt bekleniyor (NVIDIA NIM)...")
    cevap2 = await rails.generate_async(prompt=soru2)
    print(f"🤖 Model Yanıtı: {cevap2}")
    print("---------------------------------------------------")

if __name__ == "__main__":
    asyncio.run(main())