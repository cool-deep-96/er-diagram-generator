## Comparative Analysis: Proposed NLP‑Based ER Extraction System vs. Btoush & Hammad (2015)

> **ℹ️ Note:  `Proposed System` means `Proposed NLP‑Based ER Extraction System` that we are building.** 


*This document compares proposed System (which combines rule‑based heuristics, dependency parsing, RAG, and a local SLM) with the approach presented by Btoush and Hammad (2015) in “[Generating ER Diagrams from Requirement Specifications Based on Natural Language Processing](https://www.researchgate.net/figure/Generating-ER-from-Natural-Language-Processing_fig1_275952818)”.*

[View PDF : Generating ER Diagrams from Requirement Specifications Based on Natural Language Processing](https://drive.google.com/file/d/1Pq8h8-1sZ7bWS3fpjdtLSwszlfv1R7a8/view?usp=sharing)

### 1. High‑Level Comparison

| Aspect | Proposed System | Btoush & Hammad (2015) |
|--------|------------|------------------------|
| **Core methodology** | Hybrid: rule‑based + dependency parsing + retrieval‑augmented generation (RAG) + small language model (SLM) | Purely heuristic rule‑based: tokenisation, POS tagging, chunking, parsing with hand‑coded syntactic rules |
| **Multi‑sentence support** |  Yes – a shared context object aggregates entities and relationships across multiple input lines | No – designed for single sentences; authors note that “generating multi‑document text … is more difficult” |
| **Output** | ER JSON, NetworkX graph, confidence scores, evidence traces | ER diagram (prototype editor) |
| **Confidence scoring** |  Weighted average of multiple sources (rule, dependency, RAG, SLM) with thresholds (0.5 warn, 0.75 accept) | No confidence – binary classification |
| **Adaptability** |  Knowledge base can be updated; SLM can be fine‑tuned; inference weights are tunable | Static word lists (e.g., sets J, S) – no learning or adaptation |

### 2. Detailed Feature Comparison

| Feature | Proposed System | Btoush & Hammad (2015) |
|---------|------------|------------------------|
| **Sentence segmentation** | spaCy‑based (handles periods, punctuation); context preserved across multiple sentences | Period‑based; splits text into individual sentences |
| **Tokenisation** | spaCy tokeniser (handles contractions, punctuation) | Basic whitespace split (string.split) |
| **POS tagging** | spaCy (fine‑grained tags, e.g., NOUN, VERB, AUX) | WordNet + custom tag set (Article, Noun, Verb, etc.) |
| **Chunking** | spaCy noun chunks | MBSP (NP, VP, PP chunks) |
| **Parsing** | Dependency parsing (subject‑verb‑object extraction) | Constituency parsing (parse trees) |
| **Entity identification** | Noun phrases + dependency‑based candidates + RAG + SLM refinement | Common nouns, proper nouns, gerunds; filtered by stop‑nouns (“system”, “record”) |
| **Attribute identification** | “has/have” pattern + dependency + RAG | Genitive case, possessive case, “has/have” phrases, set‑based rules |
| **Relationship identification** | Dependency triples + verb keyword sets + RAG + SLM | Transitive verb, verb+preposition (“by”, “to”), specific verbs (“contain”, “include”) |
| **Cardinality extraction** | Explicit keywords (“many”, “multiple”) + plural noun heuristics | Determiners, adjectives, quantifiers (no detailed implementation given) |
| **Primary key detection**| Not currently implemented |  Adverb “uniquely” or “Subject + possessive verb + adjective + Object” pattern |
| **Confidence & evidence** |  Weighted fusion (rule 0.20, dependency 0.25, RAG 0.25, SLM 0.25, consistency 0.05) + evidence list | No confidence, no evidence tracing |
| **Knowledge base** |  ChromaDB with embeddings; retrieves definitions, entity examples, relationship patterns | Static keyword lists only |
| **Machine learning component** |  Local SLM (Hugging Face / Ollama) for refinement and implicit relationship inference | No ML – purely symbolic rules |
|**Multi‑sentence / context** |  Shared context object across multiple inputs; entities/relationships are merged incrementally | Single sentence only – no cross‑sentence merging |

## 3. Behaviour Tree – A Key Differentiator

Our system uses a **Behaviour Tree** (implemented in `app/behaviour_tree/`) to control the execution flow. This provides several advantages over the linear, hard‑coded pipeline used in the paper:

| Behaviour Tree Feature | Benefit |
|------------------------|---------|
| `SequenceNode` | Guarantees that validation, SLM refinement, and JSON building happen in strict order; early failure stops the pipeline cleanly. |
| `FallbackDecorator` | If simple rule‑based validation (`HasRelationshipNode`) fails, the tree automatically retries with SLM refinement. |
| `ConfidenceThresholdDecorator` | The SLM is invoked only when overall confidence falls below a threshold (or always, depending on `SLM_ALWAYS_REFINE`). |
| `CacheDecorator` | SLM results are cached – repeated runs on similar input do not re‑query the LLM, saving time. |
| `RetryDecorator` | On transient SLM failures, the node is retried once before giving up. |
| `ExplainDecorator` | Every step is logged (success/failure), producing a trace that explains why the pipeline reached its final output. |

The paper’s implementation has no equivalent – it follows a rigid sequence of tokenisation → tagging → chunking → parsing → rule application. There is no conditional logic, no fallback, no caching, and no ability to skip expensive steps when confidence is already high.

### 4. Strengths and Limitations

#### Proposed System
**Strengths:**
- **Robustness to ambiguity** – combining multiple evidence sources reduces errors caused by syntactic variations.
- **Explainability** – each extracted element carries a confidence score and a list of evidence (e.g., `["rule", "dependency", "rag"]`).
- **Adaptability** – the knowledge base can be expanded with new domain‑specific patterns; SLM can be fine‑tuned for better accuracy.
- **Multi‑sentence processing** – the shared context object allows the system to incrementally build an ER model from several natural language requirements.

**Limitations:**
- **No primary key detection** (unlike the paper’s rule‑based method).
- Relies on a spaCy model (≈ 40–50 MB) and optional SLM (GPU or sufficient RAM).

#### Btoush & Hammad (2015)
**Strengths:**
- **Simplicity** – entirely rule‑based, no external ML models or large dependencies.
- **Primary key detection** – explicit, simple rules for identifying key attributes.
- **Transparency** – all heuristics are human‑readable and can be inspected directly.

**Limitations:**
- **No confidence scoring** – the system cannot distinguish between reliable and uncertain extractions.
- **Brittleness** – rules often fail on sentences that do not match the exact patterns.
- **Poor handling of conjunctions and complex sentences** – e.g., “enrolls and submits” may be partially missed.
- **No learning or adaptation** – adding new knowledge requires manual rule writing.

### 5. Conclusion

Proposed System represents a **significant evolution** beyond the purely heuristic approach described by Btoush and Hammad. By integrating dependency parsing, a retrievable knowledge base, and a local SLM, we achieve higher robustness, explainability, and adaptability. The addition of a shared context object also enables multi‑sentence requirement processing – a limitation that the original paper explicitly acknowledges. While the paper’s simple rules for primary key detection remain valuable, our hybrid architecture offers a more practical foundation for real‑world ER extraction from natural language.

### 6. Future Scope

Building on this comparison, the following enhancements are planned to further surpass the state‑of‑the‑art:

1. **Primary key detection** – implement the paper’s Rule 4:
   - Detect adverb `“uniquely”` → mark the associated attribute as a primary key.
   - Match pattern `“Subject + possessive verb + adjective + Object”` → treat the object as a key attribute.

2. **Coreference resolution** – integrate spaCy’s neural coreference resolution (or a lightweight rule‑based component) to link pronouns and definite descriptions across multiple sentences.

3. **Aggregation / composition detection** – extend the relationship lexicon to include verbs like *“consists of”*, *“contains”*, *“comprises”*, and model them as composite relationships.

4. **Benchmarking** – systematically evaluate Proposed System on the same or similar example specifications used in the paper (e.g., library management system) to quantify improvements in precision, recall, and F1‑score.
