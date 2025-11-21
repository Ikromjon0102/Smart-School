from django.core.management.base import BaseCommand
from django.conf import settings
import telebot
from core.models import Parent

# Bot Tokeningizni shu yerga yozing
BOT_TOKEN = '6434563118:AAEuod1NLF4LBj2fBpj8EZ0imrDusY77bxc'

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Assalomu alaykum! Farzandingiz davomatini kuzatish uchun maktab tomonidan berilgan 6 xonali kodni yuboring.")

@bot.message_handler(func=lambda message: True)
def register_parent(message):
    code = message.text.strip()
    chat_id = message.chat.id

    # 1. Kodni tekshiramiz (faqat raqam bo'lishi kerak)
    if not code.isdigit() or len(code) != 6:
        bot.reply_to(message, "Iltimos, to'g'ri 6 xonali kod kiriting.")
        return

    try:
        # 2. Bazadan ota-onani qidiramiz
        parent = Parent.objects.get(connect_code=code)
        
        # 3. Telegram ID ni saqlaymiz
        parent.telegram_id = str(chat_id)
        parent.save()
        
        bot.reply_to(message, f"✅ Muvaffaqiyatli ulandiz! Hurmatli {parent.full_name}, endi farzandingiz maktabga kirganda va chiqqanda sizga xabar keladi.")
        
    except Parent.DoesNotExist:
        bot.reply_to(message, "❌ Bunday kod topilmadi. Iltimos, tekshirib qaytadan yuboring.")
    except Exception as e:
        bot.reply_to(message, f"Xatolik yuz berdi: {e}")

class Command(BaseCommand):
    help = 'Telegram botni ishga tushirish'

    def handle(self, *args, **kwargs):
        print("Bot ishga tushdi...")
        bot.infinity_polling()