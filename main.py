import asyncio
import logging
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration - YOUR CHANNEL ID
CHANNEL_ID = "-1001773956938"  # Channel ID with -100 prefix

# All available reactions
ALL_REACTIONS = ["👍", "🔥", "👏", "❤️", "👌", "🥰"]

# Fixed reaction bots (6 bots)
FIXED_REACTIONS_BOTS = [
    {"token": "8754553822:AAEkT9O_ye69ijYnM5CXvX5i056MaDNwSYs", "reaction": "👍", "name": "Bot1_ThumbsUp", "is_main": True},
    {"token": "8767668197:AAHLPH0MVGP-OY6Vh6F8e2BaLOLzfDy4XCc", "reaction": "🔥", "name": "Bot2_Fire", "is_main": False},
    {"token": "8658902552:AAEVtRljdUjggFCACXHkz3cH-X5MfPw2Pps", "reaction": "👏", "name": "Bot3_Clap", "is_main": False},
    {"token": "8752871467:AAEnOPh4uimaED_CqD8JdjHA-1z8kzAdAZ0", "reaction": "❤️", "name": "Bot4_Heart", "is_main": False},
    {"token": "8188094438:AAECW-FxtXCHrtk46rDRKXirn_UsZyqvpnA", "reaction": "👌", "name": "Bot5_Star", "is_main": False},
    {"token": "7986344876:AAGD1PQ3-xvCIiwQ8xGXNiIClI9aJT-bU5A", "reaction": "🥰", "name": "Bot6_HeartEyes", "is_main": False},
]

# Random reaction bots (19 bots)
RANDOM_REACTIONS_BOTS = [
    {"token": "8778971483:AAE01jObWcKrSaBPi5T9srXHIHQWoByZJgo", "name": "Bot7_Random"},
    {"token": "8234078460:AAHt8iDKktYz7lMLiPgAEcwTybiimByhomc", "name": "Bot8_Random"},
    {"token": "8554749443:AAECb6VqWlJUMZMSkoThJxSIBHAegJqCXMU", "name": "Bot9_Random"},
    {"token": "8799284589:AAGlcjn4j2VoYEn8jbPI9d4lqh9fM0_YgAs", "name": "Bot10_Random"},
    {"token": "8713274621:AAHQsoe_sZ07bt6kmIuvIov_xvYZ8m5B4AQ", "name": "Bot11_Random"},
    {"token": "8777567272:AAFeDcl8VTiqoLPUgQqaZJ6lp6NI-6mqri4", "name": "Bot12_Random"},
    {"token": "8718832732:AAGPWmzzcMKCyBPBAKtG7vVMSZb5afvFX2s", "name": "Bot13_Random"},
    {"token": "8557604693:AAGP35Z3rywd0PQ7l9Ty3pL2GMr5byJN3Hc", "name": "Bot14_Random"},
    {"token": "8590210425:AAH8Wcs2hlBNSKb2Asvmb470S23uxDoYWYs", "name": "Bot15_Random"},
    {"token": "8775006673:AAHxtGjpLM-z0oouFxVw48JSub5DbaK5oMw", "name": "Bot16_Random"},
    {"token": "8731436269:AAHhE54WqEGQweQo9ceC676YrqOm5MOejYM", "name": "Bot17_Random"},
    {"token": "8612901775:AAHkh9Ax8UoaoO_woNTWSiZVuHXwS8NmDaM", "name": "Bot18_Random"},
    {"token": "8615150643:AAFmf7tQ2E1YZnAE3U10YupjyAXevEqunxk", "name": "Bot19_Random"},
    {"token": "8587270426:AAGXuB8ynRJmC8W8J80Q6rWJCF2HED38KDw", "name": "Bot20_Random"},
    {"token": "8769644130:AAHKhKFZXqQBNTYfDj_SJ25AlQCFtxB8l1w", "name": "Bot21_Random"},
    {"token": "8701151951:AAEpLOUYE2BmVawfIVWpNipkRVsy_9Vpl7c", "name": "Bot22_Random"},
    {"token": "8690506013:AAH1FzHxCUG19M7OgvrRk_X2JKw6wWZAOZ0", "name": "Bot23_Random"},
    {"token": "8741635411:AAGBzP6BVdnJGLHhgERmxxKgPyFbaPGPXD4", "name": "Bot24_Random"},
    {"token": "8685991753:AAHzxXwZrNcW1v6dbQEASEI4s4DiS4roUzw", "name": "Bot25_Random"},
]

# Global variable to track bot status
bot_status = {}

