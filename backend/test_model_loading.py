"""
Test script to diagnose model loading issues
Run this to see what's happening when models try to load
"""

import os
import sys
import logging
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Model paths
SUMMARIZER_PATH = os.path.join("models", "summarizer", "hindi-gov-summarizer")
PARAPHRASER_PATH = os.path.join("models", "paraphraser", "mt5-hindi-paraphraser")

device = "cuda" if torch.cuda.is_available() else "cpu"
logger.info(f"Using device: {device}")

def test_summarizer():
    logger.info("=" * 60)
    logger.info("Testing Summarizer Model Loading")
    logger.info("=" * 60)
    logger.info(f"Path: {SUMMARIZER_PATH}")
    logger.info(f"Path exists: {os.path.exists(SUMMARIZER_PATH)}")
    
    if not os.path.exists(SUMMARIZER_PATH):
        logger.error(f"Path does not exist: {SUMMARIZER_PATH}")
        return False
    
    try:
        logger.info("Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(
            SUMMARIZER_PATH,
            use_fast=False,
            trust_remote_code=False
        )
        logger.info("✓ Tokenizer loaded!")
        
        logger.info("Loading model...")
        model = AutoModelForSeq2SeqLM.from_pretrained(
            SUMMARIZER_PATH,
            trust_remote_code=False,
            torch_dtype=torch.float32
        )
        model.to(device)
        model.eval()
        logger.info("✓ Model loaded!")
        return True
    except Exception as e:
        logger.error(f"✗ Error loading summarizer: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def test_paraphraser():
    logger.info("=" * 60)
    logger.info("Testing Paraphraser Model Loading")
    logger.info("=" * 60)
    logger.info(f"Path: {PARAPHRASER_PATH}")
    logger.info(f"Path exists: {os.path.exists(PARAPHRASER_PATH)}")
    
    if not os.path.exists(PARAPHRASER_PATH):
        logger.error(f"Path does not exist: {PARAPHRASER_PATH}")
        return False
    
    try:
        logger.info("Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(
            PARAPHRASER_PATH,
            use_fast=False,
            trust_remote_code=False
        )
        logger.info("✓ Tokenizer loaded!")
        
        logger.info("Loading model...")
        model = AutoModelForSeq2SeqLM.from_pretrained(
            PARAPHRASER_PATH,
            trust_remote_code=False,
            torch_dtype=torch.float32
        )
        model.to(device)
        model.eval()
        logger.info("✓ Model loaded!")
        return True
    except Exception as e:
        logger.error(f"✗ Error loading paraphraser: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False

if __name__ == "__main__":
    logger.info("Starting model loading diagnostics...")
    logger.info(f"Current directory: {os.getcwd()}")
    logger.info("")
    
    summarizer_ok = test_summarizer()
    logger.info("")
    paraphraser_ok = test_paraphraser()
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("Summary")
    logger.info("=" * 60)
    logger.info(f"Summarizer: {'✓ OK' if summarizer_ok else '✗ FAILED'}")
    logger.info(f"Paraphraser: {'✓ OK' if paraphraser_ok else '✗ FAILED'}")
    
    if summarizer_ok and paraphraser_ok:
        logger.info("All models loaded successfully!")
        sys.exit(0)
    else:
        logger.error("Some models failed to load. Check errors above.")
        sys.exit(1)
