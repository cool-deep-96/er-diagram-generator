# Hybrid Rule + RAG + SLM ER Diagram Generator

## 1. Project Goal

This project converts a natural-language requirement into a structured Entity Relationship (ER) representation.

Example input:

```text
A student enrolls in courses and submits assignments while teachers evaluate assignments
```

Expected output:

```json
{
  "entities": [
    {"name": "student", "confidence": 0.65},
    {"name": "course", "confidence": 0.817},
    {"name": "assignment", "confidence": 0.666},
    {"name": "teacher", "confidence": 0.65}
  ],
  "relationships": [
    {
      "source": "student",
      "target": "course",
      "name": "enroll",
      "cardinality": "unknown",
      "strength": "strong",
      "confidence": 0.9
    }
  ],
  "attributes": [],
  "warnings": []
}
```

The system is designed as a hybrid AI pipeline:

- Rule-based checks provide fast deterministic signals.
- spaCy extracts noun phrases, verbs, and dependency relationships.
- ChromaDB stores ER knowledge as a vector database.
- RAG retrieves relevant ER knowledge.
- A local SLM refines the result using either Hugging Face or Ollama.
- A behavior tree controls validation, fallback, refinement, and output generation.
- NetworkX creates a graph representation of the final ER structure.

## 2. Requirement Alignment

| Requirement | Implementation |
| --- | --- |
| Rule-based + RAG ER generator | `TokenClassifier`, `KnowledgeRetriever`, `ERPipeline` |
| More general than hardcoded keywords | RAG retrieval + SLM refinement adds semantic reasoning |
| Local SLM support | `LocalLLMClient` supports Hugging Face and Ollama |
| Switch LLM easily | `LLM_PROVIDER` in `app/config/settings.py` |
| Behavior tree should be practical and dynamic | `BehaviourTreeEngine` uses sequence, fallback, decorators, and SLM refinement |
| Decorators | `RetryDecorator`, `FallbackDecorator`, `CacheDecorator`, `ExplainDecorator`, `ConfidenceThresholdDecorator` |
| Inference | `LocalLLMClient.infer_er_details()` |
| Normalized weights | `WeightAssigner` combines rule, dependency, RAG, SLM, and consistency scores |
| Multiple relationships | `ERGraphBuilder` uses `networkx.MultiDiGraph` |
| Weak/strong relationships | Relationship strength is inferred in `ERPipeline._infer_strength()` |
| Cardinality detection | Explicit modifiers and text patterns infer `1:1`, `1:N`, `N:1`, `M:N`, or `unknown` |
| Final JSON output | `JSONGenerator` |
| Graph output | `ERGraphBuilder` |

## 3. High-Level System Flow
```mermaid
flowchart TD
    A[User natural language input] --> B[ERPipeline.run]
    B --> C[Load ER knowledge into ChromaDB]
    C --> D[spaCy phrase extraction]
    D --> E[Phrase cleaning and normalization]
    E --> F[Dependency mapping]
    F --> G[Token classification]
    G --> H[RAG retrieval from vector DB]
    H --> I[Build initial ER context]
    I --> J[Behavior tree]
    J --> K[Local SLM refinement]
    K --> L[Merge SLM output with rule/RAG output]
    L --> M[Generate ER JSON]
    M --> N[Build NetworkX MultiDiGraph]
    N --> O[Return JSON + graph + debug context]
```

## 4. Main Pipeline Algorithm

The central orchestrator is `app/pipeline.py`.

### Responsibility

`ERPipeline` connects every subsystem:

1. Loads knowledge.
2. Extracts phrases and dependencies.
3. Classifies tokens.
4. Retrieves RAG context.
5. Runs the behavior tree.
6. Calls SLM refinement.
7. Builds final ER JSON.
8. Builds the ER graph.

### Flow

```mermaid
flowchart TD
    A[Input text] --> B[PhraseExtractor.extract]
    A --> C[DependencyMapper.map_relationships]
    B --> D[PhraseCleaner.clean_noun_phrase]
    B --> E[PhraseCleaner.clean_verb]
    D --> F[TokenClassifier.classify entity/cardinality]
    E --> G[TokenClassifier.classify relationship]
    C --> H[Dependency entities and relationships]
    F --> I[Accepted entity candidates]
    G --> J[Relationship candidates]
    I --> K[KnowledgeRetriever query]
    J --> K
    K --> L[Initial context]
    L --> M[BehaviourTreeEngine.run]
    M --> N[SLM refinement]
    N --> O[Merge SLM entities, relationships, attributes]
    O --> P[JSONGenerator.generate]
    P --> Q[ERGraphBuilder.build]
```

