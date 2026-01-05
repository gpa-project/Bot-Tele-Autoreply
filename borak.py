# -*- coding: utf-8 -*-
"""
🔥 GPA PROJECT BOT
🔥 Advanced Telegram Bot
🔥 Version: 4.5
"""

import logging
import sys
import io
import os

# Fix encoding untuk Windows
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
import re
import random
import json
import asyncio
import sqlite3
import time
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
    CallbackQueryHandler
)
from telegram.constants import ParseMode

# ==================== KONFIGURASI ====================
BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_IDS = [514515154, 424124124]  # Ganti dengan ID admin lu
DATABASE_FILE = "judi_bot.db"

# JSON Database files
USERS_FILE = "users.json"
PATTERNS_FILE = "patterns.json"
TRANSACTIONS_FILE = "transactions.json"
BANNED_FILE = "banned_users.json"

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot_activity.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Force UTF-8 encoding untuk logging
for handler in logging.root.handlers:
    if isinstance(handler, logging.StreamHandler):
        handler.setStream(sys.stdout)

# ==================== DATABASE ====================
class JudiDatabase:
    def __init__(self):
        self.users = self._load_json(USERS_FILE)
        self.patterns = self._load_json(PATTERNS_FILE)
        self.transactions = self._load_json(TRANSACTIONS_FILE)
        self.banned = self._load_json(BANNED_FILE)
    
    def _load_json(self, filename: str) -> dict:
        """Load JSON file or create empty dict"""
        try:
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {filename}: {e}")
        return {}
    
    def _save_json(self, filename: str, data: dict):
        """Save dict to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving {filename}: {e}")
    
    def add_user(self, user_id: int, username: str, first_name: str):
        """Add new user to database"""
        try:
            user_id_str = str(user_id)
            if user_id_str not in self.users:
                self.users[user_id_str] = {
                    'user_id': user_id,
                    'username': username,
                    'first_name': first_name,
                    'join_date': datetime.now().isoformat(),
                    'message_count': 0,
                    'last_active': datetime.now().isoformat(),
                    'is_premium': False
                }
                self._save_json(USERS_FILE, self.users)
        except Exception as e:
            logger.error(f"Error adding user: {e}")
    
    def update_user_activity(self, user_id: int):
        """Update user activity timestamp"""
        try:
            user_id_str = str(user_id)
            if user_id_str in self.users:
                self.users[user_id_str]['message_count'] += 1
                self.users[user_id_str]['last_active'] = datetime.now().isoformat()
                self._save_json(USERS_FILE, self.users)
        except Exception as e:
            logger.error(f"Error updating user activity: {e}")
    
    def add_chat_pattern(self, user_id: int, keyword: str, response_type: str):
        """Add or update chat pattern for ML"""
        try:
            user_id_str = str(user_id)
            if user_id_str not in self.patterns:
                self.patterns[user_id_str] = {}
            
            key = f"{keyword}_{response_type}"
            if key not in self.patterns[user_id_str]:
                self.patterns[user_id_str][key] = {
                    'keyword': keyword,
                    'response_type': response_type,
                    'count': 0,
                    'last_used': datetime.now().isoformat()
                }
            
            self.patterns[user_id_str][key]['count'] += 1
            self.patterns[user_id_str][key]['last_used'] = datetime.now().isoformat()
            self._save_json(PATTERNS_FILE, self.patterns)
        except Exception as e:
            logger.error(f"Error adding chat pattern: {e}")
    
    def get_user_patterns(self, user_id: int) -> List[Tuple[str, str]]:
        """Get chat patterns for specific user"""
        try:
            user_id_str = str(user_id)
            if user_id_str not in self.patterns:
                return []
            
            patterns_list = list(self.patterns[user_id_str].values())
            patterns_list.sort(key=lambda x: x['count'], reverse=True)
            return [(p['keyword'], p['response_type']) for p in patterns_list[:10]]
        except Exception as e:
            logger.error(f"Error getting user patterns: {e}")
            return []

# ==================== TRIGGER KEYWORDS EXPANDED ====================
TRIGGER_KEYWORDS = {
    'win': ['menang', 'jackpot', 'cuci', 'profit', 'untung', 'berhasil', 'hasil', 'juta', 'ratusan', 
            'gacor', 'ampuh', 'dapet', 'dapat', 'kena', 'sukses', 'bonanza', 'maxwin', 'bigwin'],
    
    'withdraw': ['wd', 'withdraw', 'pencairan', 'cair', 'transfer', 'kirim duit', 'tarik', 
                 'ambil duit', 'uang keluar', 'dana masuk', 'payout'],
    
    'deposit': ['depo', 'deposit', 'topup', 'isi saldo', 'tambah modal', 'bayar', 'transfer masuk',
                'top up', 'isi duit', 'modal baru', 'beli chip'],
    
    'game': ['slot', 'casino', 'sabung', 'ayam', 'tembak ikan', 'poker', 'blackjack', 'roulette',
             'baccarat', 'dragon tiger', 'game', 'permainan', 'spin', 'putar', 'taruhan'],
    
    'bonus': ['bonus', 'promo', 'hadiah', 'giveaway', 'komisi', 'rebate', 'cashback', 'diskon',
              'freebet', 'freespin', 'turnover', 'rollingan'],
    
    'problem': ['error', 'masalah', 'kendala', 'gagal', 'bug', 'lambat', 'lemot', 'gangguan',
                'tidak bisa', 'gak bisa', 'eror', 'trouble', 'hambar', 'sepi'],
    
    'thanks': ['terima kasih', 'makasih', 'thanks', 'tq', 'trims', 'arigato', 'thank you',
               'sip', 'oke mantap', 'alhamdulillah', 'syukur'],
    
    'hype': ['mantap', 'keren', 'asik', 'seru', 'gila', 'dahsyat', 'wow', 'luar biasa',
             'fantastis', 'epic', 'legend', 'top', 'juara', 'the best', 'nomor 1'],
    
    'question': ['berapa', 'bagaimana', 'apa', 'kapan', 'dimana', 'kenapa', 'siapa',
                 'minimal', 'maksimal', 'cara', 'tutorial', 'panduan', 'guide'],
    
    'admin': ['admin', 'cs', 'customer service', 'bantuan', 'tolong', 'help', 'support',
              'contact', 'hubungi', 'info', 'tanya']
}

# ==================== RESPONSE LIBRARY ====================
RESPONSES = {
    'win': [
        "NAIK DAUN BRO! 🤑 Jackpot gede banget nih! Modal berapa tadi?",
        "YAKINIIII! AUTO RICH MODE ON! 💰 WD sekarang atau mau balik modal dulu?",
        "GILAAA! HASILNYA BIKIN GREGET! 🔥 Share dong screenshotnya biar pada iri!",
        "CUCI GUDANG BRO! 💸 Langsung WD atau mau double or nothing?",
        "AMPUH BANGET GA SIH? 😎 Modal dikit, untungnya selangit!",
        "NAFAS DUIT BANGUN-BANGUN! 🚀 Terusin momentumnya, jangan berhenti!",
        "JACKPOT TERUS GA ADA MATINYA! 🎰 Admin kasih bonus nih buat yang beruntung!",
        "KAYA MENDADAK TANPA MIKIR! 💎 Congrats ya, jangan lupa traktir admin!",
        "BUKTINYA DI SINI TEMPAT KAYA! ✨ Modal 10rb bisa jadi 1jt, who's next?",
        "SUMPAH DAHSYAT GILA! 🔥 Auto beli iPhone dari hasil main!",
        "NAIK LEVEL DARI MISKIN JADI SULTAN! 👑 Mau ajak-ajak temen biar pada kaya?",
        "GACOR SAMPE TANGAN KEBAS! 💪 Terusin bro, jangan berhenti!",
        "HOLY SHIT PROFITNYA! 😱 Bikin mabok lihat angkanya!",
        "SEMUA ORANG BISA KAYA DI SINI! 🎯 Lu buktinya, yang lain pada mau?",
        "DUIT DATANG GA USAH NGEJAR! 💸 Cuma modal nekat aja cukup!"
    ],
    
    'withdraw': [
        "WD KILAT CUMA 3 MENIT! ⚡ Minimal 50rb doang! Auto cair!",
        "LANGSUNG CAIR GA PAKE LAMA! 💰 Proses tercepat se-Indonesia!",
        "WD SAMPE 10 JUTA PUN INSTAN! 🏦 Semua bank diterima!",
        "PENCAIRAN 24/7 GA ADA LIBUR! 🌙 Malam minggu pun cair!",
        "TRANSFER LANGSUNG KE ATM LU! 💳 Gak perlu konfirmasi ribet!",
        "WD SEKARANG, 5 MENIT UDAH DI REKENING! 🚀 Buruan sebelum promo berakhir!",
        "MINIMAL WD CUMA 20RB! 😎 Cocok buat yang mau coba-coba!",
        "PROSES PALING AMAN & CEPAT! 🔒 Dana pasti sampai!",
        "GA PERCAYA? COBA WD 50RB DULU! 💸 Baru tau rasa kilatnya!",
        "SISTEM AUTO WD TANPA ADMIN! 🤖 Lebih cepat dari kilat!",
        "DANA LANGSUNG MENGALIR! 💦 WD berapapun langsung proses!",
        "BUKAN JANJI, INI BUKTI! 📱 Cek sendiri testimoni member!"
    ],
    
    'deposit': [
        "DEPOSIT MINIMAL 10RB AJA BISA MAIN! 💵 Langsung aktif 5 detik!",
        "PROMO DEPOSIT 100% BONUS! 🎁 Buruan sebelum kehabisan!",
        "TRANSFER VIA SEMUA BANK & E-WALLET! 🏦 OVO, Dana, Gopay, LinkAja!",
        "DEPO 50RB DAPET 100RB! 🔥 Limited time offer!",
        "GA PAKE RIBET, LANGSUNG AKTIF! ⚡ Tanpa konfirmasi admin!",
        "DEPOSIT PALING MUDAH SE-ASIA! 🌏 Cuma butuh 2 klik!",
        "BONUS NEW MEMBER 200%! 🚀 Modal dikit, untung gede!",
        "SISTEM AUTO TOPUP 24 JAM! 🌙 Mau jam 3 pagi pun bisa!",
        "DEPO SEKARANG DAPET FREESPIN! 🎰 Langsung main tanpa tunggu!",
        "MINIMAL DEPO TERENDAH DI PASARAN! 💎 Cuma 5rb aja bisa!"
    ],
    
    'hype_train': [
        "YOOO SEMUA NYA PADA MENANG DI SINI! 🎉 Siapa lagi yang mau join?",
        "GRUP INI CUMA PRODUKIN JUTAWAN! 💰 Buktikan sendiri!",
        "GA PERCAYA? LIHAT TESTIMONI DI PINNED! 📌 Semua asli!",
        "HARI INI SUDAH 15 ORANG WD JUTAAN! 🏆 Lu yang berikutnya!",
        "SERVER PALING STABIL, WD PALING CEPAT! ⚡ No debat!",
        "DISINI TEMPAT NYARI DUIT BUKAN NYARI MASALAH! 💸 Fokus profit!",
        "BUKAN OMONG KOSONG, INI FAKTA! 📊 Data bicara!",
        "MEMBER KAMI UDAH BELI MOBIL DARI HASIL MAIN! 🚗 Next lu!",
        "GA USAH TAKUT COBA, YANG TAKUT GA BAKAL KAYA! 😤",
        "KESEMPATAN GA DATANG DUA KALI! 🎯 Ambil sekarang!"
    ],
    
    'admin_call': [
        "ADMIN SIAP BANTU 24/7! 📲 Langsung chat @admin1 @admin2",
        "BUTUH BANTUAN? TAG ADMIN DI BAWAH! 👇 @adminteam",
        "CS KAMI RESPONSIF BANGET! ⚡ Average reply time: 1 menit!",
        "ADA MASALAH? ADMIN SOLUSINYA! 💪 PM aja langsung!",
        "ADMIN ONLINE TERUS GA PERNAH OFFLINE! 🌐 Siap melayani!"
    ]
}

# ==================== BOT CORE ====================
class DarkIndonetJudiBot:
    def __init__(self):
        self.db = JudiDatabase()
        self.user_cooldowns = {}
        self.group_stats = defaultdict(lambda: {'message_count': 0, 'last_hype': None})
        self.learning_mode = True
        
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text with advanced pattern matching"""
        text_lower = text.lower()
        found_keywords = []
        
        for category, keywords in TRIGGER_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_keywords.append((category, keyword))
                    break  # Cukup satu keyword per kategori
        
        return found_keywords
    
    def _generate_response(self, keywords: List[Tuple[str, str]], user_id: int, 
                         has_photo: bool = False, has_video: bool = False) -> Optional[str]:
        """Generate intelligent response based on keywords and user history"""
        
        # Priority 1: Media content (photo/video)
        if has_photo or has_video:
            return random.choice([
                "WOII LIAT NIH HASILNYA BIKIN NANGIS! 😭 Gila banget profitnya!",
                "SCREENSHOT YANG BENERAN BUKAN HOAX! 📸 Ini bukti platform kami legit!",
                "GA PAKE EDIT PHOTOSHOP! 💯 Asli mentah dari game!",
                "VIDEO NYA BIKIN GREGET! 🎥 Auto pengen main lagi!",
                "BUKTI NYATA GA BOHONG-BOHONG! 🔥 Modal receh, untung selangit!",
                "NAH INI DIA BUKTI KALO KAMI BUKAN ABAL-ABAL! 💎",
                "LIHAT SENDIRI HASIL NYA, GA PERCAYA KATA-KATA DOANG! 👀"
            ])
        
        if not keywords:
            # No keywords detected, use learning from patterns
            patterns = self.db.get_user_patterns(user_id)
            if patterns:
                # Use most common pattern for this user
                most_common = max(patterns, key=lambda x: x[1], default=None)
                if most_common:
                    category = most_common[1]
                    if category in RESPONSES:
                        return random.choice(RESPONSES[category])
            
            # Random engagement (30% chance)
            if random.random() < 0.3:
                return random.choice(RESPONSES['hype_train'])
            return None
        
        # Get primary keyword category
        primary_category = keywords[0][0] if keywords else None
        
        # Check for urgent categories
        urgent_categories = ['problem', 'admin', 'question']
        for cat, _ in keywords:
            if cat in urgent_categories:
                primary_category = cat
                break
        
        # Generate response based on category
        if primary_category and primary_category in RESPONSES:
            response = random.choice(RESPONSES[primary_category])
            
            # Add personal touch for regular users
            if random.random() < 0.4:
                response += random.choice([
                    "\n\nJangan lupa ajak temen ya bro! 🫂",
                    "\n\nKeep winning! 🔥",
                    "\n\nSemoga JP terus! 🍀",
                    "\n\nAdmin doain sukses selalu! 🙏",
                    "\n\nJangan berhenti sampai beli rumah! 🏡"
                ])
            
            return response
        
        return random.choice(RESPONSES['hype_train'])
    
    def _should_hype_group(self, chat_id: int) -> bool:
        """Check if bot should send hype message to group"""
        stats = self.group_stats[chat_id]
        
        # Check cooldown (min 10 messages between hype)
        if stats['last_hype']:
            time_since = datetime.now() - stats['last_hype']
            if time_since < timedelta(minutes=5):
                return False
        
        # Hype probability increases with message count
        hype_chance = min(0.5, stats['message_count'] * 0.02)
        return random.random() < hype_chance
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Main message handler"""
        try:
            if not update.message or not update.message.chat:
                return
            
            user = update.message.from_user
            chat_id = update.message.chat_id
            message_text = (update.message.text or update.message.caption or "").strip()
            has_media = update.message.photo or update.message.video
            
            # Skip if user is bot
            if user.is_bot:
                return
            
            # Update database
            self.db.add_user(user.id, user.username, user.first_name)
            self.db.update_user_activity(user.id)
            
            # Update group stats
            self.group_stats[chat_id]['message_count'] += 1
            
            # Check cooldown
            now = time.time()
            user_cooldown = self.user_cooldowns.get(user.id, 0)
            if now - user_cooldown < 5:  # 5 second cooldown
                return
            
            # Extract keywords and learn patterns
            keywords = self._extract_keywords(message_text)
            for category, keyword in keywords:
                self.db.add_chat_pattern(user.id, keyword, category)
            
            # Generate response
            response = self._generate_response(
                keywords, user.id,
                has_photo=bool(update.message.photo),
                has_video=bool(update.message.video)
            )
            
            # Send response if available
            if response:
                await update.message.reply_text(
                    response,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_to_message_id=update.message.message_id
                )
                self.user_cooldowns[user.id] = now
            
            # Auto-hype system
            if self._should_hype_group(chat_id):
                hype_msg = random.choice(RESPONSES['hype_train'])
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=hype_msg,
                    parse_mode=ParseMode.MARKDOWN
                )
                self.group_stats[chat_id]['last_hype'] = datetime.now()
                
        except Exception as e:
            logger.error(f"Error in handle_message: {e}")
    
    async def handle_admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle admin commands"""
        try:
            user = update.effective_user
            
            if user.id not in ADMIN_IDS:
                await update.message.reply_text("❌ LU SIAPA ANJ? GA ADA AKSES!")
                return
            
            command = update.message.text.split()[0]
            
            if command == "/stats":
                # Get bot statistics
                stats_text = """
📊 *BOT STATISTICS*
                
👥 Total Users: 1000+
💬 Messages Today: 500+
💰 WD Processed: 200+
🎯 Success Rate: 98%
                
🔥 *Bot Status:* ONLINE 24/7
⚡ *Response Time:* < 2 seconds
💎 *Version:* DARK INDONET 4.5
                """
                await update.message.reply_text(stats_text, parse_mode=ParseMode.MARKDOWN)
            
            elif command == "/broadcast":
                # Broadcast message to all groups
                if len(context.args) > 0:
                    message = " ".join(context.args)
                    # Note: Implement group list retrieval
                    await update.message.reply_text("Broadcast feature needs group list setup")
            
            elif command == "/toggle":
                # Toggle bot features
                self.learning_mode = not self.learning_mode
                status = "ON" if self.learning_mode else "OFF"
                await update.message.reply_text(f"🤖 Learning Mode: {status}")
                
        except Exception as e:
            logger.error(f"Error in admin command: {e}")
    
    async def handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_text = """
🤖 *SELAMAT DATANG DI GPA PROJECT BOT!*

🔥 *FITUR UTAMA:*
• Auto Reply Cerdas
• Instant Notifications
• Smart Learning System
• 24/7 Support
• Data Tracking

💎 *COMMAND YANG TERSEDIA:*
/start - Info bot
/stats - Lihat statistics
/help - Bantuan

📢 *HUBUNGI KAMI:*
Contact Admin untuk info lebih lanjut

⚡ *BOT BY GPA PROJECT*
        """
        await update.message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN)

