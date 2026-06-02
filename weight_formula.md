## Weight Assignment Heuristic – Documentation Notes

### 1. Problem Statement
Given a token (entity, relationship, cardinality, or attribute) extracted from natural language, we must compute a **confidence score** \( C \in [0,1] \) that reflects the reliability of the token’s type classification and its relevance to the ER model.  
Multiple evidence sources produce partial scores; these need to be fused into a single confidence value.

### 2. Heuristic Formula – Weighted Arithmetic Mean

\[
C = \frac{\sum_{i \in S} w_i \cdot s_i}{\sum_{i \in S} w_i}
\]

Where:
- \( S \) = set of evidence sources that provided a score (non‑`None`).
- \( w_i \) = predefined weight for source \( i \) (static, from configuration).
- \( s_i \) = score from source \( i \), clamped to \([0,1]\).

**Key property:** Only available sources contribute to both numerator and denominator → normalised confidence remains in \([0,1]\) even when some sources are missing (e.g., SLM disabled).

### 3. Evidence Sources and Their Weights

| Source       | Weight (`w_i`) | How `s_i` is obtained                                      |
|--------------|----------------|-------------------------------------------------------------|
| **Rule**     | 0.20           | Exact keyword match: 1.0 if token in predefined set (e.g., `"enroll"` → RELATIONSHIP), else 0.0. |
| **Dependency** | 0.25        | For relationships: fixed 0.9 from `DependencyMapper`. For entities: 0.85 if present in dependency triples, else 0.65. |
| **RAG**      | 0.25           | Similarity score from ChromaDB retrieval (distance converted to confidence: \(1 / (1+d)\)). |
| **SLM**      | 0.25           | Confidence value returned by local LLM (Hugging Face / Ollama) for that token. |
| **Consistency** | 0.05        | Fixed baseline 0.5 (smoothing factor). |

*Weights are defined in `app/config/settings.py` as `INFERENCE_WEIGHTS`.*

### 4. Rationale for Weighted Mean

- **Simplicity** – easy to implement, debug, and explain.
- **Modularity** – sources can be added/removed without changing the fusion logic.
- **Normalisation** – denominator adapts to the number of active sources.
- **Interpretability** – final confidence is a linear combination, allowing direct tracing of each source’s contribution.

### 5. Why These Weights?

- **Dependency, RAG, SLM** (each 0.25) are treated as equally important primary sources.  
  - Dependency reliably captures explicit subject–verb–object triples.  
  - RAG brings domain‑specific knowledge from the pre‑loaded knowledge base.  
  - SLM can infer implicit relationships and handle complex sentences.
- **Rule** (0.20) – high precision but low recall; still useful for unambiguous keywords. Slightly lower weight because rules are brittle.
- **Consistency** (0.05) – a small smoothing term to avoid zero confidence when all other sources are missing.

### 6. Example Calculation (Token: `"enrolls"`)

Scores available: Rule=1.0, Dependency=0.9, RAG=0.85, Consistency=0.5  
(SLM disabled → not included)

\[
C = \frac{(0.20 \times 1.0) + (0.25 \times 0.9) + (0.25 \times 0.85) + (0.05 \times 0.5)}{0.20 + 0.25 + 0.25 + 0.05}
= \frac{0.20 + 0.225 + 0.2125 + 0.025}{0.75}
= \frac{0.6625}{0.75} = 0.883
\]

Final confidence = **0.883**

### 7. Implementation Location

- **Weighted average logic** – `app/tokenizer/weight_assigner.py` → `normalize()` method.
- **Source‑specific score assignment** – `app/tokenizer/classifier.py` → `classify()` method.
- **Weight configuration** – `app/config/settings.py` → `INFERENCE_WEIGHTS` dictionary.

### 8. Limitations and Future Work

- **Static weights** – currently not adaptive to domain or token type. Could be tuned via grid search on a labelled validation set.
- **Linear fusion** – assumes independence and linear additivity; non‑linear methods (e.g., product of experts, Dempster‑Shafer) could be explored.
- **Source correlation** – no penalty for overlapping evidence; e.g., dependency and RAG may retrieve the same underlying fact.

Nevertheless, this heuristic has proven effective for the ER extraction pipeline, balancing simplicity and performance.