class ReactionBot:
    def __init__(self, token: str, bot_name: str, channel_id: str, is_fixed: bool = False, reaction: str = None, is_main: bool = False):
        self.token = token
        self.bot_name = bot_name
        self.channel_id = channel_id
        self.is_fixed = is_fixed
        self.reaction = reaction
        self.is_main = is_main
        self.application = Application.builder().token(token).build()
        self.processed_messages = set()
        self.is_running = False
        self.last_error = None
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command - Show status of all bots"""
        if not self.is_main:
            return
            
        status_text = "🤖 *REACTION BOT STATUS REPORT*\n\n"
        status_text += f"📢 *Channel:* {self.channel_id}\n"
        status_text += f"🎭 *Reactions:* {', '.join(ALL_REACTIONS)}\n\n"
        
        status_text += "*FIXED BOTS (6):*\n"
        for bot in FIXED_REACTIONS_BOTS:
            bot_name = bot["name"]
            reaction = bot["reaction"]
            status = bot_status.get(bot_name, {}).get("status", "Unknown")
            status_emoji = "✅" if status == "Running" else "❌"
            status_text += f"{status_emoji} *{bot_name}* - {reaction} - {status}\n"
        
        status_text += "\n*RANDOM BOTS (19):*\n"
        for bot in RANDOM_REACTIONS_BOTS:
            bot_name = bot["name"]
            status = bot_status.get(bot_name, {}).get("status", "Unknown")
            status_emoji = "✅" if status == "Running" else "❌"
            status_text += f"{status_emoji} *{bot_name}* - {status}\n"
        
        status_text += f"\n📊 *TOTAL BOTS:* {len(FIXED_REACTIONS_BOTS) + len(RANDOM_REACTIONS_BOTS)}\n"
        running = sum(1 for s in bot_status.values() if s.get("status") == "Running")
        status_text += f"✅ *Running:* {running}\n"
        status_text += f"❌ *Failed:* {len(bot_status) - running}\n\n"
        
        status_text += "*Commands:*\n"
        status_text += "/start - Show this status\n"
        status_text += "/status - Detailed status\n"
        
        await update.message.reply_text(status_text, parse_mode='Markdown')
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command - Show detailed status"""
        if not self.is_main:
            return
            
        status_text = "🔍 *DETAILED STATUS*\n\n"
        
        status_text += "*Fixed Bots:*\n"
        for bot in FIXED_REACTIONS_BOTS:
            bot_name = bot["name"]
            data = bot_status.get(bot_name, {})
            status = data.get("status", "Unknown")
            last_error = data.get("last_error", "None")
            messages = data.get("messages_processed", 0)
            reactions = data.get("reactions_added", 0)
            
            if status == "Running":
                status_text += f"✅ *{bot_name}* - {status}\n"
                status_text += f"   📨 Messages: {messages} | 🎭 Reactions: {reactions}\n"
            else:
                status_text += f"❌ *{bot_name}* - {status}\n"
                if last_error != "None":
                    status_text += f"   ⚠️ Error: {last_error[:50]}\n"
        
        status_text += "\n*Random Bots:*\n"
        for bot in RANDOM_REACTIONS_BOTS:
            bot_name = bot["name"]
            data = bot_status.get(bot_name, {})
            status = data.get("status", "Unknown")
            last_error = data.get("last_error", "None")
            messages = data.get("messages_processed", 0)
            reactions = data.get("reactions_added", 0)
            
            if status == "Running":
                status_text += f"✅ *{bot_name}* - {status}\n"
                status_text += f"   📨 Messages: {messages} | 🎭 Reactions: {reactions}\n"
            else:
                status_text += f"❌ *{bot_name}* - {status}\n"
                if last_error != "None":
                    status_text += f"   ⚠️ Error: {last_error[:50]}\n"
        
        await update.message.reply_text(status_text, parse_mode='Markdown')
    
    async def handle_channel_post(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle new channel posts"""
        try:
            # Skip if it's not a channel post
            if not update.channel_post:
                return
                
            # Check if message is from target channel
            if str(update.channel_post.chat_id) != self.channel_id:
                return
            
            message = update.channel_post
            
            # Avoid duplicate processing
            if message.message_id in self.processed_messages:
                return
            
            self.processed_messages.add(message.message_id)
            
            # Update status
            bot_status[self.bot_name] = bot_status.get(self.bot_name, {})
            bot_status[self.bot_name]["messages_processed"] = bot_status[self.bot_name].get("messages_processed", 0) + 1
            
            # Determine which reaction to add
            if self.is_fixed:
                reaction = self.reaction
                logger.info(f"{self.bot_name} adding fixed reaction: {reaction}")
            else:
                reaction = random.choice(ALL_REACTIONS)
                logger.info(f"{self.bot_name} adding random reaction: {reaction}")
            
            # Add random delay (1-3 seconds)
            await asyncio.sleep(random.uniform(1.0, 3.0))
            
            # Add the reaction
            await context.bot.set_message_reaction(
                chat_id=message.chat_id,
                message_id=message.message_id,
                reaction=[reaction]
            )
            
            # Update stats
            bot_status[self.bot_name]["reactions_added"] = bot_status[self.bot_name].get("reactions_added", 0) + 1
            logger.info(f"✅ {self.bot_name} added {reaction} to message {message.message_id}")
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ {self.bot_name} error: {error_msg}")
            bot_status[self.bot_name]["last_error"] = error_msg
    
    async def setup(self):
        """Setup bot handlers"""
        # Only add commands for main bot
        if self.is_main:
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Add channel post handler
        try:
            channel_id_int = int(self.channel_id)
            channel_filter = filters.Chat(chat_id=channel_id_int) & filters.ChatType.CHANNEL
        except ValueError:
            channel_filter = filters.Chat(chat_id=self.channel_id) & filters.ChatType.CHANNEL
        
        self.application.add_handler(MessageHandler(channel_filter, self.handle_channel_post))
        self.application.add_error_handler(self.error_handler)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        logger.error(f"{self.bot_name} - Error: {context.error}")
        bot_status[self.bot_name]["last_error"] = str(context.error)
    
    async def run(self):
        """Run the bot"""
        try:
            await self.setup()
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            self.is_running = True
            bot_status[self.bot_name] = {
                "status": "Running",
                "last_error": "None",
                "messages_processed": 0,
                "reactions_added": 0
            }
            
            if self.is_fixed:
                logger.info(f"✅ {self.bot_name} started - Fixed reaction: {self.reaction}")
            else:
                logger.info(f"✅ {self.bot_name} started - Random bot")
                
        except Exception as e:
            self.is_running = False
            bot_status[self.bot_name] = {
                "status": "Failed",
                "last_error": str(e),
                "messages_processed": 0,
                "reactions_added": 0
            }
            logger.error(f"❌ Failed to start {self.bot_name}: {e}")

async def run_all_bots():
    """Run all bots concurrently"""
    bots = []
    
    print("=" * 70)
    print("🤖 Telegram Multi-Bot Reaction System")
    print("=" * 70)
    print(f"📢 Target Channel: {CHANNEL_ID}")
    print(f"🎭 Available Reactions: {', '.join(ALL_REACTIONS)}")
    print(f"📊 Fixed Bots: 6 | Random Bots: 19 | Total: 25")
    print("=" * 70)
    print("\n🚀 Starting bots...\n")
    
    # Start fixed reaction bots
    print("📌 Fixed Reaction Bots:")
    for bot_config in FIXED_REACTIONS_BOTS:
        bot = ReactionBot(
            token=bot_config["token"],
            bot_name=bot_config["name"],
            channel_id=CHANNEL_ID,
            is_fixed=True,
            reaction=bot_config["reaction"],
            is_main=bot_config.get("is_main", False)
        )
        bots.append(bot)
        asyncio.create_task(bot.run())
        await asyncio.sleep(1.5)
    
    # Start random reaction bots
    print("\n🎲 Random Reaction Bots:")
    for bot_config in RANDOM_REACTIONS_BOTS:
        bot = ReactionBot(
            token=bot_config["token"],
            bot_name=bot_config["name"],
            channel_id=CHANNEL_ID,
            is_fixed=False,
            is_main=False
        )
        bots.append(bot)
        asyncio.create_task(bot.run())
        await asyncio.sleep(1.5)
    
    fixed_count = len(FIXED_REACTIONS_BOTS)
    random_count = len(RANDOM_REACTIONS_BOTS)
    total = fixed_count + random_count
    
    print("\n" + "=" * 70)
    print(f"✅ SUCCESS! {total} bots are now running!")
    print(f"📊 Fixed bots: {fixed_count} (adds specific reactions)")
    print(f"🎲 Random bots: {random_count} (adds random reactions)")
    print(f"🎭 Total reactions per post: {total}")
    print("=" * 70)
    print("\n💡 Bot is monitoring your channel...")
    print("   Post a message to see all 25 reactions appear!")
    print("   Send /start to Bot1 to check status")
    print("\n   Press Ctrl+C to stop\n")
    
    # Keep running
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down all bots...")
        for bot in bots:
            try:
                await bot.application.updater.stop()
                await bot.application.stop()
                await bot.application.shutdown()
            except:
                pass
        print("✅ All 25 bots stopped successfully!")

if __name__ == "__main__":
    try:
        asyncio.run(run_all_bots())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")