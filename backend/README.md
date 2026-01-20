# Virtual Try-On MVP - Backend

A FastAPI backend for virtual clothing try-on with Supabase integration.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example env file and fill in your Supabase credentials:

```bash
cp .env.example .env
```

Edit `.env` with your Supabase details:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

### 3. Setup Supabase Database

1. Go to your Supabase Dashboard → SQL Editor
2. Run the contents of `database/schema.sql`
3. Go to Storage and create these buckets with public access:
   - `user-photos`
   - `dress-images`
   - `results`
   - `thumbnails`

### 4. Run the Server

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Or:
```bash
python -m app.main
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔗 API Endpoints

### Base URL: `/api/v1`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/images/upload` | Upload an image |
| POST | `/tryon/generate` | Generate try-on |
| GET | `/tryon/{id}` | Get generation status |
| POST | `/tryon/{id}/regenerate` | Regenerate |
| GET | `/history` | Get user history |
| DELETE | `/history/{id}` | Delete history item |

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI entry
│   ├── config.py            # Settings
│   ├── api/v1/              # API endpoints
│   ├── models/              # Pydantic models
│   ├── services/            # Business logic
│   └── db/                  # Database layer
├── database/
│   └── schema.sql           # SQL schema
├── requirements.txt
└── .env.example
```

## 🔧 Tech Stack

- **FastAPI** - Modern Python web framework
- **Supabase** - PostgreSQL + Storage
- **Pydantic** - Data validation
- **Pillow** - Image processing
