# 🛍️ ShopEasy – E-commerce Support Multi-Agent (Student Project)

Chota sa customer support chatbot jo **LangGraph** se multi-agent banaya gaya hai.

## Architecture

```
User (Next.js chat UI)
        │  POST /chat {message, thread_id}
        ▼
   FastAPI backend
        ▼
   LangGraph
   ┌─────────┐
   │ Router  │  (LLM decide karta hai: order ya policy?)
   └────┬────┘
   ┌────┴─────────────┐
   ▼                  ▼
Order Agent        Policy Agent
(tools:            (tool: RAG search
 order status,      → FAISS vector store
 return request)    → policies.md)
```

| Cheez | Kahan hai |
|---|---|
| **LangChain** (LLM, tools, text splitter, FAISS, agents) | `graph.py`, `tools.py`, `rag.py` |
| **LangGraph** (StateGraph, router, conditional edges) | `graph.py` |
| **Memory** (`MemorySaver` + `thread_id`) | `graph.py` |
| **RAG** (chunk → embed → FAISS → search) | `rag.py` |
| **Tools** (order status, return, policy search) | `tools.py` |
| **LangSmith** (tracing, sirf env vars se on hota hai) | `.env` |
| **Next.js UI** | `frontend/app/page.js` |

---

## 1. Local pe chalao

### Prerequisites
- Python 3.11+
- Node.js 18+
- Groq API key (console.groq.com/keys, free)
- Google AI Studio API key (aistudio.google.com/apikey, free) – embeddings ke liye
- LangSmith API key (smith.langchain.com → Settings → API Keys, free)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # phir .env me apni keys dalo
uvicorn main:app --reload --port 8000
```
Test: browser me `http://localhost:8000` → `{"status":"ok"}`

### Frontend (naya terminal)
```bash
cd frontend
npm install
cp .env.example .env.local      # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```
Open `http://localhost:3000`

### Test questions
- `Order 1001 ka status kya hai?` → Order Agent
- `Return policy kya hai?` → Policy Agent (RAG)
- `Mera order 1003 return karna hai, size chota tha` → return request tool
- Pehle `Mera order 1001 hai`, phir `iska status batao` → **memory** check

---

## 2. LangSmith kaise dekhen
`.env` me `LANGSMITH_TRACING=true` aur API key hone se har chat automatically trace hoti hai.
`smith.langchain.com` → project **ecommerce-support-agent** kholo. Wahan dikhega:
router ne kya decide kiya, kaunsa tool call hua, RAG ne kaunse chunks nikale, tokens aur time.
Debugging ke liye yeh bohat kaam ki cheez hai.

---

## 3. Render pe deploy karna (step by step)

Render ek hosting platform hai. Hum **2 services** deploy karenge: backend (Python) aur frontend (Next.js).

### Step 1: GitHub pe push karo
```bash
cd support-agent
git init
git add .
git commit -m "support agent"
# GitHub pe naya repo banao, phir:
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```
`.env` file push nahi hogi (`.gitignore` me hai). Keys kabhi GitHub pe mat dalo.

### Step 2: Backend deploy
1. render.com pe account banao → **New +** → **Web Service**
2. GitHub repo connect karo
3. Settings:
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** Free
4. **Environment Variables** add karo:
   - `GROQ_API_KEY`
   - `GOOGLE_API_KEY`
   - `LANGSMITH_TRACING` = `true`
   - `LANGSMITH_API_KEY`
   - `LANGSMITH_PROJECT` = `ecommerce-support-agent`
   - `PYTHON_VERSION` = `3.11.9`
5. **Create Web Service** → deploy hone ka wait karo. URL milega jaise `https://support-agent-backend.onrender.com`
6. Us URL ko browser me kholo, `{"status":"ok"}` aana chahiye.

### Step 3: Frontend deploy
1. **New +** → **Web Service** → wohi repo
2. Settings:
   - **Root Directory:** `frontend`
   - **Runtime:** Node
   - **Build Command:** `npm install && npm run build`
   - **Start Command:** `npm start`
3. Environment Variable:
   - `NEXT_PUBLIC_API_URL` = backend ka URL (Step 2 wala, bina `/` end ke)
4. Deploy. Frontend URL milega jaise `https://support-agent-frontend.onrender.com`

> ⚠️ `NEXT_PUBLIC_` variables **build time** pe code me bake hote hain. Agar baad me change karo to frontend ko dobara deploy (Manual Deploy) karna parega.

### Step 4: CORS fix (zaroori)
Backend service → Environment → `FRONTEND_URL` = frontend ka URL (bina `/` end ke) → Save. Backend khud redeploy hoga.
Bina iske browser me "CORS error" aayega.

### Shortcut: Blueprint
Repo ke root me `render.yaml` maujood hai. Render → **New +** → **Blueprint** → repo select karo, dono services ek sath ban jayengi. Phir sirf secret env vars bharne honge.

### Free plan ki limitations
- 15 minute inactivity ke baad service so jati hai; pehli request pe 30-60 sec lag sakte hain.
- Memory (`MemorySaver`) RAM me hai, server restart/sleep pe chat history reset ho jati hai. Production me `PostgresSaver` use karte hain (aage ka step).
- FAISS index har startup pe dobara banta hai (pehli chat thori slow hogi). Policies file chhoti hai to koi masla nahi.

---

## 4. Troubleshooting
| Masla | Hal |
|---|---|
| Browser me CORS error | Backend me `FRONTEND_URL` sahi dalo, exact URL |
| Frontend "Server se connect nahi ho paya" | `NEXT_PUBLIC_API_URL` check karo, phir frontend redeploy |
| Pehli request bohat slow | Render free plan so jata hai, normal hai |
| `GROQ_API_KEY` ya `GOOGLE_API_KEY` error | Render env vars check karo |
| LangSmith me trace nahi | `LANGSMITH_TRACING=true` aur key sahi hai? |

## 5. Aage kya seekh sakte ho
- `MemorySaver` ko `PostgresSaver` se replace karo (permanent memory)
- Policies me PDF load karo (`PyPDFLoader`)
- Streaming responses
- Human handoff agent (angry customer → human)
