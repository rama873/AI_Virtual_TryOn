# Virtual Try-On MVP - Project Overview

## 🎯 What is This Project?

This is an **AI-powered Virtual Try-On Web Application** that allows users to upload their photo and a dress image to generate a realistic visualization of how they would look wearing that dress. The application uses AI to preserve the user's identity and body shape while seamlessly fitting the chosen dress onto their image.

## 🌟 Key Features

- **Instant Virtual Try-On**: Upload a photo of yourself and a dress to see yourself wearing it
- **Photorealistic Results**: AI-generated images that preserve your facial features and body proportions
- **Fit Preferences**: Choose between tight, regular, or loose fit for the dress
- **History Tracking**: View and revisit your previous try-on generations
- **Modern UI/UX**: Beautiful, responsive design with smooth animations and glassmorphism effects
- **Privacy-Focused**: Session-based user tracking with secure image storage

---

## 🏗️ Architecture Overview

This is a **full-stack web application** built with modern technologies:

```
┌─────────────────────────────────────────────────────────┐
│                       FRONTEND                          │
│              Next.js 14 + TypeScript                    │
│         (React Components, Pages, UI Logic)             │
└───────────────┬─────────────────────────────────────────┘
                │ HTTP Requests (REST API)
                │
┌───────────────▼─────────────────────────────────────────┐
│                       BACKEND                           │
│                  Python FastAPI                         │
│    (API Endpoints, Business Logic, AI Integration)      │
└───────────┬───────────────────┬─────────────────────────┘
            │                   │
            │ Database          │ File Storage
            │ Queries           │ (Images)
            │                   │
┌───────────▼─────────┐ ┌───────▼─────────────────────────┐
│    SUPABASE DB      │ │   SUPABASE STORAGE              │
│   PostgreSQL        │ │   (Image Buckets)               │
│  (Users, Images,    │ │   - user-photos                 │
│   Generations)      │ │   - dress-images                │
└─────────────────────┘ │   - results                     │
                        │   - thumbnails                   │
                        └──────────────────────────────────┘
```

---

## 🔧 Technology Stack

### Frontend
| Technology | Purpose |
|------------|---------|
| **Next.js 14** | React framework with App Router for server-side rendering |
| **TypeScript** | Type safety and better developer experience |
| **Vanilla CSS** | Custom styling with CSS variables for maximum control |
| **Framer Motion** | Smooth animations and transitions |
| **Lucide React** | Modern icon library |

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.11+** | Backend runtime |
| **FastAPI** | High-performance API framework with automatic docs |
| **Pydantic** | Data validation and serialization |
| **Python-multipart** | Handling file uploads |

### Database & Storage
| Technology | Purpose |
|------------|---------|
| **Supabase** | PostgreSQL database + file storage + authentication |
| **PostgreSQL** | Relational database for structured data |
| **Supabase Storage** | Object storage for images with CDN |

### AI Integration (Placeholder)
Currently uses a placeholder for AI generation. Can be integrated with:
- **Replicate API** (e.g., virtual try-on models)
- **Custom AI Models** (hosted separately)

---

## 📁 Project Structure

```
AI virtual_TryOn/
│
├── virtual-tryon/                    # FRONTEND (Next.js)
│   ├── src/
│   │   ├── app/                      # Next.js App Router pages
│   │   │   ├── page.tsx              # Landing page
│   │   │   ├── studio/page.tsx       # Try-On Studio
│   │   │   ├── result/page.tsx       # Result display
│   │   │   └── faq/page.tsx          # FAQ page
│   │   │
│   │   ├── components/               # React components
│   │   │   ├── ui/                   # Base UI components
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Modal.tsx
│   │   │   │   ├── ProgressBar.tsx
│   │   │   │   ├── Skeleton.tsx
│   │   │   │   └── Toast.tsx
│   │   │   │
│   │   │   ├── layout/               # Layout components
│   │   │   │   ├── Navbar.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   └── Container.tsx
│   │   │   │
│   │   │   ├── upload/               # Upload components
│   │   │   │   ├── ImageUploader.tsx
│   │   │   │   ├── UploadPreview.tsx
│   │   │   │   └── UploadGuidelines.tsx
│   │   │   │
│   │   │   ├── tryon/                # Try-on specific
│   │   │   │   ├── TryOnCanvas.tsx
│   │   │   │   ├── BeforeAfter.tsx
│   │   │   │   ├── FitSelector.tsx
│   │   │   │   └── GeneratingLoader.tsx
│   │   │   │
│   │   │   └── history/              # History components
│   │   │       ├── HistoryGallery.tsx
│   │   │       └── HistoryCard.tsx
│   │   │
│   │   ├── hooks/                    # Custom React hooks
│   │   │   ├── useImageUpload.ts
│   │   │   ├── useTryOn.ts
│   │   │   └── useLocalHistory.ts
│   │   │
│   │   ├── lib/                      # Utilities
│   │   │   ├── api.ts                # API client
│   │   │   ├── supabase.ts           # Supabase client
│   │   │   └── utils.ts
│   │   │
│   │   └── styles/                   # Global styles
│   │       ├── globals.css
│   │       └── animations.css
│   │
│   ├── package.json
│   └── next.config.js
│
├── backend/                          # BACKEND (Python FastAPI)
│   ├── app/
│   │   ├── main.py                   # FastAPI app entry point
│   │   ├── config.py                 # Settings & environment variables
│   │   │
│   │   ├── api/                      # API endpoints
│   │   │   ├── deps.py               # Dependencies (DB, Auth)
│   │   │   └── v1/
│   │   │       ├── router.py         # Main API router
│   │   │       ├── tryon.py          # Try-on endpoints
│   │   │       ├── images.py         # Image upload endpoints
│   │   │       └── history.py        # History endpoints
│   │   │
│   │   ├── models/                   # Pydantic models
│   │   │   ├── image.py
│   │   │   ├── generation.py
│   │   │   └── common.py
│   │   │
│   │   ├── services/                 # Business logic
│   │   │   ├── tryon_service.py      # AI integration
│   │   │   ├── image_service.py      # Image processing
│   │   │   └── storage_service.py    # Supabase storage
│   │   │
│   │   ├── db/                       # Database layer
│   │   │   ├── supabase.py           # Supabase client
│   │   │   └── repositories/
│   │   │       ├── user_repo.py
│   │   │       ├── image_repo.py
│   │   │       └── generation_repo.py
│   │   │
│   │   └── utils/
│   │       ├── image_utils.py        # Resize, compress
│   │       └── validators.py
│   │
│   ├── database/
│   │   └── schema.sql                # Database schema
│   │
│   ├── requirements.txt
│   ├── .env
│   └── README.md
│
└── PROJECT_OVERVIEW.md               # This file
```

