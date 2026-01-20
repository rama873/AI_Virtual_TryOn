-- Virtual Try-On MVP Database Schema
-- Run this in your Supabase SQL Editor

-- =====================================================
-- TABLE: users
-- Stores anonymous user sessions
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_active_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for session lookups
CREATE INDEX IF NOT EXISTS idx_users_session_id ON users(session_id);

-- =====================================================
-- TABLE: images
-- Stores metadata for all uploaded/generated images
-- =====================================================
CREATE TABLE IF NOT EXISTS images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL CHECK (type IN ('user_photo', 'dress', 'result')),
    storage_path VARCHAR(500) NOT NULL,
    url VARCHAR(1000) NOT NULL,
    thumbnail_url VARCHAR(1000),
    width INTEGER,
    height INTEGER,
    size_bytes INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_images_user_id ON images(user_id);
CREATE INDEX IF NOT EXISTS idx_images_type ON images(type);

-- =====================================================
-- TABLE: generations
-- Stores try-on generation requests and results
-- =====================================================
CREATE TABLE IF NOT EXISTS generations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user_image_id UUID NOT NULL REFERENCES images(id),
    dress_image_id UUID NOT NULL REFERENCES images(id),
    result_image_id UUID REFERENCES images(id),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' 
        CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
    fit_preference VARCHAR(20) DEFAULT 'regular' 
        CHECK (fit_preference IN ('tight', 'regular', 'loose')),
    preserve_background BOOLEAN DEFAULT true,
    error_message TEXT,
    ai_provider VARCHAR(50) DEFAULT 'placeholder',
    processing_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_generations_user_id ON generations(user_id);
CREATE INDEX IF NOT EXISTS idx_generations_status ON generations(status);
CREATE INDEX IF NOT EXISTS idx_generations_created_at ON generations(created_at DESC);

-- =====================================================
-- TABLE: generation_metadata
-- Stores additional metadata about generation requests
-- =====================================================
CREATE TABLE IF NOT EXISTS generation_metadata (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    generation_id UUID UNIQUE NOT NULL REFERENCES generations(id) ON DELETE CASCADE,
    user_agent TEXT,
    ip_hash VARCHAR(64),
    device_type VARCHAR(20)
);

-- =====================================================
-- STORAGE BUCKETS
-- Run these commands to create the storage buckets
-- =====================================================

-- Create buckets (run in Supabase Dashboard > Storage)
-- INSERT INTO storage.buckets (id, name, public) VALUES ('user-photos', 'user-photos', true);
-- INSERT INTO storage.buckets (id, name, public) VALUES ('dress-images', 'dress-images', true);
-- INSERT INTO storage.buckets (id, name, public) VALUES ('results', 'results', true);
-- INSERT INTO storage.buckets (id, name, public) VALUES ('thumbnails', 'thumbnails', true);

-- OR use Supabase Dashboard to create these buckets with public access:
-- 1. user-photos
-- 2. dress-images
-- 3. results
-- 4. thumbnails

-- =====================================================
-- RLS POLICIES (Optional - for production)
-- =====================================================
-- Enable RLS on tables if needed
-- ALTER TABLE users ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE images ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE generations ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE generation_metadata ENABLE ROW LEVEL SECURITY;
