# RootPilot AI 🚀

RootPilot AI is an AI-powered platform built for SRE and DevOps teams to monitor infrastructure, detect incidents, identify root causes, and get instant remediation suggestions.

It provides real-time monitoring, AI-based analysis, incident management, and an interactive dashboard to help teams resolve production issues faster.

---
## Created :
Praneeth P
Vidyashree G

## ✨ Features

### 🔍 Real-Time Monitoring
- Live infrastructure metrics like CPU, Memory, Latency, and Error Rate
- Service health monitoring
- Multi-service support
- External log and metrics ingestion

### 🤖 AI-Powered Analysis
- Automatic incident detection
- AI-generated root cause analysis
- Confidence-based recommendations
- AI troubleshooting assistant

### 🚨 Incident Management
- Real-time incident feed
- Severity classification
- Incident timeline tracking
- One-click incident resolution

### 📊 Dashboard
- Clean modern UI
- Interactive charts and graphs
- Responsive design
- Smooth animations and alerts

### 🎬 Incident Simulation
- Built-in incident scenarios
- Realistic logs and metrics generation
- Useful for demos and testing

### 💬 AI Chat Assistant
- Conversational SRE assistant
- Context-aware troubleshooting
- Real-time debugging help

---

# 🏗️ Architecture

```text
RootPilot AI
├── Frontend (React + Vite)
├── Backend (Flask + Python)
├── AI Analysis Engine
└── SQLite Database
```

---

# 🚀 Getting Started

## Prerequisites

Make sure you have:

- Node.js 18+
- Python 3.9+
- OpenAI API Key (optional)

---

# ⚙️ Backend Setup

```bash
cd backend

python -m venv venv
```

### Activate Environment

#### Windows
```bash
venv\Scripts\activate
```

#### Linux/macOS
```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Create Environment File

```bash
cp .env.example .env
```

Add your OpenAI API key inside `.env`

```env
OPENAI_API_KEY=your_api_key
```

---

# 🎨 Frontend Setup

```bash
cd frontend

npm install
```

Create `.env`

```env
VITE_API_URL=http://localhost:5000/api
```

---

# ▶️ Run the Project

## Start Backend

```bash
cd backend
python app.py
```

Backend will run on:

```text
http://localhost:5000
```

---

## Start Frontend

```bash
cd frontend
npm run dev
```

Frontend will run on:

```text
http://localhost:3000
```

---

# 🐳 Docker Support

Run the project using Docker Compose:

```bash
docker-compose up -d
```

---

# 📡 API Endpoints

## Metrics
- `GET /api/metrics/current`
- `GET /api/metrics/history`
- `GET /api/metrics/services`

## Incidents
- `GET /api/incidents`
- `GET /api/incidents/active`
- `POST /api/incidents/simulate`
- `POST /api/incidents/<id>/resolve`

## AI
- `GET /api/ai/analyze/<id>`
- `POST /api/ai/chat`
- `GET /api/ai/recommendations`

---

# 📁 Project Structure

```text
RootPilot/
├── backend/
│   ├── app.py
│   ├── routes/
│   ├── services/
│   └── models/
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── pages/
│   └── services/
│
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

---

# 🛠️ Tech Stack

## Frontend
- React
- Vite
- Tailwind CSS
- Framer Motion
- Recharts

## Backend
- Flask
- Python
- OpenAI API
- SQLite

## DevOps
- Docker
- Docker Compose

---

# 🏆 Highlights

- AI-powered incident analysis
- Real-time monitoring dashboard
- Interactive charts and alerts
- Incident simulation support
- AI troubleshooting assistant
- Modern SaaS-style UI

---

# 🔐 Future Improvements

- Authentication & RBAC
- PostgreSQL support
- Slack/PagerDuty integration
- Prometheus & Grafana integration
- ML-based incident prediction

---

# 🤝 Contributing

1. Fork the repository
2. Create a feature branch

```bash
git checkout -b feature-name
```

3. Commit your changes

```bash
git commit -m "Added new feature"
```

4. Push to your branch

```bash
git push origin feature-name
```

5. Open a Pull Request

---


# 🚀 RootPilot AI

Built to help SRE and DevOps teams detect, analyze, and resolve incidents faster using AI.
