import os
import tempfile
import openai
import whisper
import pdfplumber
import ffmpeg
import requests
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store document in memory for MVP
DOCUMENT = ""

# Set your OpenAI API key from environment variable
openai.api_key = os.getenv("OPENAI_API_KEY")
if not openai.api_key:
    print("Warning: OPENAI_API_KEY environment variable not set. Please set it before running the application.")

class QuestionRequest(BaseModel):
    question: str

class AskRequest(BaseModel):
    question: str
    method: Optional[str] = "ai"  # 'ai' (default) or 'keyword'

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global DOCUMENT
    filename = file.filename.lower()
    content = await file.read()
    if filename.endswith('.txt'):
        DOCUMENT = content.decode("utf-8")
    elif filename.endswith('.pdf'):
        # Save PDF to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_pdf:
            temp_pdf.write(content)
            temp_pdf_path = temp_pdf.name
        with pdfplumber.open(temp_pdf_path) as pdf:
            DOCUMENT = "\n".join(page.extract_text() or '' for page in pdf.pages)
    elif filename.endswith('.mp4') or filename.endswith('.mov'):
        # Save video to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_video:
            temp_video.write(content)
            temp_video_path = temp_video.name
        # Extract audio to temp wav
        temp_audio_path = temp_video_path + '.wav'
        (
            ffmpeg
            .input(temp_video_path)
            .output(temp_audio_path, ac=1, ar='16000')
            .run(overwrite_output=True, quiet=True)
        )
        # Transcribe audio
        model = whisper.load_model("base")  # You can use "tiny", "base", "small", "medium", "large"
        result = model.transcribe(temp_audio_path)
        DOCUMENT = result["text"]
    else:
        return {"error": "Unsupported file type. Please upload a .txt, .pdf, .mp4, or .mov file."}
    # Summarize using OpenAI
    summary = await summarize_document(DOCUMENT)
    return {"summary": summary}

async def summarize_document(text: str) -> str:
    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Summarize the following content in a concise, simplified notebook style."},
            {"role": "user", "content": text}
        ],
        max_tokens=300
    )
    return response.choices[0].message["content"].strip()

# --- Keyword-based Q&A logic (ported from Document-q-a) ---
def chunk_text(text: str, chunk_size: int = 800):
    import re
    chunks = []
    # Split into sentences first
    sentences = re.split(r"[.!?]+", text)
    sentences = [s for s in sentences if len(s.strip()) > 10]
    current_chunk = ''
    for sentence in sentences:
        trimmed = sentence.strip()
        if len(current_chunk) + len(trimmed) > chunk_size and len(current_chunk) > 0:
            chunks.append(current_chunk.strip())
            current_chunk = trimmed
        else:
            if len(current_chunk) > 0:
                current_chunk += '. ' + trimmed
            else:
                current_chunk = trimmed
    if len(current_chunk.strip()) > 0:
        chunks.append(current_chunk.strip())
    # Further split very long chunks
    final_chunks = []
    for chunk in chunks:
        if len(chunk) > chunk_size * 1.5:
            sub_chunks = re.split(r"\n\s*\n", chunk)
            for sub in sub_chunks:
                if len(sub.strip()) > 50:
                    final_chunks.append(sub.strip())
        else:
            final_chunks.append(chunk)
    return [c for c in final_chunks if len(c) > 20]

def search_chunks(chunks, query, limit=3):
    import re
    query_words = [w for w in query.lower().split() if len(w) > 2]
    scored = []
    for idx, chunk in enumerate(chunks):
        score = 0
        chunk_lower = chunk.lower()
        for word in query_words:
            if word in chunk_lower:
                score += 1
        if score > 0:
            scored.append((score, idx, chunk))
    scored.sort(reverse=True)
    return [chunk for score, idx, chunk in scored[:limit]]

def generate_answer(chunks, question):
    if not chunks:
        return "I couldn't find relevant information to answer your question."
    
    context = "\n\n".join(chunks)
    prompt = f"""Based on the following context, answer the question. If the answer cannot be found in the context, say so.

Context:
{context}

Question: {question}

Answer:"""
    
    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=200
    )
    return response.choices[0].message["content"].strip()

def mcp_answer(document: str, question: str, method: str = "ai") -> str:
    if method == "keyword":
        chunks = chunk_text(document)
        relevant_chunks = search_chunks(chunks, question)
        return generate_answer(relevant_chunks, question)
    else:
        return answer_question(document, question)

