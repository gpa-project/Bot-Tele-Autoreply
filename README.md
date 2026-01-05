# 🤖 GPA PROJECT BOT - Advanced Telegram Bot

Bot otomatis untuk Telegram dengan fitur auto-reply cerdas, sistem learning, dan data tracking.

## 📋 Fitur Utama

✅ **Auto Reply Cerdas** - Respons otomatis berdasarkan keyword trigger (gacor, untung, deposit, withdraw, dll)
✅ **Deteksi Foto** - Reply khusus untuk pesan dengan gambar/screenshot menang
✅ **Sistem Keamanan** - Blokir iklan dan link competitor  
✅ **Welcome Message** - Sambut anggota baru dengan info bonus & keunggulan
✅ **Anti-Spam** - Cooldown otomatis untuk mencegah spam
✅ **Bahasa Indonesia Penuh** - Respons natural dan sesuai karakteristik orang Indonesia
✅ **Database Support** - Tracking user data dan aktivitas
✅ **Logging & Monitoring** - Tracking aktivitas bot lengkap

## 🚀 Persiapan Awal

### 1. Instalasi Python
Pastikan Anda sudah menginstal **Python 3.8+**

Cek versi Python:
```bash
python --version
```

### 2. Instalasi Dependencies
Buka PowerShell di folder Botborak dan jalankan:
```bash
pip install -r requirements.txt
```

## ⚙️ Konfigurasi

### 1. Dapatkan Bot Token
1. Buka Telegram dan cari `@BotFather`
2. Kirim `/newbot` untuk membuat bot baru
3. Ikuti instruksi dan salin **Bot Token**

### 2. Update Bot Token di File
Buka `borak.py` dan cari baris:
```python
BOT_TOKEN = "8450186072:AAHp7O2YRJSDIulxuQlvjNHNVnnom_oAytk"
```

Ganti dengan token Anda sendiri:
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```

### 3. (Opsional) Update Admin Contact
Ganti `@selvimyr128` dengan username admin Anda di response messages

## 📊 Database (JSON Storage)

Bot menggunakan **JSON files** untuk menyimpan data (simple dan mudah):
- `users.json` - Data user dan aktivitas
- `patterns.json` - Chat patterns untuk ML learning
- `transactions.json` - History WD/Deposit (opsional)
- `banned_users.json` - Daftar user yang diblock

**Semua file otomatis dibuat** saat bot pertama kali dijalankan di folder Botborak.

Format file JSON sangat simple dan mudah di-edit manual jika diperlukan!

## 🎯 Cara Menjalankan Bot

### Metode 1: Paling Mudah - Batch File (Windows)
1. Bot sudah menyediakan file `run_bot.bat`
2. **Double-click** `run_bot.bat` di folder Botborak
3. Bot langsung jalan! ✅

### Metode 2: Manual dengan PowerShell
```powershell
# Buka PowerShell di folder Botborak
python borak.py
```

### Metode 3: Menggunakan Virtual Environment (Advanced)
```powershell
# Buat virtual environment
python -m venv venv

