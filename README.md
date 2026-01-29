# LekhakAI - Hindi Text Summarizer

A clean and efficient Hindi text summarization tool, built with FastAPI and React.

## Features

- **Hindi Text Summarization**: Summarize Hindi text using a PEGASUS-based model
- **Modern UI**: Clean, responsive design with Hindi language support
- **REST API**: FastAPI backend with CORS support
- **UTF-8 Support**: Proper encoding for Hindi characters throughout

## Project Structure

```
LekhakAI/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── requirements.txt       # Python dependencies
│   └── models/
│       └── summarizer/        # Place your unzipped summarizer model here
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styles
│   │   ├── index.js          # React entry point
│   │   └── index.css         # Global styles
│   ├── public/
│   │   └── index.html        # HTML template
│   └── package.json          # Node.js dependencies
└── README.md
```

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn
- Trained Hindi summarizer model (unzipped)

## Setup Instructions

### 1. Add Your Model

Extract your summarizer model ZIP file and place it in the following directory:

- **Summarizer model**: Extract to `backend/models/summarizer/hindi-gov-summarizer/`

The directory should contain:
- `config.json`
- `model.safetensors` (or `pytorch_model.bin`)
- Tokenizer files (`tokenizer_config.json`, `spiece.model`, etc.)

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend Server

```bash
# From backend directory
cd backend

# Activate virtual environment (if not already activated)
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Run the server
python app.py
```

The backend will start on `http://localhost:8000`

**Note**: The first startup may take a few minutes as models are loaded into memory.

### Start Frontend Development Server

```bash
# From frontend directory
cd frontend

# Start React development server
npm start
```

The frontend will start on `http://localhost:3000` and automatically open in your browser.

## API Endpoints

### POST /summarize

Summarize Hindi text.

**Request:**
```json
{
  "text": "आपका हिंदी पाठ यहाँ..."
}
```

**Response:**
```json
{
  "summary": "सारांशित पाठ..."
}
```

### GET /health

Check server health and model loading status.

## Configuration

### Backend

- Default port: `8000`
- Device: Automatically uses GPU if available, otherwise CPU
- Model path: `backend/models/summarizer/hindi-gov-summarizer/`

### Frontend

- Default API URL: `http://localhost:8000`
- To change API URL, create a `.env` file in `frontend/` directory:
  ```
  REACT_APP_API_URL=http://your-backend-url:8000
  ```

## Troubleshooting

### Model Not Loading

- Ensure the summarizer model is unzipped in the correct directory
- Check that all required files (config.json, model files, tokenizer files) are present
- Verify file permissions

### CORS Errors

- The backend is configured to allow all origins by default
- For production, update `allow_origins` in `backend/app.py`

### Out of Memory Errors

- Reduce `max_length` parameters in `app.py` if using CPU
- Use GPU if available for better performance
- Process shorter text inputs

## Production Deployment

### Backend

For production, use a production ASGI server:

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app
```

### Frontend

Build the production bundle:

```bash
cd frontend
npm run build
```

Serve the `build/` directory with a web server like Nginx or Apache.

## Future Scope

Paraphrasing and text rewriting may be added in future versions using additional Indic NLP models from sources like:
- [AI4Bharat](https://github.com/AI4Bharat)
- [IndicBART](https://huggingface.co/facebook/mbart-large-cc25)

## License

This project is for your use. Ensure you have proper licenses for the models you're using.

## Notes

- Models are loaded once at startup for better performance
- Text is automatically truncated if it exceeds model limits
- All text processing uses UTF-8 encoding for proper Hindi character support