---

## 🎨 Core Components Explained

### 1. Frontend Components

#### **Pages**
- **Landing Page (`/`)**: Hero section with call-to-action, "How It Works" section, gallery showcase
- **Try-On Studio (`/studio`)**: Main workspace where users upload photos and dresses
- **Result Page (`/result`)**: Displays before/after comparison with download/share options
- **FAQ Page (`/faq`)**: Frequently asked questions with accordion UI

#### **UI Components**
- **ImageUploader**: Drag-and-drop file upload with preview
- **ProgressBar**: Animated progress indicator during AI generation
- **BeforeAfter**: Interactive slider to compare original vs try-on result
- **FitSelector**: Radio buttons for tight/regular/loose fit preferences
- **HistoryGallery**: Grid of past try-on generations
- **Toast**: Notification system for success/error messages

#### **Custom Hooks**
- **useImageUpload**: Handles image selection, validation, and compression
- **useTryOn**: Manages try-on generation state and API calls
- **useLocalHistory**: Browser local storage for recent generations

### 2. Backend Components

#### **API Endpoints**

##### Try-On Generation
- `POST /api/v1/tryon/generate` - Create new try-on generation
- `GET /api/v1/tryon/{id}` - Get generation status/result
- `POST /api/v1/tryon/{id}/regenerate` - Regenerate with same inputs

##### Image Management
- `POST /api/v1/images/upload` - Upload and store images

##### History
- `GET /api/v1/history` - Get user's generation history
- `DELETE /api/v1/history/{id}` - Delete history item

##### Health
- `GET /api/v1/health` - Health check endpoint

#### **Services**
- **tryon_service.py**: Integrates with AI provider for virtual try-on generation
- **image_service.py**: Handles image processing (resize, compress, validate)
- **storage_service.py**: Manages Supabase storage operations

#### **Repositories**
- **user_repo.py**: User CRUD operations
- **image_repo.py**: Image metadata management
- **generation_repo.py**: Try-on generation tracking

---

## 🗄️ Database Schema

### Tables

#### **users**
Tracks anonymous users via session ID
- `id` (UUID, Primary Key)
- `session_id` (VARCHAR, Unique)
- `created_at`, `last_active_at` (Timestamps)

#### **images**
Stores all uploaded images
- `id` (UUID, Primary Key)
- `user_id` (Foreign Key → users)
- `type` (user_photo | dress | result)
- `storage_path`, `url`, `thumbnail_url`
- `width`, `height`, `size_bytes`
- `created_at`

#### **generations**
Tracks all try-on generations
- `id` (UUID, Primary Key)
- `user_id` (Foreign Key → users)
- `user_image_id`, `dress_image_id`, `result_image_id` (Foreign Keys → images)
- `status` (pending | processing | completed | failed)
- `progress` (0-100)
- `fit_preference` (tight | regular | loose)
- `preserve_background` (Boolean)
- `ai_provider`, `ai_request_id`
- `processing_time_ms`
- `created_at`, `started_at`, `completed_at`

#### **generation_metadata**
Analytics metadata
- `generation_id` (Foreign Key → generations)
- `user_agent`, `ip_hash`, `device_type`, `referrer`

---

## 💾 Supabase Storage Buckets