# Aktifkan
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Jalankan bot
python borak.py
```

## 📱 Cara Menggunakan Bot

### 1. Tambahkan Bot ke Grup
1. Buka grup Telegram Anda
2. Klik **"Add Members"** → Cari bot Anda
3. Pilih bot dan tambahkan ke grup
4. Berikan permission **Delete Messages** & **Pin Messages**

### 2. Bot Akan Otomatis:
- ✅ Merespons keyword trigger (cuci, menang, withdraw, dll)
- ✅ Memberikan info deposit/withdraw
- ✅ Menyambut anggota baru
- ✅ Menghapus iklan & link competitor
- ✅ Memberikan engagement messages

### 3. Keyword yang Akan di-Trigger
Bot akan merespons otomatis jika ada kata:
- **Menang**: cuci, tembus, withdraw, menang, win, jackpot, kena, lebat, profit
- **Game**: spin, main, result, strike, tembak
- **Bonus**: deposit, modal, allin
- **Withdrawal**: withdraw, cashout, duit masuk
- **Apresiasi**: thanks, tq, syukur, alhamdulillah
- **Hype**: ong, gg, mantap, power, gila, best, cun
- **Dan lainnya...**

## 🔧 Customization

### Tambah Keyword Baru
Edit `TRIGGER_KEYWORDS` di `borak.py`:
```python
TRIGGER_KEYWORDS = [
    'cuci', 'tembus', 'withdraw',
    'keyword_baru_anda',  # Tambah di sini
    # ... rest of keywords
]
```

### Ubah Response Messages
Cari section `generate_reply()` dan edit array responses:
```python
win_responses = [
    "Response 1",
    "Response 2",
    "Response baru anda",
]
```

### Update Admin Contact
Cari dan ganti semua `@selvimyr128` dengan username admin Anda

## 🛡️ Fitur Keamanan

- **Anti-Spam**: Cooldown 10 detik antar reply
- **Security Handler**: Menghapus iklan & link competitor
- **Auto Delete**: Warning message dihapus otomatis setelah 10 detik
- **Bot Detection**: Abaikan pesan dari bot lain
- **Error Logging**: Tracking semua error untuk debugging

## 📊 Monitoring & Logging

Bot akan menampilkan log di console:
```
2024-01-06 10:30:45 - telegram.ext - INFO - 🎯 Triggered keywords: ['cuci', 'profit']
2024-01-06 10:30:46 - telegram.ext - INFO - ✅ Successfully replied to Botborak
```

## ❌ Troubleshooting

### Bot tidak merespons
- ✓ Pastikan bot sudah di-add ke grup
- ✓ Cek bot token benar di `borak.py`
- ✓ Pastikan bot punya permission delete messages
- ✓ Cek console untuk error messages

### Error: "ModuleNotFoundError: No module named 'telegram'"
```bash
pip install python-telegram-bot
```

### Bot berhenti tiba-tiba
Bot sudah dilengkapi auto-restart. Cek file log untuk error:
```bash
python borak.py 2> error.log
```

### Permission Error
Pastikan bot di-promote sebagai **Admin** dengan permission:
- ✓ Delete Messages
- ✓ Manage Messages
- ✓ Add/Remove Members
- ✓ Pin Messages

## 📈 Tips Penggunaan

1. **Set Bot di Private Mode OFF** - Agar bisa detect semua messages
2. **Add ke Group Settings** - "Restricting who can add this bot" → OFF
3. **Monitor Console Output** - Lihat aktivitas real-time
4. **Backup Bot Token** - Simpan token di tempat aman
5. **Update Regularly** - Check GitHub untuk update versi terbaru

## 🚨 Important Notes

⚠️ **JANGAN SHARE BOT TOKEN!** - Simpan dengan aman
⚠️ **Respons otomatis dapat disesuaikan** - Jangan gunakan untuk spam
⚠️ **Bot memerlukan koneksi internet 24/7** - Gunakan server untuk production
⚠️ **Follow Telegram ToS** - Jangan gunakan untuk aktivitas terlarang

## 📞 Support & Kontribusi

### Report Bug
Buat issue di GitHub dengan detail:
- Error message
- Screenshot console
- Steps untuk reproduce bug

### Kontribusi
1. Fork repository
2. Buat branch baru: `git checkout -b feature/fitur-baru`
3. Commit changes: `git commit -m 'Add fitur baru'`
4. Push ke branch: `git push origin feature/fitur-baru`
5. Buat Pull Request

## 📄 License

MIT License - Bebas digunakan untuk keperluan komersial maupun non-komersial

## 👨‍💻 Author

**Admin:** @selvimyr128

Dibuat dengan ❤️ untuk komuniti MYR128

---

**Last Updated:** January 2024  
**Version:** 1.0.0 (Stable)

Jika ada pertanyaan atau butuh bantuan, hubungi admin via Telegram! 🚀