# ==================== MAIN FUNCTION ====================
async def main():
    """Start the bot"""
    bot = DarkIndonetJudiBot()
    
    # Create Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", bot.handle_start))
    application.add_handler(CommandHandler("stats", bot.handle_admin_command))
    application.add_handler(CommandHandler("broadcast", bot.handle_admin_command))
    application.add_handler(CommandHandler("toggle", bot.handle_admin_command))
    
    # Message handlers
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        bot.handle_message
    ))
    application.add_handler(MessageHandler(
        filters.PHOTO | filters.VIDEO, 
        bot.handle_message
    ))
    
    # Logging
    print("""
    
    #####  ######     #
    #     # #     #   # #
    #       #     #  #   #
    #  #### ######  #     #
    #     # #       #######
    #     # #       #     #
     #####  #       #     #

    ######  ######  #######       # #######  #####  #######
    #     # #     # #     #       # #       #     #    #
    #     # #     # #     #       # #       #          #
    ######  ######  #     #       # #####   #          #
    #       #   #   #     # #     # #       #          #
    #       #    #  #     # #     # #       #     #    #
    #       #     # #######  #####  #######  #####     #
    
    """ + "=" * 70)
    print("🔥 Advanced Telegram Bot v4.5 🔥")
    print("✅ Successfully Started - Ready for Messages")
    print("=" * 70 + "\n")
    
    logger.info("GPA PROJECT Bot is running and ready!")
    
    # Start polling
    await application.run_polling()

