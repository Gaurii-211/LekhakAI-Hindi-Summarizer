import React, { useState } from 'react';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [inputText, setInputText] = useState('');
  const [outputText, setOutputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async () => {
    if (!inputText.trim()) {
      setError('कृपया पाठ दर्ज करें');
      return;
    }

    setLoading(true);
    setError('');
    setOutputText('');

    try {
      const response = await fetch(`${API_BASE_URL}/summarize`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: inputText }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        let errorMessage = errorData.detail || 'एक त्रुटि हुई';
        
        // Provide helpful message for model not loaded errors
        if (errorMessage.includes('model not loaded') || response.status === 503) {
          errorMessage = 'मॉडल लोड नहीं हुआ है। कृपया बैकएंड लॉग जांचें या /health एंडपॉइंट देखें।';
        }
        
        throw new Error(errorMessage);
      }

      const data = await response.json();
      setOutputText(data.summary);
    } catch (err) {
      setError(err.message || 'कुछ गलत हो गया। कृपया पुनः प्रयास करें।');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setInputText('');
    setOutputText('');
    setError('');
  };

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1 className="title">✍️ LekhakAI</h1>
          <p className="subtitle">हिंदी पाठ सारांश</p>
        </header>

        <div className="input-section">
          <label htmlFor="input-text" className="label">
            पाठ दर्ज करें (सारांश के लिए)
          </label>
          <textarea
            id="input-text"
            className="text-input"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="यहाँ अपना हिंदी पाठ लिखें..."
            rows="8"
          />
        </div>

        <div className="button-group">
          <button
            className="submit-btn"
            onClick={handleSubmit}
            disabled={loading || !inputText.trim()}
          >
            {loading ? 'प्रसंस्करण...' : 'सारांश बनाएं'}
          </button>
          <button
            className="clear-btn"
            onClick={handleClear}
            disabled={loading}
          >
            साफ करें
          </button>
        </div>

        {error && (
          <div className="error-message">
            ⚠️ {error}
          </div>
        )}

        {outputText && (
          <div className="output-section">
            <label className="label">
              सारांश:
            </label>
            <div className="text-output">
              {outputText}
            </div>
            <button
              className="copy-btn"
              onClick={() => {
                navigator.clipboard.writeText(outputText);
                alert('कॉपी हो गया!');
              }}
            >
              📋 कॉपी करें
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
