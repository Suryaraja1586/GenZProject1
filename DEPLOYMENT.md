# 🚀 Quick Deployment Guide

Choose the easiest option for you:

## 🏆 Recommended: Railway (Easiest, 1-Click)

**Why Railway?**
- ✅ Automatic HTTPS/SSL
- ✅ Free custom domain
- ✅ One-click GitHub deployment
- ✅ Free tier: 500 hours/month
- ✅ Auto-redeploy on git push

**Steps:**

1. **Push to GitHub** (if not already)
   ```bash
   git init
   git add .
   git commit -m "FitBot ready for deployment"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Deploy to Railway**
   - Go to [railway.app](https://railway.app)
   - Click "Start a New Project"
   - Select "Deploy from GitHub repo"
   - Choose your FitBot repo
   - Railway auto-detects Python and uses `Procfile`

3. **Add Environment Variable**
   - In Railway dashboard → Variables
   - Add: `GEMINI_API_KEY` = `your-api-key-here`

4. **Update Frontend**
   - Railway gives you a URL like: `https://fitbot-production.up.railway.app`
   - In `fitness-booking-bot.html` line 68, change:
   ```javascript
   endpoint: 'https://fitbot-production.up.railway.app/api/chat'
   ```
   - Commit and push changes

5. **Done!** 🎉
   - Access your bot at: `https://fitbot-production.up.railway.app/fitness-booking-bot.html`

---

## 🆓 Option 2: Render (100% Free, No Credit Card)

**Steps:**

1. **Push to GitHub** (same as above)

2. **Deploy Backend**
   - Go to [render.com](https://render.com)
   - New → Web Service
   - Connect your repo
   - Settings:
     - **Name:** fitbot-api
     - **Build:** `pip install -r requirements.txt`
     - **Start:** `python proxy_server.py`
     - **Environment:** Add `GEMINI_API_KEY`
   - Create Web Service

3. **Deploy Frontend**
   - New → Static Site
   - Connect same repo
   - **Publish Directory:** `/`
   - Before deploying, update HTML:
   ```javascript
   endpoint: 'https://fitbot-api.onrender.com/api/chat'
   ```
   - Create Static Site

4. **Done!**
   - Frontend at: `https://fitbot.onrender.com/fitness-booking-bot.html`

---

## ⚡ Option 3: Vercel (Fastest, Global CDN)

**Steps:**

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Login**
   ```bash
   vercel login
   ```

3. **Deploy**
   ```bash
   vercel --prod
   ```

4. **Set Environment Variable**
   ```bash
   vercel env add GEMINI_API_KEY production
   # Paste your API key when prompted
   ```

5. **Redeploy**
   ```bash
   vercel --prod
   ```

6. **Done!**
   - Vercel gives you a URL like: `https://fitbot.vercel.app`

---

## 🐳 Option 4: Docker (Any Cloud Platform)

**Build & Run Locally:**

```bash
# Build image
docker build -t fitbot .

# Run container
docker run -p 5000:5000 \
  -e GEMINI_API_KEY=your-key-here \
  fitbot
```

**Deploy to Cloud:**

- **Google Cloud Run:** `gcloud run deploy fitbot --image fitbot`
- **AWS ECS:** Use AWS Console to deploy container
- **Azure Container:** `az container create --image fitbot`
- **DigitalOcean App:** Connect repo, select Dockerfile

---

## 💻 Option 5: Traditional VPS

**For DigitalOcean Droplet, AWS EC2, Linode, etc:**

```bash
# SSH into your server
ssh user@your-server-ip

# Clone repo
git clone <your-repo-url>
cd fitness-booking-bot

# Install dependencies
sudo apt update
sudo apt install -y python3 python3-pip
pip3 install -r requirements.txt

# Set API key
export GEMINI_API_KEY=your-key-here

# Install PM2 (process manager)
sudo npm install -g pm2

# Start services
pm2 start proxy_server.py --name fitbot-api --interpreter python3
pm2 save
pm2 startup

# Install nginx
sudo apt install nginx

# Configure nginx
sudo nano /etc/nginx/sites-available/fitbot

# Add this config:
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/fitbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL (optional)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

**Access:** `https://your-domain.com/fitness-booking-bot.html`

---

## 📋 Pre-Deployment Checklist

Before deploying to production:

- [ ] Set `GEMINI_API_KEY` environment variable
- [ ] Update API endpoint in `fitness-booking-bot.html`
- [ ] Change `debug=True` to `debug=False` in `proxy_server.py`
- [ ] Test locally first
- [ ] Add `.gitignore` for sensitive files:
  ```
  .env
  __pycache__/
  *.pyc
  .DS_Store
  ```

---

## 🎯 Which Option Should You Choose?

| Platform | Best For | Free Tier | Difficulty |
|----------|----------|-----------|------------|
| **Railway** | Beginners | 500 hrs/mo | ⭐ Easiest |
| **Render** | Free hosting | Unlimited | ⭐⭐ Easy |
| **Vercel** | Speed & CDN | 100GB | ⭐⭐⭐ Medium |
| **Docker** | Flexibility | Varies | ⭐⭐⭐⭐ Advanced |
| **VPS** | Full control | From $5/mo | ⭐⭐⭐⭐⭐ Expert |

**My Recommendation:** Start with **Railway** - it's the fastest way to get your bot live with zero config!

---

## 🐛 Common Deployment Issues

**Issue:** API calls fail after deployment  
**Fix:** Update `endpoint` in HTML to production URL

**Issue:** Gemini API errors  
**Fix:** Verify `GEMINI_API_KEY` environment variable is set

**Issue:** Static files not loading  
**Fix:** Ensure file paths are relative, not absolute

**Issue:** 503 Service Unavailable  
**Fix:** Check server logs, may need to increase timeout

---

## 📞 Need Help?

- Check server logs in your platform dashboard
- Verify environment variables are set
- Test API endpoint directly: `curl https://your-url/health`
- Review [README.md](file:///d:/Files2/README.md) for detailed setup

Happy deploying! 🚀
