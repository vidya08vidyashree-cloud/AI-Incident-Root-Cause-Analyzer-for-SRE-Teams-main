# RootPilot AI - Quick Start (5 minutes)

**Get RootPilot AI running in 5 minutes!**

## 🚀 Super Quick Start

### Option 1: Local (Recommended for Demo)

```bash
# Terminal 1 - Backend
cd RootPilot/backend
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Terminal should show: `📍 API available at http://localhost:5000`

```bash
# Terminal 2 - Frontend (New Terminal)
cd RootPilot/frontend
npm install
npm run dev
```

Terminal should show: `➜  Local: http://localhost:3000/`

### Open Dashboard

Go to: **http://localhost:3000** ✨

## 🎬 Demo Flow (30 seconds)

1. **Dashboard loads** ✅ (see metrics)
2. **Click "🎬 Simulate Incident"** button
3. **Select "Database Timeout"** scenario
4. **Watch dashboard spike** 📈
5. **Click incident in feed** → See details
6. **Click "🤖 AI Copilot"** → Ask questions
7. **See AI analysis** with fixes

Done! 🎉

## 🐳 Option 2: Docker (One Command)

```bash
cd RootPilot
docker-compose up
```

Wait ~30 seconds for services to start.

Open: **http://localhost:3000**

## 🔧 Troubleshooting

**Port already in use?**
```bash
# Find what's using port 5000
lsof -i :5000  # Mac/Linux
netstat -ano | findstr :5000  # Windows

# Kill it
kill -9 <PID>  # Mac/Linux
```

**Missing dependencies?**
```bash
pip install -r requirements.txt --upgrade
npm install --force
```

**Backend not connecting?**
```bash
# Check if running
curl http://localhost:5000/health

# If not working, try different port
export PORT=5001
python app.py
```

## 📝 Features to Try

- [ ] **Simulate Incident** - Try all 6 scenarios
- [ ] **AI Analysis** - See root cause analysis
- [ ] **AI Chat** - Ask "Why did this fail?"
- [ ] **View Metrics** - Watch real-time updates
- [ ] **Incident Timeline** - See event sequence
- [ ] **Resolve Incidents** - Mark as resolved

## 📚 Documentation

- **README.md** - Full feature overview
- **INSTALLATION.md** - Detailed setup guide
- **DEPLOYMENT.md** - Production deployment

## 🎯 Key Endpoints

```
Backend API:
- http://localhost:5000/ (status check)
- http://localhost:5000/api/incidents (incidents)
- http://localhost:5000/api/metrics/current (metrics)

Frontend:
- http://localhost:3000 (dashboard)
```

## 🚀 Production Deploy

```bash
# Docker
docker-compose -f docker-compose.yml up -d

# Heroku
heroku create rootpilot-api
git push heroku main

# AWS
aws ecs create-service ...  # See DEPLOYMENT.md
```

## 💡 Tips

1. **AI Features**: Add OpenAI key to `.env` for real AI
2. **Without API Key**: App uses smart mock responses
3. **Fresh Start**: `rm -rf node_modules && npm install`
4. **Debug Mode**: Add `FLASK_DEBUG=True` to `.env`

---

**🎉 You're all set! Start the demo and impress! 🚀**

For detailed info, see README.md