## 5. Configuration Module

File: `app/config/settings.py`

### Responsibility

This file controls runtime behavior without changing pipeline code.

Important settings:

```python
LLM_PROVIDER = "huggingface"  # "huggingface", "ollama", or "none"
HF_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
HF_DEVICE = "cuda"
HF_LOCAL_FILES_ONLY = True
SLM_ALWAYS_REFINE = True
```

### Flow

```mermaid
flowchart TD
    A[settings.py] --> B{LLM_PROVIDER}
    B -->|huggingface| C[Use Transformers model]
    B -->|ollama| D[Call Ollama API at localhost:11434]
    B -->|none| E[Skip SLM and use fallback pipeline]
    A --> F[Inference weights]
    A --> G[Acceptance thresholds]
    A --> H[ChromaDB and data paths]
```

## 6. Knowledge Base and Vector DB

Files:

- `data/knowledge_base.json`
- `app/knowledge/chroma_client.py`
- `app/knowledge/knowledge_loader.py`
- `app/knowledge/retriever.py`

### Responsibility

The knowledge system gives the project ER-domain memory.

The JSON knowledge base contains:

- ER definitions
- entity examples
- relationship examples
- cardinality rules
- attribute patterns
- weak/strong relationship patterns
- education and ecommerce examples

`KnowledgeLoader` inserts this into ChromaDB. `KnowledgeRetriever` queries ChromaDB and returns:

- document text
- metadata type
- vector distance
- normalized confidence score

### Flow

```mermaid
flowchart TD
    A[data/knowledge_base.json] --> B[KnowledgeLoader]
    B --> C[ChromaClient]
    C --> D[Embedding function]
    D --> E[ChromaDB collection]
    F[Query text/token] --> G[KnowledgeRetriever.query]
    G --> E
    E --> H[Relevant ER knowledge]
    H --> I[Confidence score from vector distance]
```

### Offline Support

`ChromaClient` tries to use SentenceTransformer embeddings when enabled. If that is unavailable, it falls back to a deterministic hash embedding so the project can still run offline.

## 7. Tokenizer and NLP Module

Files:

- `app/tokenizer/phrase_extractor.py`
- `app/tokenizer/cleaner.py`
- `app/tokenizer/dependency_mapper.py`
- `app/tokenizer/classifier.py`
- `app/tokenizer/weight_assigner.py`

### Responsibility

This module converts raw text into semantic candidates:

- noun phrases become entity candidates
- verbs become relationship candidates
- modifiers become cardinality candidates
- dependency parsing maps subject-verb-object relations

### Phrase Extraction Flow

```mermaid
flowchart TD
    A[Input text] --> B[spaCy NLP model]
    B --> C[Extract noun chunks]
    B --> D[Extract VERB/AUX tokens]
    C --> E[Noun phrase candidates]
    D --> F[Relationship verb candidates]
```

### Cleaning Flow

```mermaid
flowchart TD
    A[Raw noun phrase] --> B[Remove articles]
    B --> C[Detect cardinality words]
    C --> D[Extract main noun as entity]
    D --> E[Return entity + modifiers]
```

### Dependency Mapping Flow

```mermaid
flowchart TD
    A[Input text] --> B[spaCy dependency parser]
    B --> C[Find verbs]
    C --> D[Find subject]
    C --> E[Find object]
    D --> F{Subject and object found?}
    E --> F
    F -->|yes| G[Create relationship candidate]
    F -->|no| H[Skip incomplete relation]
```

### Classification and Weighting Flow

```mermaid
flowchart TD
    A[Token candidate] --> B[Rule evidence]
    A --> C[Dependency evidence]
    A --> D[RAG evidence]
    A --> E[SLM evidence if available]
    B --> F[WeightAssigner]
    C --> F
    D --> F
    E --> F
    F --> G[Normalized confidence]
    G --> H[ENTITY / RELATIONSHIP / CARDINALITY / ATTRIBUTE / UNKNOWN]
```