@app.post("/ask")
async def ask_question(req: AskRequest):
    if not DOCUMENT:
        return {"error": "No document uploaded. Please upload a document first."}
    
    answer = mcp_answer(DOCUMENT, req.question, req.method)
    return {
        "answer": answer,
        "method": req.method
    }

async def answer_question(document: str, question: str) -> str:
    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided document content."},
            {"role": "user", "content": f"Document: {document}\n\nQuestion: {question}"}
        ],
        max_tokens=300
    )
    return response.choices[0].message["content"].strip()

# --- Oura Ring Integration ---
def fetch_oura_sleep_data():
    """Fetch sleep data from Oura Ring API"""
    oura_token = os.getenv("OURA_API_TOKEN")
    if not oura_token:
        return {"error": "OURA_API_TOKEN environment variable not set"}
    
    try:
        # Get the most recent sleep data
        headers = {"Authorization": f"Bearer {oura_token}"}
        response = requests.get("https://api.ouraring.com/v2/usercollection/daily_sleep", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return format_sleep_data(data[0])  # Return most recent sleep data
            else:
                return {"error": "No sleep data available"}
        else:
            return {"error": f"Failed to fetch sleep data: {response.status_code}"}
    except Exception as e:
        return {"error": f"Error fetching sleep data: {str(e)}"}

def format_sleep_data(raw_data):
    """Format sleep data for display"""
    return {
        "sleep_score": raw_data.get("sleep_score", "N/A"),
        "sleep_duration": f"{raw_data.get('sleep_duration', 0) / 3600:.1f} hours",
        "sleep_efficiency": f"{raw_data.get('sleep_efficiency', 0)}%",
        "deep_sleep_duration": f"{raw_data.get('deep_sleep_duration', 0) / 60:.1f} minutes",
        "rem_sleep_duration": f"{raw_data.get('rem_sleep_duration', 0) / 60:.1f} minutes",
        "light_sleep_duration": f"{raw_data.get('light_sleep_duration', 0) / 60:.1f} minutes",
        "awake_duration": f"{raw_data.get('awake_duration', 0) / 60:.1f} minutes",
        "bedtime_start": raw_data.get("bedtime_start", "N/A"),
        "bedtime_end": raw_data.get("bedtime_end", "N/A"),
        "sleep_5min_stages": raw_data.get("sleep_5min_stages", []),
        "sleep_5min_stages_timestamp": raw_data.get("sleep_5min_stages_timestamp", [])
    }

@app.on_event("startup")
def on_startup():
    print("AI Notebook server starting up...")

@app.get("/oura/sleep")
def get_oura_sleep():
    return fetch_oura_sleep_data()

class OuraAskRequest(BaseModel):
    question: str

@app.post("/oura/ask")
async def ask_oura_sleep(req: OuraAskRequest):
    """Ask questions about Oura sleep data"""
    oura_token = os.getenv("OURA_API_TOKEN")
    if not oura_token:
        return {"error": "OURA_API_TOKEN environment variable not set"}
    
    try:
        # Fetch sleep data
        sleep_data = fetch_oura_sleep_data()
        if "error" in sleep_data:
            return sleep_data
        
        # Format sleep data for AI analysis
        sleep_context = f"""
        Sleep Score: {sleep_data.get('sleep_score', 'N/A')}
        Sleep Duration: {sleep_data.get('sleep_duration', 'N/A')}
        Sleep Efficiency: {sleep_data.get('sleep_efficiency', 'N/A')}
        Deep Sleep: {sleep_data.get('deep_sleep_duration', 'N/A')}
        REM Sleep: {sleep_data.get('rem_sleep_duration', 'N/A')}
        Light Sleep: {sleep_data.get('light_sleep_duration', 'N/A')}
        Awake Time: {sleep_data.get('awake_duration', 'N/A')}
        Bedtime Start: {sleep_data.get('bedtime_start', 'N/A')}
        Bedtime End: {sleep_data.get('bedtime_end', 'N/A')}
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a sleep health expert analyzing Oura Ring sleep data. Provide helpful insights and recommendations based on the sleep metrics."},
                {"role": "user", "content": f"Sleep Data:\n{sleep_context}\n\nQuestion: {req.question}"}
            ],
            max_tokens=300
        )
        
        return {"answer": response.choices[0].message["content"].strip()}
    except Exception as e:
        return {"error": f"Error analyzing sleep data: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 