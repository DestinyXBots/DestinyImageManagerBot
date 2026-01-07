"""
Destiny Image Manager Bot

A powerful Telegram bot for uploading photos and documents to cloud storage,
and creating instant-view posts on Graph.org.

Features:
- Upload photos and documents to ImgBB (permanent) or Envs.sh (temporary)
- Multiple ImgBB API key rotation to avoid rate limits
- Create beautiful Graph.org instant-view posts from text messages
- Support for all file types (PDF, ZIP, APK, etc.)

Created by: @DestinyXBots
Telegram: https://t.me/DestinyXBots

Classes:
- Bot: A subclass of Pyrogram's Client, representing the Telegram bot.

Functions:
- start_handlers: Handles the /start command to provide a welcome message.
- photo_handler: Handles incoming photo messages and uploads them.
- document_handler: Handles incoming document/file messages and uploads them.
- text_handler: Handles incoming text messages and creates Graph.org posts.

Patterns:
- EMOJI_PATTERN: Regular expression to match <emoji> tags in the text.
- TITLE_PATTERN: Regular expression to match title lines in the text.

Usage:
1. Send /start to see usage instructions.
2. Send a photo or document to upload it to ImgBB/Envs.sh.
3. Send text in the format:
        Title: {title}
        {content}
    to create a Graph.org post.
"""

import logging
import logging.config

# Get logging configurations
logging.config.fileConfig("logging.conf")
logging.getLogger().setLevel(logging.INFO)
logging.getLogger("pyrogram").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

import os
import re
import time

import requests
from telegraph import Telegraph
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

from config import Config
from utils import progress

try:
    import uvloop  # https://docs.pyrogram.org/topics/speedups#uvloop

    uvloop.install()
except ImportError:
    pass


class Bot(Client):  # pylint: disable=too-many-ancestors
    """Telegram bot client for uploading photos and creating posts on Telegra.ph."""

    def __init__(self):
        """Initializes the bot with the provided configuration."""
        super().__init__(
            "telegraph",
            bot_token=Config.BOT_TOKEN,
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
        )

    async def start(self):
        """Starts the bot and prints the bot username."""
        Config.validate()
        await super().start()
        logger.info("Bot started successfully at @%s", self.me.username)
        logger.debug("Full bot info: %s", self.me)

    async def stop(self, *args, **kwargs):
        """Stops the bot and prints a stop message."""
        await super().stop(*args, **kwargs)
        logger.info("Bot session stopped gracefully.")


bot = Bot()
EMOJI_PATTERN = re.compile(r'<emoji id="\d+">')
TITLE_PATTERN = re.compile(r"title:? (.*)", re.IGNORECASE)

# Global counter for API key rotation
_api_key_index = 0


def get_next_api_key():
    """Get the next API key using round-robin rotation."""
    global _api_key_index
    if not Config.IMGBB_API_KEYS:
        return None
    
    key = Config.IMGBB_API_KEYS[_api_key_index]
    _api_key_index = (_api_key_index + 1) % len(Config.IMGBB_API_KEYS)
    return key


@bot.on_message(filters.command("start") & filters.incoming & filters.private)
async def start_handlers(_: Bot, message: Message) -> None:
    """Handles the /start command to provide a welcome message to the user."""
    logger.debug("Received /start command from user %s", message.from_user.first_name)
    
    # Upload banner image to ImgBB and replace URL
    banner_url = "https://i.ibb.co/23WwXfcg/destiny-bot-banner-1767778783703.jpg"
    
    caption = (
        f"👋 **Hello {message.from_user.mention}!**\n\n"
        "✨ **Welcome to Destiny Image Manager!** ✨\n\n"
        "🚀 **Features:**\n"
        "📸 Upload Photos → Permanent ImgBB links\n"
        "📁 Upload Documents → Any file type\n"
        "📝 Create Posts → Beautiful Graph.org articles\n"
        "🔄 Smart Rotation → Multiple API keys\n\n"
        "📌 **Quick Start:**\n"
        "1️⃣ Send photo → Get link\n"
        "2️⃣ Send file → Get download\n"
        "3️⃣ Send text → Get post\n\n"
        "📝 **Post Format:**\n"
        "```\nTitle: Your Title\nYour content here...\n```\n\n"
        "☁️ **Providers:**\n"
        "✅ ImgBB - Permanent\n"
        "🌟 Send anything to start! 🚀"
    )
    
    await message.reply_photo(
        photo=banner_url,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "📌 Updates & Support", url="https://t.me/DestinyXBots"
                    ),
                ],
            ]
        ),
        quote=True,
    )


