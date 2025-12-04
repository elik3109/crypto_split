# Deployment Guide for Crypto Split App

## Prerequisites
- GitHub account with your code repository
- Render account (free tier available)

## Step 1: Create Render Account
1. Go to https://render.com
2. Sign up with your GitHub account (recommended) or email
3. Verify your email if required

## Step 2: Deploy from GitHub
1. In Render dashboard, click "New +" → "Web Service"
2. Connect your GitHub account if not already connected
3. Select your repository: `elik3109/crypto_split`
4. Configure the service:
   - **Name**: `crypto-split` (or any name you prefer)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Plan**: Free

## Step 3: Set Environment Variables
1. In your Render service dashboard, go to "Environment" tab
2. Add the following environment variable:
   - **Key**: `ALCHEMY_API_KEY`
   - **Value**: `alcht_lmjcceI89Cegi4BmyiN2fel2QwfAC3` (your Alchemy API key)
3. Click "Save Changes"

## Step 4: Deploy
1. Click "Create Web Service" or "Save Changes"
2. Render will automatically build and deploy your app
3. Wait for deployment to complete (usually 2-5 minutes)
4. Your app will be available at: `https://your-app-name.onrender.com`

## Step 5: Update BASE_URL (Optional)
If you want to use a custom domain or ensure the review links work correctly:
1. In Render dashboard → Environment tab
2. Add environment variable:
   - **Key**: `BASE_URL`
   - **Value**: `https://your-app-name.onrender.com`
3. Redeploy the service

## Notes
- Free tier services on Render spin down after 15 minutes of inactivity
- First request after spin-down may take 30-60 seconds to wake up
- For production use, consider upgrading to a paid plan for always-on service

## Troubleshooting
- Check build logs if deployment fails
- Verify all environment variables are set correctly
- Ensure `requirements.txt` includes all dependencies
- Check that port is set to use `PORT` environment variable (already configured)

