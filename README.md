## SEO-IA Dashboard

Full-stack SEO analytics platform that integrates Google Analytics 4, Google Search Console, and Google Gemini to surface actionable recommendations.

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- Google Cloud project with GA4 + Search Console access
- Google Gemini API key

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env   # create manually if copy blocked
flask db upgrade       # after configuring DATABASE_URL
flask run
```

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env   # create manually if copy blocked
npm run dev
```

### Key Features

- Google OAuth login with refresh-token storage
- GA4 traffic, top pages, and source analytics
- Search Console keyword, page, and indexing data
- Gemini-powered SEO recommendations with caching
- React dashboard using MUI + Recharts
- Export tools and refresh controls

### Environment Variables

Backend requires `SECRET_KEY`, `DATABASE_URL`, Google OAuth credentials, and `GEMINI_API_KEY`.  
Frontend needs `VITE_API_URL` (default `http://localhost:5000/api`) and `VITE_GOOGLE_CLIENT_ID`.

