"""
Try-On Service
Handles virtual try-on generation logic.
Currently implements a placeholder that blends images.
Future: Integrate with AI providers like Replicate.
"""

from typing import Optional
from uuid import UUID
from datetime import datetime, timezone
import asyncio
import io
import time

from PIL import Image
from supabase import Client

from app.db.repositories import GenerationRepository, ImageRepository
from app.services.storage_service import StorageService
from app.models.generation import FitPreference, GenerationStatus
from app.models.image import ImageType
from app.config import settings


class TryOnService:
    """Service for virtual try-on generation."""
    
    def __init__(self, db: Client):
        self.db = db
        self.generation_repo = GenerationRepository(db)
        self.image_repo = ImageRepository(db)
        self.storage = StorageService(db)
    
    async def create_generation(
        self,
        user_id: UUID,
        user_image_id: UUID,
        dress_image_id: UUID,
        fit_preference: FitPreference = FitPreference.REGULAR,
        preserve_background: bool = True
    ) -> dict:
        """
        Create a new try-on generation request.
        
        Args:
            user_id: User's UUID
            user_image_id: UUID of the user's photo
            dress_image_id: UUID of the dress image
            fit_preference: How the clothing should fit
            preserve_background: Whether to keep original background
            
        Returns:
            Generation record
        """
        # Verify images exist
        user_image = await self.image_repo.get_by_id(user_image_id)
        dress_image = await self.image_repo.get_by_id(dress_image_id)
        
        if not user_image:
            raise ValueError("User image not found")
        if not dress_image:
            raise ValueError("Dress image not found")
        
        # Create generation record
        generation = await self.generation_repo.create(
            user_id=user_id,
            user_image_id=user_image_id,
            dress_image_id=dress_image_id,
            fit_preference=fit_preference.value,
            preserve_background=preserve_background
        )
        
        return generation
    
    async def process_generation(self, generation_id: UUID) -> dict:
        """
        Process a try-on generation.
        Uses placeholder blending for MVP.
        
        Args:
            generation_id: UUID of the generation to process
            
        Returns:
            Updated generation record
        """
        start_time = time.time()
        
        # Update status to processing
        await self.generation_repo.update_status(
            generation_id,
            status="processing",
            progress=10
        )
        
        try:
            # Get generation with images
            generation = await self.generation_repo.get_by_id(generation_id)
            if not generation:
                raise ValueError("Generation not found")
            
            # Simulate processing delay
            await asyncio.sleep(1)
            await self.generation_repo.update_status(generation_id, "processing", progress=30)
            
            # Get image data
            user_image = generation.get("user_image", {})
            dress_image = generation.get("dress_image", {})
            
            if not user_image or not dress_image:
                raise ValueError("Required images not found")
            
            await self.generation_repo.update_status(generation_id, "processing", progress=50)
            
            # Generate placeholder result
            result_bytes = await self._generate_placeholder_result(
                user_image.get("url"),
                dress_image.get("url"),
                generation.get("fit_preference", "regular")
            )
            
            await self.generation_repo.update_status(generation_id, "processing", progress=80)
            
            # Upload result image
            storage_path, result_url = await self.storage.upload_bytes(
                result_bytes,
                str(generation["user_id"]),
                ImageType.RESULT,
                filename="result.jpg"
            )
            
            # Create thumbnail
            thumb_bytes = await self._create_thumbnail(result_bytes)
            _, thumb_url = await self.storage.upload_thumbnail(
                thumb_bytes,
                str(generation["user_id"])
            )
            
            # Save result image to database
            result_image = await self.image_repo.create(
                user_id=UUID(generation["user_id"]),
                image_type=ImageType.RESULT.value,
                storage_path=storage_path,
                url=result_url,
                thumbnail_url=thumb_url,
                size_bytes=len(result_bytes)
            )
            
            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)
            
            # Update generation as completed
            updated = await self.generation_repo.update_status(
                generation_id,
                status="completed",
                progress=100,
                result_image_id=UUID(result_image["id"]),
                processing_time_ms=processing_time_ms
            )
            
            return updated
            
        except Exception as e:
            # Update as failed
            await self.generation_repo.update_status(
                generation_id,
                status="failed",
                error_message=str(e)
            )
            raise
    
    async def _generate_placeholder_result(
        self,
        user_image_url: str,
        dress_image_url: str,
        fit_preference: str
    ) -> bytes:
        """
        Generate a virtual try-on result.
        Switches between real Google GenAI and Mock based on configuration.
        """
        import httpx
        import os
        from dotenv import load_dotenv
        import google.generativeai as genai
        
        # Load environment variables from .env file
        load_dotenv()
        
        # ---------------------------------------------------------
        # MOCK CONFIGURATION
        # Set to True to save costs/credits during development
        USE_MOCK_AI = False  # Disabled - Using real AI generation
        # ---------------------------------------------------------
        
        if USE_MOCK_AI:
            print("🎨 using MOCK AI generation (Simulated)")
            # Simulate networking delay usually seen with AI
            await asyncio.sleep(2)
            return await self._fallback_blend(
                user_image_url, 
                dress_image_url, 
                fit_preference,
                watermark_text="MOCK AI GENERATION"
            )

        # Configure GenAI (matching check_AI_API.py setup)
        api_key = os.getenv("ENCRYPTION_KEY")
        ip_address = os.getenv("IP_ADDRESS")
        
        print(f"🔧 [AI Config] API Key present: {bool(api_key)}, IP Address: {ip_address}")
        
        if not api_key:
            print("❌ [AI Config] Warning: ENCRYPTION_KEY not set. Falling back to simple blend.")
            return await self._fallback_blend(user_image_url, dress_image_url, fit_preference)
            
        try:
            # Configure with proxy (matching check_AI_API.py)
            print(f"🔧 [AI Config] Configuring GenAI with transport='rest', endpoint: http://{ip_address}")
            genai.configure(
                api_key=api_key,
                transport='rest',
                client_options={'api_endpoint': f"http://{ip_address}"} if ip_address else None
            )
            print("✅ [AI Config] GenAI configured successfully")
            
            print(f"📥 [Image Download] Downloading user image from: {user_image_url[:50]}...")
            async with httpx.AsyncClient() as client:
                # Download user image
                user_response = await client.get(user_image_url)
                print(f"📥 [Image Download] User image response status: {user_response.status_code}, size: {len(user_response.content)} bytes")
                user_img = Image.open(io.BytesIO(user_response.content))
                print(f"📥 [Image Download] User image loaded: {user_img.size}, mode: {user_img.mode}")
                
                # Download dress image
                print(f"📥 [Image Download] Downloading dress image from: {dress_image_url[:50]}...")
                dress_response = await client.get(dress_image_url)
                print(f"📥 [Image Download] Dress image response status: {dress_response.status_code}, size: {len(dress_response.content)} bytes")
                dress_img = Image.open(io.BytesIO(dress_response.content))
                print(f"📥 [Image Download] Dress image loaded: {dress_img.size}, mode: {dress_img.mode}")
            
            # Use a model that supports image generation (matching check_AI_API.py)
            print("🤖 [AI Model] Initializing model: gemini-3-pro-image")
            model = genai.GenerativeModel('gemini-3-pro-image')
            print("✅ [AI Model] Model initialized successfully")
            
            # Enhanced prompt with clothing type detection and professional quality
            prompt = (
                f"You are given two images:\n"
                f"- IMAGE 1 (Reference Person): A photo of a person. Preserve their exact identity, facial features, "
                f"skin tone, body shape, and pose.\n"
                f"- IMAGE 2 (Target Clothing): The clothing item to virtually dress the person in.\n\n"
                
                f"TASK: Generate a photorealistic virtual try-on image.\n\n"
                
                f"FRAMING RULES (CRITICAL):\n"
                f"- ALWAYS include the person's FULL FACE and HEAD in the image. NEVER crop or cut off the face.\n"
                f"- If the clothing is a TOP (shirt, blouse, t-shirt, jacket, sweater, crop top): "
                f"Frame from head to waist/hips, showing full face and how the top fits.\n"
                f"- If the clothing is BOTTOMS (pants, jeans, skirt, shorts, trousers): "
                f"Frame full body from head to feet.\n"
                f"- If the clothing is a DRESS or FULL OUTFIT: Frame full body from head to feet.\n\n"
                
                f"FIT PREFERENCE: The clothing should fit '{fit_preference}' on the person's body.\n\n"
                
                f"BACKGROUND & LIGHTING:\n"
                f"- Replace the original background with a clean, professional studio backdrop.\n"
                f"- Use a soft gradient background (light gray, off-white, or subtle warm tones).\n"
                f"- Apply professional fashion photography lighting: soft key light, fill light, and rim light.\n"
                f"- Ensure the person is well-lit with flattering, even illumination that highlights the clothing.\n"
                f"- Add subtle shadows on the ground/backdrop for depth and realism.\n\n"
                
                f"QUALITY REQUIREMENTS:\n"
                f"- Natural fabric draping and realistic wrinkles/folds based on body contours\n"
                f"- Accurate shadows where clothing meets skin and body curves\n"
                f"- High-resolution, sharp details on fabric texture and patterns\n"
                f"- Seamless blend between skin and clothing edges\n"
                f"- Color accuracy matching the exact colors from the clothing image\n\n"
                
                f"IDENTITY PRESERVATION (CRITICAL):\n"
                f"- The person MUST look exactly like themselves - same face, same expression, same body proportions.\n"
                f"- Preserve facial features, skin tone, hair style, and overall appearance.\n"
                f"- Only the clothing and background change.\n\n"
                
                f"Output ONLY the final high-quality image, no text or explanations."
            )
            
            print(f"📝 [AI Prompt] Prompt length: {len(prompt)} characters")
            print(f"📝 [AI Prompt] Fit preference: {fit_preference}")
            
            # Generate content with text and images
            print("🚀 [AI Generation] Sending request to AI model...")
            print(f"🚀 [AI Generation] Inputs: prompt + user_img ({user_img.size}) + dress_img ({dress_img.size})")
            response = model.generate_content([prompt, user_img, dress_img])
            print("✅ [AI Generation] Response received from AI model")
            
            # Log response structure for debugging
            print(f"📊 [AI Response] Response type: {type(response)}")
            print(f"📊 [AI Response] Has candidates: {hasattr(response, 'candidates')}")
            if hasattr(response, 'candidates'):
                print(f"📊 [AI Response] Number of candidates: {len(response.candidates) if response.candidates else 0}")
            print(f"[AI Response] Has parts: {hasattr(response, 'parts')}")
            # NOTE: Don't access response.text when response contains image data - it throws ValueError
            
            # Extract image from response
            if hasattr(response, 'candidates') and response.candidates:
                print(f"📊 [AI Response] Checking candidates[0].content.parts...")
                part = response.candidates[0].content.parts[0]
                print(f"📊 [AI Response] Part type: {type(part)}")
                print(f"📊 [AI Response] Has inline_data: {hasattr(part, 'inline_data')}")
                if hasattr(part, 'inline_data'):
                    print(f"📊 [AI Response] inline_data has data: {hasattr(part.inline_data, 'data')}")
                    if hasattr(part.inline_data, 'mime_type'):
                        print(f"📊 [AI Response] mime_type: {part.inline_data.mime_type}")
                if hasattr(part, 'inline_data') and hasattr(part.inline_data, 'data'):
                    print(f"✅ [AI Response] Found image data! Size: {len(part.inline_data.data)} bytes")
                    return part.inline_data.data
            
            if hasattr(response, 'parts') and response.parts and hasattr(response.parts[0], 'image'):
                print("✅ [AI Response] Found image in response.parts[0].image")
                # Convert PIL image to bytes
                output = io.BytesIO()
                response.parts[0].image.save(output, format='JPEG', quality=95)
                return output.getvalue()
                
            print("❌ [AI Response] No image found in AI response structure")
            raise ValueError("No image found in AI response")
            
        except Exception as e:
            print(f"❌ [AI Generation] FAILED with error: {type(e).__name__}: {e}")
            import traceback
            print(f"❌ [AI Generation] Traceback:\n{traceback.format_exc()}")
            print("🔄 [AI Generation] Falling back to blend...")
            return await self._fallback_blend(user_image_url, dress_image_url, fit_preference)

    async def _fallback_blend(
        self, 
        user_image_url: str, 
        dress_image_url: str, 
        fit_preference: str,
        watermark_text: str = "AI Generation Failed - Fallback"
    ) -> bytes:
        """Original blending logic as fallback or mock"""
        import httpx
        
        async with httpx.AsyncClient() as client:
            user_response = await client.get(user_image_url)
            user_img = Image.open(io.BytesIO(user_response.content))
            dress_response = await client.get(dress_image_url)
            dress_img = Image.open(io.BytesIO(dress_response.content))
        
        if user_img.mode != 'RGB':
            user_img = user_img.convert('RGB')
        if dress_img.mode != 'RGB':
            dress_img = dress_img.convert('RGB')
            
        user_width, user_height = user_img.size
        dress_img = dress_img.resize((user_width, user_height), Image.Resampling.LANCZOS)
        
        blend_ratios = {"tight": 0.4, "regular": 0.3, "loose": 0.25}
        alpha = blend_ratios.get(fit_preference, 0.3)
        
        result = Image.blend(user_img, dress_img, alpha)
        
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(result)
        
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
            
        text_bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        x = (user_width - text_width) // 2
        y = user_height - 40
        
        draw.text((x+2, y+2), watermark_text, fill=(0, 0, 0, 128), font=font)
        draw.text((x, y), watermark_text, fill=(255, 255, 255), font=font)
        
        output = io.BytesIO()
        result.save(output, format='JPEG', quality=90)
        return output.getvalue()
    
    async def _create_thumbnail(self, image_bytes: bytes) -> bytes:
        """Create a thumbnail from image bytes."""
        img = Image.open(io.BytesIO(image_bytes))
        img.thumbnail((256, 256), Image.Resampling.LANCZOS)
        
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85)
        return output.getvalue()
    
    async def get_generation(self, generation_id: UUID) -> Optional[dict]:
        """Get a generation by ID."""
        return await self.generation_repo.get_by_id(generation_id)
    
    async def regenerate(self, generation_id: UUID) -> dict:
        """
        Regenerate using the same inputs as an existing generation.
        
        Args:
            generation_id: UUID of the original generation
            
        Returns:
            New generation record
        """
        # Get original generation
        original = await self.generation_repo.get_by_id(generation_id)
        if not original:
            raise ValueError("Original generation not found")
        
        # Create new generation with same inputs
        new_generation = await self.generation_repo.create(
            user_id=UUID(original["user_id"]),
            user_image_id=UUID(original["user_image_id"]),
            dress_image_id=UUID(original["dress_image_id"]),
            fit_preference=original["fit_preference"],
            preserve_background=original["preserve_background"]
        )
        
        return new_generation
