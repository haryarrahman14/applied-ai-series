"""Level 1, "Reply to chats": the whole chatbot is one request to an AI model, carrying the store's rules and the customer's message."""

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

client = OpenAI()  # reads OPENAI_API_KEY and OPENAI_BASE_URL from the environment


def reply(message):
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": message},
        ],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print(reply(input("Pembeli: ")))
