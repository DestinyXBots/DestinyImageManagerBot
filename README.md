# 🌟 Destiny Image Manager Bot

**A powerful Telegram bot for uploading photos, documents, and creating instant-view posts!**

[![Telegram](https://img.shields.io/badge/Telegram-DestinyXBots-blue?logo=telegram)](https://t.me/DestinyXBots)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://www.python.org/)

---

## ✨ Features

- 📸 **Photo Upload** → Upload photos to **ImgBB** (permanent) or **Envs.sh** (temporary)
- 📁 **Document Upload** → Upload ANY file type - PDF, ZIP, APK, videos, audio, and more!
- 🔄 **Multiple API Keys** → Automatic rotation through multiple ImgBB API keys to avoid rate limits
- 📝 **Instant View Posts** → Create beautiful Graph.org posts from formatted text
- ⚡ **Fast & Lightweight** → Built with [Pyrogram](https://docs.pyrogram.org/) for optimal performance
- 🔗 **Direct Links** → Get instant shareable links for all uploads
- 📊 **Progress Tracking** → Real-time download/upload progress for large files

---

## 🚀 Quick Deploy

Deploy instantly to Heroku:

[![Deploy](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

---

## 📋 Requirements

Before deploying, you'll need:

1. **Telegram API Credentials**
   - Get `API_ID` and `API_HASH` from [my.telegram.org](https://my.telegram.org/auth?to=apps)

2. **Bot Token**
   - Get your bot token from [@BotFather](https://t.me/BotFather)

3. **ImgBB API Key(s)** *(Optional but recommended)*
   - Get API key(s) from [ImgBB](https://api.imgbb.com/)
   - Free tier: 100 uploads/day per key
   - **Tip:** Use multiple keys for higher limits!

---

## 🛠️ Configuration

### Environment Variables

Create a `.env` file with the following:

```env
# Required
API_ID = "12345678"
API_HASH = "your_api_hash_here"
BOT_TOKEN = "your_bot_token_here"

# Optional - for permanent uploads
# Single key (backward compatible):
IMGBB_API_KEY = "your_single_api_key"

# OR Multiple keys for rotation (recommended for high volume):
IMGBB_API_KEYS = "key1,key2,key3,key4"

# Optional - default is graph.org
DOMAIN = "graph.org"
```

> **💡 Pro Tip:** Create multiple free ImgBB accounts to get multiple API keys and multiply your upload capacity!

---

## 💻 Local Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd Telegraph-Uploader-main
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / MacOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create a `.env` file in the project root with your credentials (see Configuration section above).

### 5. Run the Bot

```bash
python main.py
```

---

## 📖 Usage

### Available Commands

| Command | Description |
|---------|-------------|
| `/start` | View welcome message and usage instructions |

### Upload Photos

Simply send any photo to the bot:
- ✅ Uploads to **ImgBB** (permanent) if API key is set
- ⚠️ Falls back to **Envs.sh** (30-day expiry) if no API key

### Upload Documents/Files

Send any file to the bot:
- 📄 **Supported:** PDF, DOCX, TXT, ZIP, RAR, APK, MP4, MP3, PNG, JPG, etc.
- 📦 Shows file name, size, and provider info
- 🔗 Get instant download link

### Create Graph.org Posts

Send formatted text to create an instant-view post:

**With Custom Title:**
```
Title: My Amazing Post
This is the content of my post.

You can use markdown formatting and it will look beautiful!
```

**Without Title:**
```
Just send your content directly.
The bot will use your name as the title.
```

---

## 🔄 API Key Rotation

When using multiple API keys, the bot automatically:
1. Loads all keys on startup
2. Rotates through them in round-robin fashion
3. Tries all keys before falling back to Envs.sh
4. Logs which key succeeded for debugging

**Benefits:**
- ✅ Avoid rate limits
- ✅ Increase total upload capacity
- ✅ Better reliability

---

## 📊 Upload Providers

### ImgBB
- ✅ **Permanent** hosting
- 📈 Free tier: 100 uploads/day per API key
- 🗑️ Optional delete links
- 🚀 Fast CDN delivery

### Envs.sh
- ⚠️ **Temporary** hosting (30-day retention)
- 🆓 No API key required
- 📦 Fallback option when ImgBB is unavailable

---

## 🏗️ Built With

- **[Python](https://www.python.org/)** - Programming language
- **[Pyrogram](https://docs.pyrogram.org/)** - Telegram MTProto API framework
- **[Graph.org API](https://graph.org/api)** - Instant-view post creation
- **[ImgBB API](https://api.imgbb.com/)** - Image and file hosting
- **[Envs.sh](https://envs.sh/)** - Temporary file hosting

---

## 📁 Project Structure

```
Telegraph-Uploader-main/
├── main.py           # Main bot logic and handlers
├── config.py         # Configuration and environment validation
├── utils.py          # Progress tracking utilities
├── requirements.txt  # Python dependencies
├── app.json          # Heroku deployment config
├── Procfile          # Heroku process file
├── runtime.txt       # Python version specification
├── logging.conf      # Logging configuration
└── .env              # Environment variables (create this)
```

---

## 🔧 Features in Detail

### Multiple API Key Support
- Supports both single key (`IMGBB_API_KEY`) and multiple keys (`IMGBB_API_KEYS`)
- Automatic round-robin rotation for load balancing
- Graceful fallback when all keys fail

### Document Upload Handler
- Handles any file type via `filters.document`
- Shows detailed file information (name, size, provider)
- Same upload logic as photos with progress tracking
- Automatic cleanup after upload

### Graph.org Integration
- Create beautiful instant-view posts
- Custom title support
- Automatic emoji handling
- Author attribution with Telegram profile link

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

---

## 👨‍💻 Credits

**Created by:** [@DestinyXBots](https://t.me/DestinyXBots)

**Channel:** [Destiny X Bots](https://t.me/DestinyXBots)

---

## ⚖️ License

This project is licensed under the GPL-3.0 License - see the [LICENSE](LICENSE) file for details.

---

## ⚠️ Disclaimer

- **ImgBB** files are permanent but subject to their terms of service
- **Envs.sh** files are automatically deleted after 30 days
- Always keep backups of important files
- This bot is for educational and personal use

---

## 🌟 Support

For support, updates, and announcements:

**📢 Join:** [@DestinyXBots](https://t.me/DestinyXBots)

---

<div align="center">

**Made with ❤️ by [@DestinyXBots](https://t.me/DestinyXBots)**

⭐ **Star this repo if you find it useful!** ⭐

</div>