The normalized score uses:

```text
final_score =
  rule_score * 0.20 +
  dependency_score * 0.25 +
  rag_score * 0.25 +
  slm_score * 0.25 +
  consistency_score * 0.05
```

## 8. Local SLM Inference Module

File: `app/inference/local_llm.py`

### Responsibility

`LocalLLMClient` adds semantic reasoning using a small local language model.

Supported providers:

- Hugging Face Transformers
- Ollama
- none

### Hugging Face Flow

```mermaid
flowchart TD
    A[ER context + retrieved knowledge] --> B[Build JSON-only prompt]
    B --> C[Resolve local HF model path]
    C --> D[Load tokenizer and model]
    D --> E[Apply chat template if available]
    E --> F[Generate text]
    F --> G[Extract JSON]
    G --> H[Return SLM ER suggestions]
```

### Ollama Flow

```mermaid
flowchart TD
    A[ER context + retrieved knowledge] --> B[Build JSON-only prompt]
    B --> C[POST to Ollama /api/generate]
    C --> D[Receive generated response]
    D --> E[Extract JSON]
    E --> F[Return SLM ER suggestions]
```

### Why SLM Is Used

The SLM helps with:

- ambiguous entity detection
- implicit relationships
- missing cardinality
- weak vs strong relationship classification
- attribute correction
- validation of rule/RAG output

The current behavior can force SLM refinement every run using:

```python
SLM_ALWAYS_REFINE = True
```

## 9. Behavior Tree Module

Files:

- `app/behaviour_tree/nodes.py`
- `app/behaviour_tree/engine.py`

### Responsibility

The behavior tree controls the decision process. It avoids placing all logic in one long `if-else` block.

Implemented node types:

- `SequenceNode`
- `SelectorNode`
- `ConditionNode`
- `ActionNode`
- `DecoratorNode`

Implemented decorators:

- `RetryDecorator`
- `ConfidenceThresholdDecorator`
- `FallbackDecorator`
- `CacheDecorator`
- `ExplainDecorator`

### Flow

```mermaid
flowchart TD
    A[Start behavior tree] --> B[Validate entities]
    B --> C{Relationships exist?}
    C -->|yes| D[Continue]
    C -->|no| E[Try SLM fallback]
    D --> F[Refine with SLM]
    E --> F
    F --> G[Build ER JSON]
    G --> H[Return success/failure]
```

### Why Behavior Tree Fits This Project

ER extraction is not a single deterministic step. Some sentences are easy, while others need inference. The behavior tree allows the project to decide:

- whether required information exists
- whether fallback is needed
- whether SLM should refine the context
- whether final JSON can be built

## 10. ER JSON Output Module

File: `app/output/json_generator.py`

### Responsibility

This module creates the final structured ER output.

Output format:

```json
{
  "entities": [],
  "relationships": [],
  "attributes": [],
  "warnings": []
}
```

### Flow

```mermaid
flowchart TD
    A[Accepted entities] --> D[JSONGenerator.generate]
    B[Accepted relationships] --> D
    C[Detected attributes] --> D
    E[Warnings] --> D
    D --> F[Final ER JSON]
```

Warnings are used when the system accepts uncertain elements or cannot build a complete ER structure.

## 11. Graph Builder Module

File: `app/graph_builder/er_graph.py`

### Responsibility

The graph builder converts final relationships into a graph.

It uses:

```python
networkx.MultiDiGraph
```

This is important because two entities can have multiple relationships.

Example:

```text
student --enroll--> course
student --submit--> assignment
teacher --evaluate--> assignment
```

### Flow

```mermaid
flowchart TD
    A[Final ER relationships] --> B[Create MultiDiGraph]
    B --> C[Add source entity node]
    B --> D[Add target entity node]
    C --> E[Add edge with metadata]
    D --> E
    E --> F[Graph contains relationship label, cardinality, strength, confidence, evidence]
```

## 12. Testing Strategy

Files:

- `tests/test_cases.py`
- `tests/pipeline_runner.py`
- `tests/run_all.py`

### Test Coverage

The tests cover:

- simple relationship extraction
- multiple relationships
- cardinality detection
- weak relationship detection
- attribute extraction
- invalid/no-complete-ER input

### Flow

