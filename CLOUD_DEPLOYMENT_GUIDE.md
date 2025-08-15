# 🚀 Finance Tracker - Quick Cloud Deployment Guide

## Ready-to-Deploy Cloud Options

### Option 1: Vercel (Frontend) + Railway (Backend) - EASIEST ⭐

#### Step 1: Deploy Backend to Railway
1. **Upload your code to GitHub:**
   - Create a new GitHub repository
   - Push your `finance-tracker` code to GitHub

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app) → Sign up with GitHub
   - Click "Deploy from GitHub" → Select your repository
   - Set root directory to `backend`
   - Add these environment variables in Railway dashboard:
   ```
   MONGODB_URL=mongodb+srv://JaneDoe5:Lqc0FyQVAwWXJk2P@openfinance.mfrgefe.mongodb.net/finance_tracker?retryWrites=true&w=majority&appName=openfinance
   SECRET_KEY=production-secret-key-change-this-to-something-secure
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-16-char-gmail-app-password
   FROM_EMAIL=your-email@gmail.com
   ORIGINS=https://your-app-name.vercel.app
   ```
   - Deploy! Your backend will be at: `https://your-app.up.railway.app`

#### Step 2: Deploy Frontend to Vercel
1. **Deploy on Vercel:**
   - Go to [vercel.com](https://vercel.com) → Sign up with GitHub
   - Click "Import Project" → Select your repository
   - Set root directory to `frontend`
   - Add these environment variables in Vercel dashboard:
   ```
   NEXT_PUBLIC_API_URL=https://your-railway-app.up.railway.app
   NEXT_PUBLIC_APP_NAME=Finance Tracker
   NEXT_PUBLIC_APP_VERSION=1.0.0
   ```
   - Deploy! Your frontend will be at: `https://your-app.vercel.app`

#### Step 3: Update CORS
- Go back to Railway dashboard
- Update `ORIGINS` environment variable to: `https://your-actual-vercel-url.vercel.app`
- Redeploy backend

**✅ DONE! Your app is live!**

---

### Option 2: Netlify (Frontend) + Render (Backend)

#### Backend on Render:
1. Connect GitHub to [render.com](https://render.com)
2. Create "Web Service" → Root: `backend` 
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

#### Frontend on Netlify:
1. Connect GitHub to [netlify.com](https://netlify.com)
2. Build command: `npm run build`
3. Publish directory: `.next`
4. Root directory: `frontend`

---

### Option 3: Single Platform Deployment

#### Heroku (Full Stack):
```bash
# Install Heroku CLI, then:
heroku create your-finance-app
heroku config:set MONGODB_URL="mongodb+srv://..."
heroku config:set SECRET_KEY="your-secret"
# ... add other env vars
git push heroku main
```

#### DigitalOcean App Platform:
1. Connect GitHub repository
2. Choose "Web Service" for both frontend/backend
3. Configure build/run commands
4. Set environment variables

---

## 🔧 Pre-Deployment Checklist

### Email Setup (REQUIRED):
1. **Enable Gmail 2FA:** [myaccount.google.com](https://myaccount.google.com) → Security → 2FA
2. **Generate App Password:** Gmail Settings → Security → App passwords → Mail
3. **Use 16-character password** in `SMTP_PASSWORD`

### Database (Already Ready):
- ✅ Your MongoDB Atlas is already configured
- ✅ Connection string is in your `.env` file
- ✅ Collections will be created automatically

### Security:
- ✅ Update `SECRET_KEY` to a strong random string
- ✅ Update `ORIGINS` to match your deployed frontend URL

---

## 🚀 After Deployment

1. **Test your deployed app:**
   - Register a new user
   - Check email verification works
   - Upload a bank statement
   - Verify charts display correctly

2. **Monitor your app:**
   - Railway: Check deploy logs and metrics
   - Vercel: Monitor function performance
   - MongoDB Atlas: Watch database usage

---

## 💡 Quick Tips

- **Railway costs:** Free tier includes 500 execution hours/month
- **Vercel costs:** Free tier includes 100GB bandwidth/month  
- **MongoDB Atlas:** Free tier includes 512MB storage
- **Custom domain:** Both platforms support custom domains
- **SSL:** Automatically provided by all platforms

---

## 🆘 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| CORS errors | Update `ORIGINS` env var with your frontend URL |
| Email not sending | Check Gmail app password, enable 2FA first |
| Database connection fails | Verify MongoDB Atlas IP allowlist (0.0.0.0/0) |
| Build fails | Check Node.js version compatibility |
| 500 errors | Check platform logs for detailed error messages |

---

**🎉 Your Finance Tracker is ready for the cloud!**

Total deployment time: ~15 minutes
Your users can now access your app from anywhere! 🌍