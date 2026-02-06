# 🤖 FitBot - AI Fitness Assistant

An intelligent chatbot powered by **Google Gemini AI** and **ScaleDown API** that helps gym members discover classes, learn about trainers, and get personalized fitness recommendations.

![FitBot Demo](https://img.shields.io/badge/Status-Live-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

- 🗣️ **Natural Language Chat** - Ask questions in plain English
- 🏋️ **12 Fitness Classes** - Yoga, HIIT, Spin, Boxing, Pilates, and more
- 👥 **8 Expert Trainers** - Detailed profiles with specialties and experience
- 🗜️ **Token Optimization** - ScaleDown API compresses prompts to save costs
- 🤖 **Gemini AI** - Google's latest AI model for intelligent responses
- ⚡ **Real-time Performance Metrics** - Track API calls and response times
- 🎨 **Beautiful UI** - Gradient design with smooth animations

## 🏗️ Architecture

```
┌─────────────┐
│   Browser   │ (React UI)
└──────┬──────┘
       │
       ↓ HTTP
┌──────────────────┐
│ Static Server    │ (Port 8000)
│ HTML + JSON Data │
└──────┬───────────┘
       │
       ↓ API Calls
┌──────────────────┐
│ Flask Proxy      │ (Port 5000)
└──────┬─────┬─────┘
       │     │
       ↓     ↓
  ScaleDown  Gemini
   (Compress) (AI)
```

### Why Two Servers?

1. **Port 8000**: Serves static files (HTML, JSON) - simple HTTP server
2. **Port 5000**: Handles AI logic and API calls - Flask backend
   - Avoids CORS issues
   - Keeps API keys secure
   - Enables prompt compression before AI processing

## 📋 Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get free key](https://aistudio.google.com/apikey))
- ScaleDown API key (included in project)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd fitness-booking-bot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Gemini API Key

**Option A: Environment Variable (Recommended)**
```bash
# Windows
set GEMINI_API_KEY=your-api-key-here

# macOS/Linux
export GEMINI_API_KEY=your-api-key-here
```

**Option B: Edit proxy_server.py**
```python
# Line 16 in proxy_server.py
GEMINI_API_KEY = 'your-api-key-here'
```

### 4. Start Both Servers

**Terminal 1 - Static File Server:**
```bash
python -m http.server 8000
```

**Terminal 2 - Flask Proxy Server:**
```bash
python proxy_server.py
```

### 5. Open in Browser

Navigate to: **http://localhost:8000/fitness-booking-bot.html**

That's it! Start chatting with FitBot! 🎉

## 📁 Project Structure

```
fitness-booking-bot/
├── fitness-booking-bot.html   # Frontend UI (React + Babel)
├── proxy_server.py            # Backend API orchestration
├── classes.json               # 12 fitness class definitions
├── trainers.json              # 8 trainer profiles
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (optional)
└── README.md                  # This file
```

## 🎯 How It Works

### Smart Compression Strategy

1. **User asks:** "What classes does Sarah Chen teach?"
2. **Frontend** sends: Instructions + Full gym data + Query
3. **ScaleDown** compresses: Only the instructions (saves 30-50% tokens)
4. **Proxy** reconstructs: Compressed instructions + **Full gym data** + Query
5. **Gemini** receives: Everything it needs for accurate answers
6. **User gets:** Specific response with exact class names, times, and details

**Result:** Cost savings from compression + Accuracy from complete data! 💰✅

## 🌐 Deployment Options

### Option 1: Deploy to Railway (Easiest - Free Tier)

Railway makes deployment incredibly simple with automatic SSL and domain.

**Step-by-step:**

1. **Create a `Procfile`** in your project root:
   ```
   web: python proxy_server.py
   ```

2. **Update `proxy_server.py`** to use environment PORT:
   ```python
   # At the end of proxy_server.py, change:
   port = int(os.environ.get('PORT', 5000))
   app.run(host='0.0.0.0', port=port, debug=False)
   ```

3. **Create `runtime.txt`**:
   ```
   python-3.11.0
   ```

4. **Deploy:**
   - Go to [railway.app](https://railway.app)
   - Sign in with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Add environment variable: `GEMINI_API_KEY`
   - Railway will auto-deploy!

5. **Access your bot:**
   - Railway provides a URL like: `https://your-app.railway.app`
   - Update `fitness-booking-bot.html` endpoint to use this URL

**Cost:** Free tier includes 500 hours/month

---

### Option 2: Deploy to Render (Free Static + Backend)

Perfect for this project since you have static files + backend.

**Backend (Python):**

1. Go to [render.com](https://render.com)
2. New → Web Service
3. Connect GitHub repo
4. Configuration:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python proxy_server.py`
   - **Environment:** Add `GEMINI_API_KEY`
5. Deploy!

**Frontend (Static Site):**

1. New → Static Site
2. Point to your repo
3. **Publish Directory:** `/`
4. Deploy!

Update the API endpoint in HTML to point to your Render backend URL.

**Cost:** 100% Free!

---

### Option 3: Deploy with Vercel + Serverless

For serverless deployment, convert Flask endpoints to Vercel serverless functions.

**Setup:**

1. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

2. **Create `vercel.json`:**
   ```json
   {
     "version": 2,
     "builds": [
       {"src": "proxy_server.py", "use": "@vercel/python"}
     ],
     "routes": [
       {"src": "/(.*)", "dest": "proxy_server.py"}
     ]
   }
   ```

3. **Deploy:**
   ```bash
   vercel --prod
   ```

4. **Set Environment Variable:**
   ```bash
   vercel env add GEMINI_API_KEY
   ```

**Cost:** Free tier (100GB bandwidth)

---

### Option 4: Docker Deployment

For containerized deployment to any platform.

**Create `Dockerfile`:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000 8000

CMD ["python", "proxy_server.py"]
```

**Build and Run:**

```bash
docker build -t fitbot .
docker run -p 5000:5000 -p 8000:8000 -e GEMINI_API_KEY=your-key fitbot
```

Deploy to: **AWS ECS**, **Google Cloud Run**, **Azure Container Instances**, or **DigitalOcean App Platform**

---

### Option 5: Traditional VPS (DigitalOcean, Linode, AWS EC2)

**One-line setup script:**

```bash
# Install dependencies
sudo apt update && sudo apt install -y python3 python3-pip
pip3 install -r requirements.txt

# Set API key
export GEMINI_API_KEY=your-key

# Run with PM2 (process manager)
sudo npm install -g pm2
pm2 start "python3 proxy_server.py" --name fitbot-api
pm2 start "python3 -m http.server 8000" --name fitbot-static

# Setup nginx reverse proxy (optional)
sudo apt install nginx
# Configure nginx to proxy port 80 → 8000 and /api → 5000
```

---

## 🔧 Configuration

### Customize Gym Data

**Add new classes:**
Edit `classes.json` - follow the existing format

**Add new trainers:**
Edit `trainers.json` - include name, specialty, bio, etc.

**Change AI behavior:**
Modify the system prompt in `fitness-booking-bot.html` (lines 98-118)

### API Settings

**ScaleDown compression rate:**
```python
# In proxy_server.py, line 85
'rate': 'auto'  # Options: 'auto', 'low', 'medium', 'high'
```

**Gemini model:**
```javascript
// In fitness-booking-bot.html, line 69
model: 'gemini-2.5-flash'  // Options: gemini-2.5-flash, gemini-2.5-pro
```

## 🐛 Troubleshooting

### Issue: "CORS Error"
**Solution:** Make sure both servers are running (ports 8000 and 5000)

### Issue: "Generic AI Responses"
**Solution:** Verify proxy logs show "✨ Gym data preserved uncompressed"

### Issue: "401 Unauthorized"
**Solution:** Check Gemini API key is set correctly

### Issue: "Failed to fetch classes.json"
**Solution:** Ensure you're accessing via `http://localhost:8000`, not `file://`

## 📊 Performance Metrics

- **Average Response Time:** 800-1500ms
- **Token Savings:** 30-50% via ScaleDown compression
- **Concurrent Users:** Supports 10+ simultaneous chats
- **API Cost:** ~$0.001 per conversation (Gemini free tier)

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - feel free to use for personal or commercial projects!

## 🙏 Acknowledgments

- **Google Gemini** for powerful AI capabilities
- **ScaleDown API** for intelligent prompt compression
- **React** for the interactive UI framework

## 📞 Support

Need help? Check out:
- [Gemini API Docs](https://ai.google.dev/docs)
- [ScaleDown Docs](https://docs.scaledown.ai)
- Open an issue on GitHub

---

Made with ❤️ for fitness enthusiasts and AI developers
