import React, { useState } from 'react';
import './App.css';

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [fileUrl, setFileUrl] = useState<string | null>(null);
  const [summary, setSummary] = useState('');
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [qaMethod, setQaMethod] = useState<'ai' | 'keyword'>('ai');
  const [answerMethod, setAnswerMethod] = useState<string>('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      setSummary('');
      setAnswer('');
      setQuestion('');
      // Create a preview URL for images/videos
      if (fileUrl) URL.revokeObjectURL(fileUrl);
      setFileUrl(URL.createObjectURL(selectedFile));
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch('http://localhost:8000/upload', {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();
    setSummary(data.summary);
    setLoading(false);
  };

  const handleAsk = async () => {
    if (!question) return;
    setLoading(true);
    const res = await fetch('http://localhost:8000/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, method: qaMethod }),
    });
    const data = await res.json();
    setAnswer(data.answer);
    setAnswerMethod(data.method || '');
    setLoading(false);
  };

  // Helper to determine file type for preview
  const getFileType = (file: File | null) => {
    if (!file) return '';
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (["jpg", "jpeg", "png", "gif", "bmp", "webp"].includes(ext || '')) return 'image';
    if (["mp4", "mov", "webm", "ogg", "avi", "mkv"].includes(ext || '')) return 'video';
    return '';
  };

  return (
    <div className="App" style={{ maxWidth: 600, margin: '0 auto', padding: 32 }}>
      <h1>AI Notebook</h1>
      <input
        type="file"
        accept=".txt,.mp4,.mov,.jpg,.jpeg,.png,.gif,.bmp,.webp"
        onChange={handleFileChange}
      />
      <button onClick={handleUpload} disabled={!file || loading} style={{ marginLeft: 8 }}>
        {loading ? 'Uploading...' : 'Upload & Summarize'}
      </button>
      {/* Preview section */}
      {file && fileUrl && (
        <div style={{ marginTop: 24 }}>
          <h2>Preview</h2>
          {getFileType(file) === 'image' && (
            <img src={fileUrl} alt="preview" style={{ maxWidth: '100%', maxHeight: 300, borderRadius: 8 }} />
          )}
          {getFileType(file) === 'video' && (
            <video src={fileUrl} controls style={{ maxWidth: '100%', maxHeight: 300, borderRadius: 8 }} />
          )}
          {getFileType(file) === '' && (
            <p>No preview available for this file type.</p>
          )}
        </div>
      )}
      {summary && (
        <div style={{ marginTop: 24 }}>
          <h2>Summary</h2>
          <p>{summary}</p>
        </div>
      )}
      {summary && (
        <div style={{ marginTop: 32 }}>
          <h2>Ask a Question</h2>
          <div style={{ marginBottom: 12 }}>
            <label>
              <input
                type="radio"
                name="qa-method"
                value="ai"
                checked={qaMethod === 'ai'}
                onChange={() => setQaMethod('ai')}
              />{' '}
              AI-powered
            </label>
            <label style={{ marginLeft: 16 }}>
              <input
                type="radio"
                name="qa-method"
                value="keyword"
                checked={qaMethod === 'keyword'}
                onChange={() => setQaMethod('keyword')}
              />{' '}
              Keyword-based
            </label>
          </div>
          <input
            type="text"
            value={question}
            onChange={e => setQuestion(e.target.value)}
            placeholder="Type your question..."
            style={{ width: '80%', padding: 8 }}
          />
          <button onClick={handleAsk} disabled={loading || !question} style={{ marginLeft: 8 }}>
            {loading ? 'Thinking...' : 'Ask'}
          </button>
          {answer && (
            <div style={{ marginTop: 16 }}>
              <strong>Answer ({answerMethod === 'keyword' ? 'Keyword-based' : 'AI-powered'}):</strong>
              <p>{answer}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default App; 