from __future__ import annotations
import hashlib, json, math, re
from dataclasses import dataclass, asdict
from pathlib import Path
from collections import Counter


class _HTMLTextExtractor:
    def __init__(self):
        from html.parser import HTMLParser
        class Parser(HTMLParser):
            def __init__(self): super().__init__(); self.parts=[]
            def handle_data(self,data):
                if data.strip(): self.parts.append(data.strip())
        self.parser=Parser()
    def extract(self,text):
        self.parser.feed(text); return "\n".join(self.parser.parts)

def load_document(path):
    path=Path(path); suffix=path.suffix.lower()
    if suffix=='.pdf':
        from pypdf import PdfReader
        reader=PdfReader(str(path)); return "\n".join((page.extract_text() or '') for page in reader.pages)
    raw=path.read_text(encoding='utf-8',errors='ignore')
    if suffix in {'.html','.htm'}: return _HTMLTextExtractor().extract(raw)
    return raw

TOKEN_RE = re.compile(r"[A-Za-z0-9_\-]+")

def tokens(text: str) -> list[str]: return TOKEN_RE.findall(text.lower())

def vector(text: str, size: int=256) -> list[float]:
    v=[0.0]*size
    for t in tokens(text): v[int(hashlib.sha256(t.encode()).hexdigest(),16)%size]+=1.0
    n=math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/n for x in v]

def cosine(a,b): return sum(x*y for x,y in zip(a,b))

@dataclass
class Chunk:
    id: str; source: str; heading: str; text: str; strategy: str; index: int

class RAGEngine:
    def __init__(self, store='runtime/index.json'):
        self.store=Path(store); self.chunks=[]; self.vectors=[]
        if self.store.exists(): self.load()
    def chunk(self,text,source,strategy='recursive',size=700,overlap=100):
        parts=[]
        if strategy=='fixed':
            pos=0
            while pos < len(text): parts.append(("",text[pos:pos+size])); pos += max(1,size-overlap)
        elif strategy=='semantic':
            sentences=re.split(r'(?<=[.!?])\s+',text)
            buf=[]; last=set()
            for s in sentences:
                current=set(tokens(s)); sim=len(current&last)/(len(current|last) or 1)
                if buf and (sum(map(len,buf))>size or sim<0.05): parts.append(("",' '.join(buf))); buf=[]
                buf.append(s); last=current
            if buf: parts.append(("",' '.join(buf)))
        else:
            heading='Overview'; buf=[]
            for line in text.splitlines():
                if line.lstrip().startswith('#'):
                    if buf: parts.append((heading,'\n'.join(buf))); buf=[]
                    heading=line.lstrip('# ').strip() or heading
                else: buf.append(line)
            if buf: parts.append((heading,'\n'.join(buf)))
            parts=[(h,c[i:i+size]) for h,c in parts for i in range(0,len(c),max(1,size-overlap)) if c[i:i+size].strip()]
        return [Chunk(hashlib.sha1(f'{source}:{i}:{c}'.encode()).hexdigest()[:12],source,h,c.strip(),strategy,i) for i,(h,c) in enumerate(parts) if c.strip()]
    def ingest_text(self,text,source,strategy='recursive'):
        added=0
        for c in self.chunk(text,source,strategy):
            v=vector(c.text)
            if any(cosine(v,old)>0.95 for old in self.vectors): continue
            self.chunks.append(c); self.vectors.append(v); added+=1
        self.save(); return added
    def save(self):
        self.store.parent.mkdir(parents=True,exist_ok=True)
        self.store.write_text(json.dumps([asdict(c) for c in self.chunks],indent=2),encoding='utf-8')
    def load(self):
        self.chunks=[Chunk(**x) for x in json.loads(self.store.read_text(encoding='utf-8'))]; self.vectors=[vector(c.text) for c in self.chunks]
    def dense(self,q,k=10):
        qv=vector(q); return sorted([(cosine(qv,v),i) for i,v in enumerate(self.vectors)],reverse=True)[:k]
    def bm25(self,q,k=10):
        qt=tokens(q); N=max(1,len(self.chunks)); dfs=Counter(t for c in self.chunks for t in set(tokens(c.text))); out=[]
        for i,c in enumerate(self.chunks):
            ct=Counter(tokens(c.text)); dl=sum(ct.values()) or 1; score=0
            for t in qt:
                idf=math.log(1+(N-dfs[t]+0.5)/(dfs[t]+0.5)); tf=ct[t]
                score += idf*(tf*2.2)/(tf+1.2*(0.25+0.75*dl/120)) if tf else 0
            out.append((score,i))
        return sorted(out,reverse=True)[:k]
    def retrieve(self,q,k=5,dense_weight=.7):
        scores=Counter()
        for rank,(_,i) in enumerate(self.dense(q,20),1): scores[i]+=dense_weight/(60+rank)
        for rank,(_,i) in enumerate(self.bm25(q,20),1): scores[i]+=(1-dense_weight)/(60+rank)
        candidates=sorted(scores,key=scores.get,reverse=True)[:20]
        qset=set(tokens(q)); reranked=[]
        for i in candidates:
            cset=set(tokens(self.chunks[i].text)); lexical=len(qset&cset)/(len(qset) or 1)
            reranked.append((scores[i]+lexical*.02,i))
        return [(s,self.chunks[i]) for s,i in sorted(reranked,reverse=True)[:k]]
    def ask(self,q,mode='hybrid'):
        hits=self.retrieve(q,dense_weight=1.0 if mode=='dense' else .7)
        if not hits or hits[0][0]<.002:
            return {'answer':'I do not have enough indexed evidence to answer this question.','citations':[],'confidence':0.0,'retrieved':[]}
        qterms=set(tokens(q)); sentences=[]
        for n,(score,c) in enumerate(hits,1):
            for s in re.split(r'(?<=[.!?])\s+',c.text):
                overlap=len(qterms & set(tokens(s)))
                if overlap: sentences.append((overlap+score,s.strip(),n,c))
        chosen=sorted(sentences,reverse=True)[:3]
        answer=' '.join(f'{s} [{n}]' for _,s,n,_ in chosen) or f'{hits[0][1].text[:400]} [1]'
        citations=[{'id':n,'source':c.source,'heading':c.heading,'supported': any(t in tokens(c.text) for t in qterms)} for n,(_,c) in enumerate(hits,1)]
        coverage=sum(x['supported'] for x in citations)/len(citations)
        confidence=round(min(1.0,hits[0][0]*30)*.5+coverage*.5,3)
        return {'answer':answer,'citations':citations,'confidence':confidence,'retrieved':[{'score':round(s,5),**asdict(c)} for s,c in hits]}

def health_summary(): return {'status':'ok','project':'Hybrid RAG Internal Docs'}
