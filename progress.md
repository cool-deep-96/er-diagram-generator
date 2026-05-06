# 🧠 System Designer AI — Progress Checklist

## 🎯 Problem Statement

Build a hybrid AI system that converts **natural language input** into a **structured ER (Entity-Relationship) design** using:

* Custom semantic tokenization (not basic NLP)
* Vector Database (ChromaDB) + RAG for domain knowledge
* Behaviour Tree for decision-making
* Final structured output (JSON + Graph)

---

# 🏗️ Overall Pipeline

```
Input Text
   ↓
Preprocessing
   ↓
Semantic Tokenizer (Core)
   ↓
Knowledge Retrieval (RAG)
   ↓
Behaviour Tree Engine
   ↓
ER Graph Builder
   ↓
JSON Output
```

---

# ✅ Phase 1: Project Setup

## Goal

Set up environment and modular project structure.

### Tasks

* [x] Create project structure
* [x] Setup virtual environment
* [x] Install dependencies (spaCy, transformers, chromadb, networkx)
* [x] Setup entry point (`main.py`)

### Outcome

✔ Clean, scalable codebase ready

---

# ✅ Phase 2: Knowledge Base (RAG)

## Goal

Give system **domain knowledge (ER concepts)** dynamically.

### Tasks

* [x] Create `knowledge_base.json`
* [x] Implement ChromaDB client
* [x] Convert text → embeddings (MiniLM)
* [x] Store knowledge in vector DB
* [x] Implement retriever
* [x] Enable persistent DB (`PersistentClient`)

### Outcome

✔ System has its own **semantic memory**
✔ No hardcoded rules needed

### Known Limitations

* Small dataset → noisy retrieval
* No ranking/filtering yet

---

# ✅ Phase 3: Phrase Extraction (Tokenizer - Part 1)

## Goal

Extract meaningful linguistic units from text.

### Tasks

* [x] Load spaCy model
* [x] Extract noun phrases (entity candidates)
* [x] Extract verbs (relationship candidates)
* [x] Fix POS issue (VERB + AUX)

### Example

Input:

```
A student enrolls in multiple courses
```

Output:

```
Noun Phrases: ["A student", "multiple courses"]
Verbs: ["enrolls"]
```

### Outcome

✔ Basic sentence structure extracted
✔ Foundation for semantic understanding

### Known Limitations

* Articles included ("A student")
* Mixed phrases ("multiple courses")
* No semantic classification yet

---

# 🚧 Phase 4: Phrase Cleaning + Normalization (NEXT)

## Goal

Convert raw phrases → clean semantic units

### Tasks

* [x] Remove stopwords ("a", "the")
* [x] Normalize words (lemma, lowercase)
* [x] Split modifiers ("multiple courses")
* [x] Extract:

  * entity = "courses"
  * cardinality = "multiple"

### Expected Output

```
{
  entity: "student",
  relationship: "enroll",
  entity: "course",
  cardinality: "many"
}
```

---

# 🔜 Phase 5: Semantic Classification + Weighting

## Goal

Assign meaning + importance to tokens

### Tasks

* [x] Classify tokens:

  * ENTITY
  * RELATIONSHIP
  * ATTRIBUTE
  * CARDINALITY
* [x] Use:

  * Rules + embeddings (hybrid)
* [x] Assign weights

---

# 🔜 Phase 6: Behaviour Tree (Decision Engine)

## Goal

Replace if-else logic with structured reasoning

### Tasks

* [ ] Build behaviour tree nodes
* [ ] Define decision rules
* [ ] Map tokens → ER logic

---

# 🔜 Phase 7: Graph Builder

## Goal

Construct ER diagram structure

### Tasks

* [ ] Use networkx
* [ ] Create nodes (entities)
* [ ] Create edges (relationships)
* [ ] Attach metadata (cardinality)

---

# 🔜 Phase 8: Final Output

## Goal

Generate structured output

### Tasks

* [ ] JSON generator
* [ ] Graph export

---

# 🔥 Key Engineering Principles

* ❌ No hardcoding logic
* ✅ Hybrid approach (rules + embeddings)
* ✅ Modular design
* ✅ Explainable system
* ✅ Scalable architecture

---

# 📌 Current Status

```
Progress: ███████░░░░░░░░░ 35%
```

✔ Setup complete
✔ Knowledge system working
✔ Basic NLP extraction working

➡ Next: **Semantic cleaning (important step)**

---

# 🧠 Final Note

This is not just a mini-project.

This is:

* NLP system
* Knowledge system
* Decision engine

👉 Combined into a real AI pipeline.




cmd /c rmdir /s /q chroma_db

.\venv\Scripts\python.exe -B tests\run_all.py


.\venv\Scripts\python.exe -c "import torch; print(torch.cuda.is_available()); print(torch.version.cuda)"


LLM_PROVIDER = "huggingface"
HF_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
HF_DEVICE = "cuda"
HF_LOCAL_FILES_ONLY = False

HF_LOCAL_FILES_ONLY = True

From project root:

```powershell
.\venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run main demo:

```powershell
python -B app\main.py
```

Run all tests:

```powershell
python -B tests\run_all.py
```

Optional GPU check:

```powershell
python -c "import torch; print(torch.cuda.is_available()); print(torch.version.cuda); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no gpu')"
```
