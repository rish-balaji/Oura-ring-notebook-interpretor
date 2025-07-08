# AI Notebook

An AI-powered notebook application similar to Google's NotebookLM, capable of processing and analyzing various file types including text documents, PDFs, images, and videos.

## Features

- **Multi-format Support**: Upload and process TXT, PDF, MP4, MOV, and image files (JPG, PNG, GIF, BMP, WebP)
- **AI Summarization**: Get intelligent summaries of uploaded content using OpenAI GPT-4
- **Interactive Q&A**: Ask questions about your uploaded documents and get AI-powered answers
- **File Preview**: Preview images and videos before processing
- **Local Speech-to-Text**: Transcribe video content using local Whisper model
- **Pure HTML Frontend**: No build tools required - works directly in any browser

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI**: OpenAI GPT-4 for summarization and Q&A
- **Speech-to-Text**: OpenAI Whisper (local)
- **PDF Processing**: pdfplumber
- **Audio/Video**: ffmpeg
- **Frontend**: Pure HTML/CSS/JavaScript (no npm required)

## Setup

### Prerequisites

- Python 3.8+
- OpenAI API key
- ffmpeg (for video processing)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/rish-balaji/Notebook-scanning.git
   cd Notebook-scanning
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Install ffmpeg** (if not already installed):
   - **macOS**: `brew install ffmpeg`
   - **Ubuntu/Debian**: `sudo apt install ffmpeg`
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

4. **Set up your OpenAI API key**:
   - Edit `backend/main.py` and replace the API key with your own
   - Or set it as an environment variable: `export OPENAI_API_KEY="your-key-here"`

### Running the Application

1. **Start the backend server**:
   ```bash
   uvicorn backend.main:app --reload
   ```

2. **Open the frontend**:
   - Open `frontend.html` in your web browser
   - Or run: `open frontend.html` (macOS)

## Usage

1. **Upload a file**: Select a supported file type (TXT, PDF, MP4, MOV, or image)
2. **Preview**: View the file preview (for images and videos)
3. **Get summary**: Click "Upload & Summarize" to process the file and get an AI-generated summary
4. **Ask questions**: Use the Q&A section to ask questions about your uploaded content

## File Type Support

- **Text files (.txt)**: Direct text processing
- **PDFs (.pdf)**: Text extraction and processing
- **Videos (.mp4, .mov)**: Audio extraction and speech-to-text transcription
- **Images (.jpg, .png, .gif, .bmp, .webp)**: OCR text extraction (if implemented)

## API Endpoints

- `POST /upload`: Upload and process files
- `POST /ask`: Ask questions about uploaded content

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the [MIT License](LICENSE). 