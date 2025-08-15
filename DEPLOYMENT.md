# Finance Tracker - Deployment Guide

## 🚀 Cloud Deployment Options

### Option 1: Vercel + Railway (Recommended for beginners)

#### Frontend (Vercel)
1. **Connect to GitHub:**
   - Push your project to GitHub
   - Go to [vercel.com](https://vercel.com) and sign up
   - Click "Import Project" and select your repository
   
2. **Configure Environment Variables in Vercel:**
   ```
   NEXT_PUBLIC_API_URL=https://your-railway-backend.up.railway.app
   NEXT_PUBLIC_APP_NAME=Finance Tracker
   NEXT_PUBLIC_APP_VERSION=1.0.0
   ```

3. **Deploy:**
   - Vercel will automatically build and deploy your frontend
   - Your frontend will be available at `https://your-app.vercel.app`

#### Backend (Railway)
1. **Connect to GitHub:**
   - Go to [railway.app](https://railway.app) and sign up
   - Click "Deploy from GitHub" and select your repository
   - Choose the `backend` folder as the root directory

2. **Configure Environment Variables in Railway:**
   ```
   MONGODB_URL=mongodb+srv://your_username:your_password@your_cluster.mongodb.net/finance_tracker?retryWrites=true&w=majority
   SECRET_KEY=your-production-secret-key-32-chars-minimum
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-16-char-app-password
   FROM_EMAIL=your-email@gmail.com
   ORIGINS=https://your-app.vercel.app
   ```

3. **Deploy:**
   - Railway will automatically build and deploy your backend
   - Your API will be available at `https://your-app.up.railway.app`

### Option 2: Netlify + Render

#### Frontend (Netlify)
1. **Connect to GitHub:**
   - Go to [netlify.com](https://netlify.com) and sign up
   - Click "Add new site" > "Import an existing project"
   
2. **Build Settings:**
   - Build command: `npm run build`
   - Publish directory: `out`
   - Root directory: `frontend`

#### Backend (Render)
1. **Connect to GitHub:**
   - Go to [render.com](https://render.com) and sign up
   - Click "New" > "Web Service"
   
2. **Configuration:**
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Option 3: AWS/Azure/GCP (Advanced)

#### Using Docker
1. **Build and push containers:**
   ```bash
   # Build production images
   docker build -f backend/Dockerfile.prod -t finance-tracker-backend ./backend
   docker build -f frontend/Dockerfile.prod -t finance-tracker-frontend ./frontend
   
   # Tag and push to your container registry
   docker tag finance-tracker-backend your-registry/finance-tracker-backend
   docker tag finance-tracker-frontend your-registry/finance-tracker-frontend
   ```

## 🗄️ Database Setup

### MongoDB Atlas (Required)
1. **Create MongoDB Atlas Cluster:**
   - Go to [mongodb.com/atlas](https://mongodb.com/atlas)
   - Create a free cluster
   - Create database user and whitelist IP addresses
   - Get connection string

2. **Update Environment Variables:**
   ```
   MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/finance_tracker?retryWrites=true&w=majority
   ```

### Email Service Setup (Required for user verification)
1. **Gmail App Password:**
   - Enable 2-factor authentication on your Gmail
   - Generate an App Password: [support.google.com/accounts/answer/185833](https://support.google.com/accounts/answer/185833)
   - Use the 16-character app password in `SMTP_PASSWORD`

## 🔒 Security Checklist

- [ ] Update `SECRET_KEY` to a strong, random 32+ character string
- [ ] Use production database credentials
- [ ] Configure CORS origins to only include your production domains
- [ ] Set up HTTPS on your domain
- [ ] Use environment variables for all sensitive data
- [ ] Enable database connection encryption
- [ ] Set up monitoring and logging

## 📊 Environment Variables Checklist

### Required for all deployments:
- [ ] `MONGODB_URL` - MongoDB Atlas connection string
- [ ] `SECRET_KEY` - Strong JWT secret key
- [ ] `SMTP_USERNAME` - Email service username
- [ ] `SMTP_PASSWORD` - Email service password
- [ ] `FROM_EMAIL` - Sender email address
- [ ] `ORIGINS` - Allowed CORS origins (your frontend URLs)

### Frontend specific:
- [ ] `NEXT_PUBLIC_API_URL` - Your backend API URL

## 🚦 Deployment Steps

1. **Prepare your code:**
   ```bash
   # Copy environment template
   cp .env.example .env.production
   # Edit .env.production with your production values
   ```

2. **Test locally with production config:**
   ```bash
   # Backend
   cd backend
   uvicorn app.main:app --env-file ../.env.production
   
   # Frontend
   cd frontend
   npm run build
   npm start
   ```

3. **Deploy to your chosen platform**

4. **Verify deployment:**
   - [ ] Frontend loads correctly
   - [ ] User registration works
   - [ ] Email verification works
   - [ ] File upload works
   - [ ] Database connections work

## 🔧 Troubleshooting

### Common Issues:
1. **CORS errors:** Update `ORIGINS` environment variable
2. **Database connection fails:** Check MongoDB Atlas IP whitelist
3. **Email verification not working:** Verify SMTP credentials
4. **Build fails:** Check Node.js version compatibility

### Logs:
- **Vercel:** Check function logs in Vercel dashboard
- **Railway:** Check deploy logs in Railway dashboard
- **Netlify:** Check deploy logs in Netlify dashboard

## 📞 Support

If you encounter issues:
1. Check the logs in your deployment platform
2. Verify all environment variables are set correctly
3. Test with a local production build first
4. Check that your MongoDB Atlas cluster is accessible

---

**Your Finance Tracker is ready for production! 🎉**