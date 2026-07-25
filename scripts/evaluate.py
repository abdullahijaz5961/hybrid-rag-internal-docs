from hybrid_rag.core import RAGEngine
e=RAGEngine(); cases=[('How long do refunds take?','five business days'),('Where are API keys stored?','secret manager')]
for q,expected in cases:
 r=e.ask(q); print(q, expected.lower() in r['answer'].lower(), r['confidence'])
