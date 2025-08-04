# AI Notebook with Oura Ring Integration

An AI-powered notebook application similar to Google's NotebookLM, capable of processing and analyzing various file types including text documents, PDFs, images, and videos. **Now with Oura Ring sleep data integration!**

## Features

- **Multi-format Support**: Upload and process TXT, PDF, MP4, MOV, and image files (JPG, PNG, GIF, BMP, WebP)
- **AI Summarization**: Get intelligent summaries of uploaded content using OpenAI GPT-4
- **Interactive Q&A**: Ask questions about your uploaded documents and get AI-powered answers
- **File Preview**: Preview images and videos before processing
- **Local Speech-to-Text**: Transcribe video content using local Whisper model
- **Pure HTML Frontend**: No build tools required - works directly in any browser
- **Oura Ring Integration**: Fetch and analyze your sleep data from Oura Ring
- **Sleep Data Q&A**: Ask questions about your sleep patterns and get AI-powered insights

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI**: OpenAI GPT-4 for summarization and Q&A
- **Speech-to-Text**: OpenAI Whisper (local)
- **PDF Processing**: pdfplumber
- **Audio/Video**: ffmpeg
- **Frontend**: Pure HTML/CSS/JavaScript (no npm required)
- **Oura Ring API**: Integration for sleep data analysis

## Setup

### Prerequisites

- Python 3.8+
- OpenAI API key
- Oura Ring API token (optional, for sleep data features)
- ffmpeg (for video processing)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/rish-balaji/Oura-ring-notebook-interpretor.git
   cd Oura-ring-notebook-interpretor
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Install ffmpeg** (if not already installed):
   - **macOS**: `brew install ffmpeg`
   - **Ubuntu/Debian**: `sudo apt install ffmpeg`
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

4. **Set up your API keys**:
   - Set your OpenAI API key as an environment variable:
     ```bash
     export OPENAI_API_KEY="your-openai-api-key-here"
     ```
   - For Oura Ring integration, set your Oura API token:
     ```bash
     export OURA_API_TOKEN="your-oura-api-token-here"
     ```

### Running the Application

1. **Start the backend server**:
   ```bash
   uvicorn backend.main:app --reload
   ```

2. **Open the frontend**:
   - Open `frontend.html` in your web browser
   - Or run: `open frontend.html` (macOS)

## Usage

### Document Processing
1. **Upload a file**: Select a supported file type (TXT, PDF, MP4, MOV, or image)
2. **Preview**: View the file preview (for images and videos)
3. **Get summary**: Click "Upload & Summarize" to process the file and get an AI-generated summary
4. **Ask questions**: Use the Q&A section to ask questions about your uploaded content

### Oura Ring Sleep Data
1. **Refresh sleep data**: Click "Refresh Sleep Data" to fetch your latest sleep information
2. **View sleep metrics**: See your sleep score, duration, efficiency, and other metrics
3. **Ask sleep questions**: Use the sleep Q&A section to get insights about your sleep patterns

## File Type Support

- **Text files (.txt)**: Direct text processing
- **PDFs (.pdf)**: Text extraction and processing
- **Videos (.mp4, .mov)**: Audio extraction and speech-to-text transcription
- **Images (.jpg, .png, .gif, .bmp, .webp)**: OCR text extraction (if implemented)

## API Endpoints

- `POST /upload`: Upload and process files
- `POST /ask`: Ask questions about uploaded content
- `GET /oura/sleep`: Fetch Oura Ring sleep data
- `POST /oura/ask`: Ask questions about sleep data

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the [MIT License](LICENSE). 