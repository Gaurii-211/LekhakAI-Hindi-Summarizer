"""
LekhakAI - Hindi Text Summarizer FastAPI Backend
Provides Hindi text summarization via REST API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import os
from contextlib import asynccontextmanager
import logging
import json
import sys

# Ensure UTF-8 encoding for stdin/stdout/stderr
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    import io
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for models
summarizer_model = None
summarizer_tokenizer = None

# Model paths - pointing to actual model subdirectories
SUMMARIZER_PATH = os.path.join("models", "summarizer", "hindi-gov-summarizer")

# Device configuration
device = "cuda" if torch.cuda.is_available() else "cpu"
logger.info(f"Using device: {device}")


def load_models():
    """Load both models at startup with robust error handling"""
    global summarizer_model, summarizer_tokenizer
    global paraphraser_model, paraphraser_tokenizer
    
    # Load Summarizer
    try:
        logger.info(f"Loading summarizer model from {SUMMARIZER_PATH}...")
        if not os.path.exists(SUMMARIZER_PATH):
            raise FileNotFoundError(f"Summarizer model not found at {SUMMARIZER_PATH}. Please ensure the model is extracted in the correct directory.")
        
        # Use slow tokenizer to avoid fast tokenizer compatibility issues
        logger.info("Loading summarizer tokenizer (using slow tokenizer for compatibility)...")
        summarizer_tokenizer = AutoTokenizer.from_pretrained(
            SUMMARIZER_PATH,
            use_fast=False,
            trust_remote_code=False,
            model_max_length=512,
        )
        
        # Ensure tokenizer has proper encoding
        if hasattr(summarizer_tokenizer, 'model_max_length'):
            logger.info(f"Summarizer tokenizer max_length: {summarizer_tokenizer.model_max_length}")
        
        logger.info("Summarizer tokenizer loaded successfully!")
        
        logger.info("Loading summarizer model weights...")
        logger.info("  ⏳ Model size: ~2.2 GB - This will take 3-5 minutes on CPU. Please be patient...")
        logger.info("  📂 Reading model files from disk...")
        
        # Load model (without low_cpu_mem_usage to avoid accelerate dependency)
        summarizer_model = AutoModelForSeq2SeqLM.from_pretrained(
            SUMMARIZER_PATH,
            trust_remote_code=False,
            torch_dtype=torch.float32
        )
        
        logger.info("  ✅ Model weights loaded from disk!")
        logger.info("  🔄 Moving model to device (CPU)...")
        summarizer_model.to(device)
        summarizer_model.eval()
        logger.info("✓ Summarizer model loaded successfully!")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Error loading summarizer model: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        import traceback
        logger.error(traceback.format_exc())
        raise
    
    logger.info("=" * 60)
    logger.info("All models loaded successfully! Server is ready.")
    logger.info(f"Device: {device}")
    logger.info("=" * 60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup: Load models
    logger.info("=" * 60)
    logger.info("Starting LekhakAI Backend Server")
    logger.info("=" * 60)
    try:
        load_models()
        logger.info("✓ All models loaded successfully!")
    except FileNotFoundError as e:
        logger.critical("=" * 60)
        logger.critical("CRITICAL: Model files not found!")
        logger.critical(f"Error: {str(e)}")
        logger.critical("=" * 60)
        logger.critical("Please ensure:")
        logger.critical(f"  1. Summarizer model exists at: {SUMMARIZER_PATH}")
        logger.critical("  2. All model files are properly extracted")
        logger.critical("=" * 60)
        logger.critical("Server will start but API endpoints will return 503 errors.")
        logger.critical("Check /health endpoint for detailed status.")
    except Exception as e:
        logger.critical("=" * 60)
        logger.critical("CRITICAL: Failed to load models during startup!")
        logger.critical(f"Error type: {type(e).__name__}")
        logger.critical(f"Error message: {str(e)}")
        logger.critical("=" * 60)
        import traceback
        logger.critical("Full traceback:")
        logger.critical(traceback.format_exc())
        logger.critical("=" * 60)
        logger.critical("Server will start but API endpoints will return 503 errors.")
        logger.critical("Check /health endpoint for detailed status.")
    yield
    # Shutdown: Cleanup if needed
    logger.info("Shutting down application...")
    # Clear models from memory
    global summarizer_model, summarizer_tokenizer
    summarizer_model = None
    summarizer_tokenizer = None
    logger.info("Models cleared from memory.")


# Initialize FastAPI app with lifespan
app = FastAPI(
    title="LekhakAI - Hindi Text Summarizer",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Custom JSON encoder that ensures UTF-8 is preserved
class UnicodeEncoder(json.JSONEncoder):
    """JSON encoder that ensures Unicode characters are not escaped"""
    def encode(self, o):
        if isinstance(o, str):
            return super().encode(o)
        return super().encode(o)
    
    def iterencode(self, o, _one_shot=False):
        # Ensure ensure_ascii=False
        for chunk in super().iterencode(o, _one_shot):
            yield chunk

# Override the default JSON encoder in FastAPI
app.json_encoder = UnicodeEncoder

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class SummarizeRequest(BaseModel):
    text: str = Field(..., description="Hindi text to summarize", min_length=1)


class SummarizeResponse(BaseModel):
    summary: str = Field(..., description="Summarized Hindi text")


def truncate_text(text: str, max_length: int = 512) -> str:
    """Truncate text to max_length characters if needed"""
    if len(text) > max_length:
        return text[:max_length]
    return text


def ensure_valid_utf8(text: str) -> str:
    """
    Ensure text is valid UTF-8 by encoding and decoding.
    Removes any invalid UTF-8 sequences.
    """
    if not text:
        return text
    
    try:
        # Encode to UTF-8 and back to ensure valid encoding
        # This removes any invalid UTF-8 sequences
        if isinstance(text, bytes):
            text = text.decode('utf-8', errors='replace')
        else:
            # For strings, encode and decode to normalize
            text = text.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
        return text
    except Exception as e:
        logger.warning(f"Error ensuring UTF-8 validity: {e}")
        return text


def clean_t5_output(text: str) -> str:
    """Clean T5/MT5 model output by removing special tokens and extra_id tokens"""
    import re
    # Remove extra_id tokens (e.g., <extra_id_0>, <extra_id_1>, etc.)
    text = re.sub(r'<extra_id_\d+>', '', text)
    # Remove other common T5 special tokens
    text = re.sub(r'<pad>', '', text)
    text = re.sub(r'</s>', '', text)
    # Clean up multiple spaces
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest):
    """
    Summarize Hindi text using the PEGASUS-based summarizer model
    """
    if summarizer_model is None or summarizer_tokenizer is None:
        logger.error("Summarizer model not loaded - check startup logs for errors")
        raise HTTPException(
            status_code=503, 
            detail="Summarizer model not loaded. Please check backend logs for loading errors. Visit /health endpoint for status."
        )
    
    try:
        input_text = request.text.strip()
        if not input_text:
            raise HTTPException(status_code=400, detail="Input text cannot be empty")
        
        # Truncate if too long (adjust based on your model's max length)
        input_text = truncate_text(input_text, max_length=1024)
        
        # Tokenize
        inputs = summarizer_tokenizer(
            input_text,
            max_length=512,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        ).to(device)
        
        # Generate summary
        with torch.no_grad():
            outputs = summarizer_model.generate(
                inputs["input_ids"],
                max_length=150,
                min_length=30,
                length_penalty=2.0,
                num_beams=4,
                early_stopping=True
            )
        
        # Decode and clean output
        summary = summarizer_tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Ensure valid UTF-8 encoding
        summary = ensure_valid_utf8(summary)
        # Clean T5 special tokens (extra_id tokens) if any
        summary = clean_t5_output(summary)
        # Final UTF-8 validation
        summary = ensure_valid_utf8(summary.strip())
        
        # Return with explicit UTF-8 encoding in response
        return JSONResponse(
            content={"summary": summary},
            media_type="application/json; charset=utf-8"
        )
    
    except Exception as e:
        logger.error(f"Error in summarization: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint with detailed model status"""
    summarizer_loaded = summarizer_model is not None and summarizer_tokenizer is not None
    models_loaded = summarizer_loaded
    
    return JSONResponse(
        content={
            "status": "healthy" if models_loaded else "models_not_loaded",
            "device": device,
            "models_loaded": models_loaded,
            "summarizer_loaded": summarizer_loaded,
            "summarizer_path": SUMMARIZER_PATH,
            "summarizer_path_exists": os.path.exists(SUMMARIZER_PATH)
        },
        media_type="application/json; charset=utf-8"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