def upload_file(file_path):
    """
    Uploads file to ImgBB (if API keys are set) with rotation support.
    Falls back to envs.sh if ImgBB fails or API keys missing.
    """
    logger.debug("Attempting to upload file: %s", file_path)

    # 1. Try ImgBB with rotation (if keys exist)
    if Config.IMGBB_API_KEYS:
        # Try each available API key
        keys_to_try = len(Config.IMGBB_API_KEYS)
        
        for attempt in range(keys_to_try):
            imgbb_key = get_next_api_key()
            logger.debug("Trying ImgBB upload with API key #%d...", attempt + 1)
            
            try:
                with open(file_path, "rb") as f:
                    files = {"image": f}
                    response = requests.post(
                        "https://api.imgbb.com/1/upload",
                        params={"key": imgbb_key},
                        files=files,
                        timeout=15,
                    )

                if response.ok:
                    data = response.json()["data"]
                    logger.info("File uploaded to ImgBB successfully with key #%d", attempt + 1)
                    return {
                        "provider": "imgbb",
                        "url": data["url"],
                        "delete_url": data.get("delete_url"),
                    }
                else:
                    logger.warning("ImgBB upload failed with key #%d: %s", attempt + 1, response.text)

            except Exception as e:
                logger.error("Error uploading to ImgBB with key #%d: %s", attempt + 1, e, exc_info=True)
        
        logger.warning("All %d ImgBB API key(s) failed. Falling back to envs.sh", keys_to_try)

    # 2. Fallback: use envs.sh
    logger.debug("Falling back to envs.sh upload...")
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post("https://envs.sh", files=files, timeout=15)

        if response.ok:
            url = response.text.strip()
            logger.info("File uploaded to envs.sh: %s", url)
            return {"provider": "envs.sh", "url": url}
        else:
            logger.error("envs.sh upload failed: %s", response.text)

    except Exception as e:
        logger.critical("All upload methods failed: %s", e, exc_info=True)


@bot.on_message(filters.photo & filters.incoming & filters.private)
async def photo_handler(_: Bot, message: Message) -> None:
    """Handles incoming photo messages by uploading them to cloud providers."""

    try:
        logger.debug("Received photo from user_id=%s", message.from_user.id)
        msg = await message.reply_text("Processing....⏳", quote=True)

        location = f"./{message.from_user.id}{time.time()}/"
        start_time = time.time()
        logger.debug("Downloading photo to %s", location)

        file = await message.download(
            location, progress=progress, progress_args=(msg, start_time)
        )
        logger.info("Photo downloaded: %s", file)

        await msg.edit(
            "📥 **Download Complete!**\n\n"
            "☁️ Now uploading your file to the **cloud provider**..."
        )

        media_data = upload_file(file)
        if not media_data:
            logger.warning("Upload failed for file: %s", file)
            await msg.edit(
                "⚠️ Oops! We couldn’t upload your media file.\nPlease try again in a while."
            )
            return

        else:
            buttons = [[InlineKeyboardButton("🌐 View Image", url=media_data["url"])]]

            text = (
                f"[\u200B]({media_data['url']})✅ **Upload Successful!**\n\n"
                f"🖼️ [Click here to view the image]({media_data['url']})\n\n"
                f"📡 **Provider:** `{media_data['provider']}`\n\n"
                f"🔗 **Direct Link:** `{media_data['url']}`\n\n"
            )

            if media_data["provider"].lower() == "envs.sh":
                text += (
                    "\n⚠️ **Note:**\n\nFiles uploaded to **Envs.sh** may be automatically deleted "
                    "after **30 days**. This is **not** a permanent storage option.\n\n"
                )

            if media_data.get("delete_url"):
                buttons.append(
                    [
                        InlineKeyboardButton(
                            "🗑️ Delete Image", url=media_data["delete_url"]
                        )
                    ]
                )

            await msg.edit(
                text,
                reply_markup=InlineKeyboardMarkup(buttons),
                disable_web_page_preview=False,
            )

    except FileNotFoundError:
        pass
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error(e)
        await msg.edit(f"**Error:**\n{e}")
    finally:
        if os.path.exists(file):
            os.remove(file)
            os.rmdir(location)


