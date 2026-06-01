# RootPilot AI - Installation Guide 🚀

This guide will help you set up RootPilot AI on your local machine or using Docker.

---

# 📋 Requirements

Make sure these are installed before starting:

- Node.js 18+
- Python 3.9+
- pip
- npm or yarn
- Git (optional)
- Docker & Docker Compose (optional)

For AI features, you can also add an OpenAI API key.

---

# ⚙️ Local Installation

## 1. Open the Project

```bash
cd RootPilot
```

---

# 🔧 Backend Setup

## Create Virtual Environment

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

You should now see `(venv)` in your terminal.

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create `.env` file:

```bash
cp .env.example .env
```

Add your API key:

```env
OPENAI_API_KEY=your_api_key
FLASK_ENV=development
PORT=5000
FLASK_DEBUG=True
```

If you don’t have an API key, leave it empty. The app will still work using mock AI responses.

---

## Run Backend

```bash
python app.py
```

Backend will run on:

```text
http://localhost:5000
```

---

# 🎨 Frontend Setup

Open a new terminal:

```bash
cd frontend
npm install
```

---

## Create Frontend Environment File

```env
VITE_API_URL=http://localhost:5000/api
```

---

## Start Frontend

```bash
npm run dev
```

Frontend will run on:

```text
http://localhost:3000
```

---

# 🚀 Access the Dashboard

Open your browser and go to:

```text
http://localhost:3000
```

You should now see the RootPilot AI dashboard.

---

# 🧪 Testing the Application

Try these features:

- Monitor live metrics
- Simulate incidents
- View AI analysis
- Open AI Copilot chat
- Resolve incidents

---

# 🐳 Docker Installation

## Build & Run

```bash
docker-compose up --build
```

Or run in background:

```bash
docker-compose up -d
```

---

# 🌐 Docker URLs

Frontend:

```text
http://localhost:3000
```

Backend:

```text
http://localhost:5000
```

---

# 🛑 Stop Docker Services

```bash
docker-compose down
```

Remove volumes too:

```bash
docker-compose down -v
```

---

# ⚠️ Troubleshooting

## Port Already in Use

### Backend Port

```bash
# Linux/macOS
lsof -i :5000

# Windows
netstat -ano | findstr :5000
```

Kill the process or change the port.

---

## Frontend Port Conflict

Run on another port:

```bash
npm run dev -- --port 3001
```

---

## Module Not Found

Reinstall dependencies:

```bash
pip install -r requirements.txt --force-reinstall
```

or

```bash
npm install
```

---

## Docker Container Issues

Check logs:

```bash
docker-compose logs -f
```

Rebuild containers:

```bash
docker-compose up --build --force-recreate
```

---

# 🔐 Security Recommendations

Before deploying to production:

- Add authentication
- Use HTTPS
- Secure API keys
- Add rate limiting
- Validate inputs
- Restrict CORS origins

---

# 📁 Project Structure

```text
RootPilot/
├── backend/
├── frontend/
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

---

# 🛠️ Useful Commands

## Backend

```bash
python app.py
```

---

## Frontend

```bash
npm run dev
npm run build
```

---

## Docker

```bash
docker-compose ps
docker-compose logs
```

---

# ✅ Installation Checklist

- [ ] Backend running on port 5000
- [ ] Frontend running on port 3000
- [ ] Dashboard opens correctly
- [ ] Incidents can be simulated
- [ ] AI analysis working
- [ ] Chat assistant responding

---

# 🎉 Success

If everything works correctly:

- Backend → `http://localhost:5000`
- Frontend → `http://localhost:3000`

RootPilot AI is now ready to use 🚀