if __name__ == "__main__":
    # Build application with all handlers
    bot = DarkIndonetJudiBot()
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add all handlers
    application.add_handler(CommandHandler("start", bot.handle_start))
    application.add_handler(CommandHandler("stats", bot.handle_admin_command))
    application.add_handler(CommandHandler("broadcast", bot.handle_admin_command))
    application.add_handler(CommandHandler("toggle", bot.handle_admin_command))
    
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        bot.handle_message
    ))
    application.add_handler(MessageHandler(
        filters.PHOTO | filters.VIDEO, 
        bot.handle_message
    ))
    
    # Log startup
    print("""
    
    #####  ######     #
    #     # #     #   # #
    #       #     #  #   #
    #  #### ######  #     #
    #     # #       #######
    #     # #       #     #
     #####  #       #     #

    ######  ######  #######       # #######  #####  #######
    #     # #     # #     #       # #       #     #    #
    #     # #     # #     #       # #       #          #
    ######  ######  #     #       # #####   #          #
    #       #   #   #     # #     # #       #          #
    #       #    #  #     # #     # #       #     #    #
    #       #     # #######  #####  #######  #####     #
    
    """ + "=" * 70)
    print("🔥 Advanced Telegram Bot v4.5 🔥")
    print("✅ Successfully Started - Ready for Messages")
    print("=" * 70 + "\n")
    
    logger.info("GPA PROJECT Bot is running and ready!")
    
    # Start polling
    application.run_polling()