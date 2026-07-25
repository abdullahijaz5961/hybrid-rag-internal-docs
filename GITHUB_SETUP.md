# GitHub setup

Recommended repository name:

```text
hybrid-rag-internal-docs
```

Create an empty repository, then run inside this project folder:

```powershell
git init
git branch -M main
git add .
git commit -m "feat: launch Hybrid RAG Internal Docs"
git remote add origin https://github.com/abdullahijaz5961/hybrid-rag-internal-docs.git
git push -u origin main
```

After editing directly on GitHub, synchronise the local copy before the next push:

```powershell
git pull origin main
```

Never commit `.env`, private documents, credentials, model weights, or customer production data.
