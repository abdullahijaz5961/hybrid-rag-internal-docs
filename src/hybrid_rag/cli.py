import argparse, json
from pathlib import Path
from .core import RAGEngine, load_document

def main():
 p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
 serve=s.add_parser('serve'); serve.add_argument('--host',default='127.0.0.1'); serve.add_argument('--port',type=int,default=8606)
 ing=s.add_parser('ingest'); ing.add_argument('path'); ing.add_argument('--strategy',default='recursive')
 ask=s.add_parser('ask'); ask.add_argument('question')
 seed=s.add_parser('seed')
 a=p.parse_args(); e=RAGEngine()
 if a.cmd=='serve': import uvicorn; uvicorn.run('hybrid_rag.api:app',host=a.host,port=a.port,reload=False)
 elif a.cmd=='ingest': print(e.ingest_text(load_document(a.path),Path(a.path).name,a.strategy))
 elif a.cmd=='ask': print(json.dumps(e.ask(a.question),indent=2))
 else:
  for f in Path('data/sample_docs').glob('*'): e.ingest_text(f.read_text(encoding='utf-8'),f.name)
  print(f'Indexed {len(e.chunks)} chunks')
