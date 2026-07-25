from hybrid_rag.core import RAGEngine

def test_ingest_and_ask(tmp_path):
    e=RAGEngine(tmp_path/'i.json')
    assert e.ingest_text('# Refunds\nRefunds take five business days.','policy.md')==1
    r=e.ask('How long do refunds take?')
    assert '[1]' in r['answer']
    assert r['citations']