@bot.on_message(filters.document & filters.incoming & filters.private)
async def document_handler(_: Bot, message: Message) -> None:
    """Handles incoming document messages by uploading them to cloud providers."""

    try:
        logger.debug("Received document from user_id=%s", message.from_user.id)
        msg = await message.reply_text("Processing....⏳", quote=True)

        # Get file info
        file_name = message.document.file_name
        file_size = message.document.file_size
        file_size_mb = file_size / (1024 * 1024)
        
        logger.info("Document: %s (%.2f MB)", file_name, file_size_mb)

        location = f"./{message.from_user.id}{time.time()}/"
        start_time = time.time()
        logger.debug("Downloading document to %s", location)

        file = await message.download(
            location, progress=progress, progress_args=(msg, start_time)
        )
        logger.info("Document downloaded: %s", file)

        await msg.edit(
            "📥 **Download Complete!**\n\n"
            "☁️ Now uploading your file to the **cloud provider**..."
        )

        media_data = upload_file(file)
        if not media_data:
            logger.warning("Upload failed for file: %s", file)
            await msg.edit(
                "⚠️ Oops! We couldn't upload your file.\nPlease try again in a while."
            )
            return

        else:
            buttons = [[InlineKeyboardButton("📥 Download File", url=media_data["url"])]]

            text = (
                f"✅ **Upload Successful!**\n\n"
                f"📄 **File Name:** `{file_name}`\n"
                f"📦 **Size:** `{file_size_mb:.2f} MB`\n"
                f"📡 **Provider:** `{media_data['provider']}`\n\n"
                f"🔗 **Direct Link:** `{media_data['url']}`\n\n"
            )

            if media_data["provider"].lower() == "envs.sh":
                text += (
                    "\n⚠️ **Note:**\n\nFiles uploaded to **Envs.sh** may be automatically deleted "
                    "after **30 days**. This is **not** a permanent storage option.\n\n"
                )

            if media_data.get("delete_url"):
                buttons.append(
                    [
                        InlineKeyboardButton(
                            "🗑️ Delete File", url=media_data["delete_url"]
                        )
                    ]
                )

            await msg.edit(
                text,
                reply_markup=InlineKeyboardMarkup(buttons),
            )

    except FileNotFoundError:
        pass
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error(e)
        await msg.edit(f"**Error:**\n{e}")
    finally:
        if os.path.exists(file):
            os.remove(file)
            os.rmdir(location)


@bot.on_message(filters.text & filters.incoming & filters.private)
async def text_handler(_: Bot, message: Message) -> None:
    """Handles text messages by creating Graph.org posts."""

    try:
        logger.debug("Received text message from user_id=%s", message.from_user.id)
        msg = await message.reply_text("Processing....⏳", quote=True)

        short_name = "Ns Bots"
        logger.debug("Creating Telegraph account with short_name=%s", short_name)

        user = Telegraph(domain=Config.DOMAIN).create_account(short_name=short_name)
        access_token = user.get("access_token")

        logger.debug("Access token acquired for Telegraph API")
        content = message.text.html
        content = re.sub(EMOJI_PATTERN, "", content).replace("</emoji>", "")

        title = re.findall(TITLE_PATTERN, content)
        if len(title) != 0:
            title = title[0]
            logger.debug("Custom title extracted: %s", title)
            content = "\n".join(content.splitlines()[1:])
        else:
            title = message.from_user.first_name
            logger.debug("No custom title found. Using user name: %s", title)

        content = content.replace("\n", "<br>")
        author_url = (
            f"https://telegram.dog/{message.from_user.username}"
            if message.from_user.id
            else None
        )

        response = Telegraph(
            domain=Config.DOMAIN, access_token=access_token
        ).create_page(
            title=title,
            html_content=content,
            author_name=str(message.from_user.first_name),
            author_url=author_url,
        )
        path = response["path"]
        await msg.edit(f"https://{Config.DOMAIN}/{path}")
    except ValueError as e:
        logger.error(e)
        await msg.edit("Unable to generate instant view link.")
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error(e)
        await msg.edit(f"**Error:**\n{e}")


if __name__ == "__main__":
    bot.run()
