from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from .core import RAGEngine, health_summary, _HTMLTextExtractor
app=FastAPI(title="Hybrid RAG Internal Docs")
engine=RAGEngine()
class Ask(BaseModel): question:str; mode:str="hybrid"
@app.get('/health')
def health(): return health_summary()
@app.post('/v1/ask')
def ask(req:Ask): return engine.ask(req.question,req.mode)
@app.get('/v1/documents')
def docs(): return sorted(set(c.source for c in engine.chunks))
@app.post('/v1/ingest')
async def ingest(file:UploadFile=File(...), strategy:str='recursive'):
    raw=await file.read(); name=file.filename or 'upload'; suffix=name.lower().rsplit('.',1)[-1] if '.' in name else ''
    if suffix=='pdf':
        import io
        from pypdf import PdfReader
        text='\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(raw)).pages)
    elif suffix in {'html','htm'}: text=_HTMLTextExtractor().extract(raw.decode('utf-8',errors='ignore'))
    else: text=raw.decode('utf-8',errors='ignore')
    return {'added_chunks':engine.ingest_text(text,name,strategy)}