| Bucket Name | Purpose | Access Level |
|-------------|---------|--------------|
| `user-photos` | User uploaded photos | Private |
| `dress-images` | Dress/garment images | Private |
| `results` | Generated try-on results | Private |
| `thumbnails` | Compressed preview images | Private |

---

## 🔄 User Flow

1. **Landing** → User lands on homepage and clicks "Start Your Try-On"
2. **Upload** → User uploads their full-body photo and dress image
3. **Configure** → User selects fit preference (tight/regular/loose)
4. **Generate** → Click "Generate Try-On" button
5. **Processing** → Backend receives images, stores them, calls AI service
6. **Result** → User sees before/after comparison with slider
7. **Action** → User can download, regenerate, or try another dress

---

## 🎨 Design System

### Color Palette
- **Primary**: Rose gold/pink (`#e11d48`) - Fashion-forward, elegant
- **Accent**: Luxe purple (`#8b5cf6`) - Premium feel
- **Neutral**: Warm grays - Clean, modern
- **Gradients**: Hero gradients, card glassmorphism

### Typography
- **Headings**: Outfit (modern, geometric)
- **Body**: Inter (readable, professional)

### Animations
- Page transitions with fade + slide
- Hover effects with scale + shadow
- Pulse border on drag-and-drop
- Gradient shimmer on progress bars
- Confetti on result reveal

---

## 🔐 Environment Variables

### Backend (`.env`)
```env
# Supabase Configuration
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_ROLE_KEY=xxx

# AI Provider (Future)
AI_PROVIDER=placeholder
REPLICATE_API_KEY=xxx

# App Settings
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_SIZE_MB=10
THUMBNAIL_SIZE=200
```

### Frontend (`.env.local`)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=xxx
NEXT_PUBLIC_SUPABASE_ANON_KEY=xxx
```

---

## 🚀 How to Run

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- Supabase account (for database and storage)

### Frontend
```bash
cd virtual-tryon
npm install
npm run dev
# Opens at http://localhost:3000
```

### Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

---

## 🧪 Testing & Verification

### Automated Tests
- API tests: `pytest tests/` (backend)
- Component tests: `npm test` (frontend)

### Manual Verification
1. Navigate through all pages
2. Test image upload with drag & drop
3. Verify mobile responsiveness
4. Test generation flow end-to-end
5. Check Supabase dashboard for data persistence

---

## 📈 Implementation Phases

1. **Phase 1**: Project structure setup (Next.js + FastAPI)
2. **Phase 2**: Supabase database schema and storage buckets
3. **Phase 3**: Backend API endpoints with placeholder AI
4. **Phase 4**: Frontend pages and components
5. **Phase 5**: Integration and testing
6. **Phase 6**: AI model integration (future)

---

## 🎯 Current Status

✅ **Completed**:
- Project structure setup
- Database schema defined
- Frontend UI components created
- Backend API endpoints implemented
- Supabase integration configured

🚧 **In Progress**:
- AI service integration (currently placeholder)
- Full end-to-end testing

📋 **Planned**:
- Real AI model integration (Replicate or custom)
- User authentication
- Payment integration
- Performance optimization
- Production deployment

---

## 🔮 Future Enhancements

- **Authentication**: Replace session-based tracking with full user accounts
- **AI Models**: Integrate with Replicate API or custom-trained models
- **Multi-garment**: Support for shirts, pants, accessories
- **Body Pose**: Allow different poses and angles
- **Social Sharing**: One-click share to social media
- **E-commerce**: Direct links to purchase the dresses
- **Analytics**: Track user behavior and popular styles

---

## 📚 Key Technologies & Libraries

### Frontend Dependencies
```json
{
  "next": "14.x",
  "react": "18.x",
  "framer-motion": "^11.x",
  "lucide-react": "^0.x",
  "@supabase/supabase-js": "^2.x"
}
```

### Backend Dependencies
```txt
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
python-multipart>=0.0.6
pydantic>=2.5.0
pydantic-settings>=2.1.0
supabase>=2.3.0
pillow>=10.2.0
```

---

## 📞 Support & Documentation

- **API Documentation**: Available at `http://localhost:8000/docs` when backend is running (FastAPI auto-generates interactive Swagger docs)
- **Component Storybook**: Can be added for UI component documentation
- **Database Schema**: See `backend/database/schema.sql`

---

## 🎓 Learning Resources

If you're new to this stack:
- **Next.js**: [nextjs.org/docs](https://nextjs.org/docs)
- **FastAPI**: [fastapi.tiangolo.com](https://fastapi.tiangolo.com)
- **Supabase**: [supabase.com/docs](https://supabase.com/docs)
- **TypeScript**: [typescriptlang.org](https://www.typescriptlang.org)

---

## ⚠️ Important Notes

1. **AI Integration**: Currently uses placeholder AI. Real virtual try-on requires integration with services like Replicate or custom models
2. **Privacy**: Images are stored securely in Supabase with private access
3. **Costs**: Supabase has free tier; AI APIs may have usage costs
4. **Performance**: Image compression is done client-side before upload to reduce bandwidth

---

**Created**: January 2026  
**Version**: 1.0.0 (MVP)  
**Status**: Development  
