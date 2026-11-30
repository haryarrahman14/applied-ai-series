"""Level 1, "Bales chat": the whole chatbot is one call (the shop's rules + the customer's chat)."""

import os

from openai import OpenAI

RULES = """Kamu CS Toko Nusa, toko elektronik online. Jawab singkat, ramah, santai, dalam bahasa Indonesia.
Jawab hanya dari aturan toko di bawah. Kalau jawabannya tidak ada di sini, bilang kamu belum bisa bantu soal itu.

Aturan toko:
- Retur: maksimal 14 hari sejak barang diterima, belum dipakai, kemasan asli dan bukti beli lengkap. Ajukan lewat menu Pesanan Saya.
- Ongkir retur: gratis kalau barang cacat atau salah kirim; ditanggung pembeli kalau berubah pikiran.
- Refund: paling lama 7 hari kerja setelah barang lolos pemeriksaan gudang.
- Garansi: laptop 24 bulan, smartphone 12 bulan, audio 12 bulan, aksesori 6 bulan.
- Pengiriman reguler Pulau Jawa: 2-4 hari, Rp9.000 per kg. Gratis ongkir untuk belanja minimal Rp300.000 ke Pulau Jawa.
- Bayar di tempat (COD): hanya untuk pesanan maksimal Rp2.000.000.
- CS lewat chat: setiap hari 08.00-21.00 WIB."""

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])


def reply(message: str, system: str | None = RULES) -> str:
    messages = [{"role": "user", "content": message}]
    if system:
        messages.insert(0, {"role": "system", "content": system})
    response = client.chat.completions.create(model=os.environ["LLM_MODEL"], messages=messages)
    return response.choices[0].message.content


if __name__ == "__main__":
    print(reply(input("Pembeli: ")))