```mermaid
flowchart TD
    A[tests/run_all.py] --> B[Load knowledge]
    B --> C[PipelineRunner]
    C --> D[Loop through TEST_CASES]
    D --> E[Run ERPipeline]
    E --> F[Print extracted phrases]
    E --> G[Print classified tokens]
    E --> H[Print ER JSON]
    E --> I[Print graph edges]
```

## 13. End-to-End Example

Input:

```text
A customer places many orders
```

Processing:

1. spaCy extracts noun phrases: `customer`, `orders`.
2. spaCy extracts verb: `places`.
3. Cleaner normalizes `orders` to `order`.
4. Cleaner detects `many` as cardinality.
5. Dependency mapper builds `customer --place--> order`.
6. RAG retrieves customer/order/cardinality knowledge.
7. Classifier assigns weighted confidence.
8. SLM refines the ER context.
9. Behavior tree validates and builds final ER JSON.
10. Graph builder creates a `MultiDiGraph`.

Expected relationship:

```json
{
  "source": "customer",
  "target": "order",
  "name": "place",
  "cardinality": "1:N",
  "strength": "strong",
  "confidence": 0.9
}
```

## 14. Current Strengths

- Modular pipeline.
- Works without SLM using fallback logic.
- Supports Hugging Face and Ollama.
- Can use GPU for Hugging Face models.
- Uses RAG from a vector database.
- Uses behavior tree instead of plain procedural control flow.
- Produces structured JSON and graph output.
- Handles multiple relationships using `MultiDiGraph`.
- Includes confidence and evidence for explainability.

## 15. Multi-Line Requirement Support With Shared Context

Real requirements are often written as multiple sentences instead of one simple line. For example:

```text
A library contains libraries, books, authors and patrons.
Libraries are described by libname and location.
Books are described by title and pages.
A library can hold many books.
The book can appear in many libraries.
```

To support this style, the pipeline uses a `shared context object` for the complete requirement. Instead of treating every sentence as an isolated input, each sentence is processed individually and then merged into one common ER context.

The shared context stores:

- discovered entities across all sentences
- normalized singular entity names, such as `Books` to `book`
- attributes found from patterns like `described by`
- relationships discovered in different sentences
- recent entities for resolving references such as `it`, `they`, and `them`
- combined cardinality evidence, such as two opposite `many` relationships becoming `M:N`
- retrieved RAG knowledge for both sentence-level and paragraph-level understanding

This is useful because ER requirements often distribute information across sentences. One sentence may introduce entities, another may define attributes, and later sentences may describe cardinality. A shared context allows the system to remember earlier information and use it while processing later sentences.

For this project, shared context improves:

- multi-sentence requirement handling
- pronoun and reference resolution
- attribute extraction from descriptive sentences
- relationship merging across repeated entity pairs
- stronger cardinality inference
- explainability, because evidence can be tracked from sentence to sentence

This makes the system closer to real-world requirement analysis, where users describe database requirements in paragraphs rather than isolated sentences.

## 16. Current Limitations

- Cardinality is still basic for complex sentences.
- Attribute detection is rule-assisted and can be improved with better SLM prompts.
- SLM output quality depends on the local model.
- Full test runs are slower when `SLM_ALWAYS_REFINE = True`.
- spaCy dependency parsing can miss complex or unusual sentence structures.
- Chroma retrieval quality depends on the size and quality of `knowledge_base.json`.

## 17. Future Improvements

- Add better schema validation for SLM JSON output.
- Add stronger cardinality reasoning using SLM + RAG examples.
- Add ER diagram image export.
- Add a CLI input mode so users can type custom requirements.
- Add unit tests with assertions instead of print-only tests.
- Improve weak entity detection.
- Store SLM evidence inside token-level scores.
- Add domain-specific knowledge packs, such as education, ecommerce, hospital, and library.

## 18. How To Run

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

Switch LLM provider in `app/config/settings.py`:

```python
LLM_PROVIDER = "huggingface"
# LLM_PROVIDER = "ollama"
# LLM_PROVIDER = "none"
```

## 19. One-Line Summary

This project is a hybrid ER modeling assistant that combines rules, dependency parsing, RAG, local SLM inference, behavior-tree decision control, and graph generation to convert natural-language requirements into structured ER JSON and graph output.
