# Hackatime for Fusion 360

A time tracking script for Autodesk Fusion 360 that integrates with [Hackatime](https://hackatime.hackclub.com/) - the free, open-source alternative to WakaTime by Hack Club.

## ✨ Features

- 🕒 **Real-time time tracking** for your Fusion 360 sessions
- 📊 **Live time display** with a floating palette (like VS Code extensions)
- 🚀 **Automatic heartbeats** sent to Hackatime every 30 seconds
- 📁 **Project detection** from your Fusion 360 documents
- 🔄 **Session persistence** - tracks time while Fusion 360 is open
- 🎨 **Beautiful UI** with gradient design and live updates

## 🎯 What You'll See

- Session timer showing `HH:MM:SS` format
- "⏱️ Active • Xh Ym today" status
- All your Fusion 360 activity on your Hackatime dashboard
- Time categorized as "designing" with "Fusion 360" language

## 🚀 Quick Setup

### 1. Get Your Hackatime Configuration

1. **Create account**: Visit [hackatime.hackclub.com](https://hackatime.hackclub.com/)
2. **Get your config**: Go to [hackatime.hackclub.com/my/wakatime_setup](https://hackatime.hackclub.com/my/wakatime_setup)
3. **Copy the values** from the `[settings]` section

You'll see something like:
```ini
[settings]
api_url = https://hackatime.hackclub.com/api/hackatime/v1
api_key = your-api-key-here
heartbeat_rate_limit_seconds = 30
```

### 2. Configure the Script

1. **Download** the `Hackatime.py` file
2. **Open it** in any text editor
3. **Find the configuration section** (around lines 15-17):

```python
# =============================================================================
# CONFIGURATION - EDIT THESE VALUES
# =============================================================================
API_URL = ""  # Paste your api_url here
API_KEY = ""  # Paste your api_key here
HEARTBEAT_RATE_LIMIT = 30  # Usually 30 seconds
```

4. **Fill in your values**:

```python
API_URL = "https://hackatime.hackclub.com/api/hackatime/v1"
API_KEY = "your-api-key-from-setup-page"
HEARTBEAT_RATE_LIMIT = 30
```

5. **Save the file**

### 3. Install in Fusion 360

1. **Open Fusion 360**
2. **Go to**: `Utilities` → `Scripts and Add-ins`
3. **Click the folder icon** next to "My Scripts"
4. **Create a folder** called `Hackatime`
5. **Save the script** as `Hackatime.py` inside that folder
6. **Make sure** the file extension is `.py`, not `.txt`

### 4. Run the Script

1. **In Scripts and Add-ins**, find "Hackatime" under Scripts
2. **Select it** and click "Run"
3. **You should see**: "✅ SUCCESS! Connected using: Bearer token"
4. **A floating time display** will appear showing your session time

## 📱 Usage

### Running the Script
- The script tracks time for **this session only**
- **Run it each time** you start Fusion 360
- Or check **"Run on Startup"** to auto-start

### Time Display
- **Floating palette** shows live session time
- **Move it anywhere** on your screen
- **Close it** if you want (tracking continues)
- **Resizable** if you need more/less space

### Viewing Your Stats
- **Visit**: [hackatime.hackclub.com](https://hackatime.hackclub.com/)
- **Your dashboard** will show Fusion 360 activity
- **Language**: "Fusion 360"
- **Category**: "designing"
- **Projects**: Named after your documents

## 🛠️ Troubleshooting

### "Setup Required" Message
- You need to fill in `API_URL` and `API_KEY` in the script
- Visit [hackatime.hackclub.com/my/wakatime_setup](https://hackatime.hackclub.com/my/wakatime_setup)

### "Connection Failed" Message
1. **Double-check** your `API_URL` and `API_KEY`
2. **Test the website** - visit [hackatime.hackclub.com](https://hackatime.hackclub.com/)
3. **Check internet connection**
4. **Firewall/proxy** might be blocking requests

### "Failed to add script" Error
- **Check file extension** - must be `.py`, not `.txt`
- **Folder and file names** must match: `Hackatime/Hackatime.py`
- **Use plain text editor** like Notepad, not Word

### Time Display Not Showing
- Palette creation might have failed (tracking still works)
- **Check** if you can see it in `View` → `Palettes`
- **Script still tracks time** even without display

## 🏗️ How It Works

1. **Authentication**: Uses Bearer token or WakaTime-style Basic auth
2. **Heartbeats**: Sends activity data every 30 seconds
3. **Project Detection**: Uses document names as project identifiers
4. **Session Tracking**: Maintains session timer from script start
5. **Background Thread**: Non-blocking time tracking

## 📊 Data Sent to Hackatime

Each heartbeat contains:
- **Timestamp**: When the activity occurred
- **Entity**: Your document name (e.g., "MyProject.f3d")
- **Project**: "Fusion360-{DocumentName}"
- **Language**: "Fusion 360"
- **Category**: "designing"
- **Type**: "file"

## 🤝 Contributing

Found a bug or want to add features?
- **Open an issue** or pull request
- **Test thoroughly** before submitting
- **Follow the existing code style**

## 📄 License

This project is open source. Feel free to modify and share!

## 🙏 Acknowledgments

- **Hack Club** for creating Hackatime
- **WakaTime** for the original concept
- **Autodesk** for the Fusion 360 API

---

**Happy designing!** 🎨⏱️
