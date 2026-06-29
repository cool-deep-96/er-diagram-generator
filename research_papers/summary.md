# Literature Survey and Research Gap

## 1. Generating ER Diagrams from Requirement Specifications Based on Natural Language Processing (2015)

**Authors:** Btoush & Hammad

**Paper**
“[Generating ER Diagrams from Requirement Specifications Based on Natural Language Processing](https://www.researchgate.net/figure/Generating-ER-from-Natural-Language-Processing_fig1_275952818)”.*

### Objective

Generate Entity Relationship diagrams automatically from natural language software requirements using traditional NLP techniques.

### Methodology

* Sentence Segmentation
* Tokenization
* POS Tagging
* Chunking
* Parsing
* Heuristic Rules

### Strengths

* One of the earliest complete NLP→ER systems.
* Clearly defined heuristic rules.
* Generates entities, relationships and attributes.

### Limitations

* Rule-based only.
* No machine learning.
* No confidence estimation.
* No multi-sentence understanding.
* No explainability.
* Static knowledge.
* No contextual reasoning.

---

## 2. Generating Entity Relationship Diagram from Requirement Specifications using NLP

**Paper**

https://www.semanticscholar.org/paper/Generating-Entity-Relationship-Diagram-from-based-Kashmira-Sumathipala/62a1702adf6bdb061b029e0f63050ac379ad6d4e

### Objective

Automatically generate ER diagrams from requirement specifications using Natural Language Processing.

### Methodology

* NLP preprocessing
* POS tagging
* Rule-based extraction
* Entity and relationship identification

### Strengths

* Simple architecture.
* Easy implementation.

### Limitations

* Limited semantic understanding.
* Rule dependent.
* Does not handle complex requirements well.
* Limited scalability.

---

## 3. Data Transformation to Construct a Dataset for Generating Entity-Relationship Model from Natural Language (2023)

**Paper**

https://arxiv.org/abs/2312.13694

### Objective

Construct a large-scale dataset for training deep learning models capable of generating ER models from natural language.

### Methodology

* Convert Text-to-SQL datasets into NL2ERM datasets.
* Train Information Extraction models.

### Contribution

* Introduces benchmark datasets.
* Enables deep learning approaches for NL2ERM.

### Limitations

* Focuses on dataset construction rather than complete software design.
* Does not address explainability or reasoning.

---

## 4. AI Assisted System for Automated Evaluation of Entity Relationship Diagrams (2025)

**Paper**

https://www.mdpi.com/2504-2289/10/1/2

### Objective

Automatically evaluate student-created ER diagrams using Large Language Models.

### Methodology

* LLM-generated reference ER diagram.
* Semantic comparison.
* Automatic scoring.

### Contribution

* AI-assisted ER evaluation.
* Automated grading.

### Limitations

* Focuses on evaluation rather than generation.
* Does not propose an ER extraction framework.

---

## 5. Web Application for Generating Entity Relationship Diagrams with Natural Language Processing (2025)

**Paper**

https://www.researchgate.net/publication/388953059_Web_application_for_Generating_Entity-Relationship_Diagrams_with_Natural_Language_Processing

### Objective

Generate ER diagrams using NLP and Large Language Models through a web application.

### Methodology

* NLP
* Large Language Models
* Interactive interface

### Contribution

* Demonstrates practical ER generation using LLMs.

### Limitations

* Limited discussion of reasoning process.
* Limited explainability.
* No confidence fusion.
* No modular architecture.

---

## 6. Automated UML Class Diagram Generation from Textual Requirements (2024)

**Paper**

https://joiv.org/index.php/joiv/article/view/3482/0

### Objective

Generate UML class diagrams directly from natural language requirements.

### Methodology

* NLP
* Requirement analysis
* Diagram generation

### Contribution

* Automatic UML generation.

### Limitations

* Focused on UML.
* Does not address ER generation.
* Limited contextual reasoning.

---

## 7. Class Diagram Generation from Text Requirements using NLP (2021)

**Paper**

https://nchr.elsevierpure.com/en/publications/class-diagram-generation-from-text-requirements-an-application-of/

### Objective

Generate UML class diagrams from software requirements.

### Contribution

* Automatic class extraction.
* Relationship identification.

### Limitations

* UML only.
* No database design.
* No RAG.
* No confidence reasoning.

---

# Research Gap

After reviewing the existing literature, several common limitations can be identified.

Most existing approaches:

* rely primarily on heuristic rules or standalone NLP pipelines.
* process only individual sentences.
* have limited contextual understanding.
* do not maintain shared context across multiple requirements.
* lack confidence estimation mechanisms.
* provide little or no explainability.
* are difficult to extend to different domains.
* generate only a single software artefact (ER or UML).

Although recent studies employ Large Language Models, they typically rely on prompt-based generation without deterministic validation or structured reasoning.

---

# Proposed Research

The proposed work is significantly broader than an ER diagram generator.

We propose an **AI-Based Software System Designer**, where automatic ER generation is the first module.

The proposed framework introduces:

* Hybrid Rule-Based + Dependency Parsing + RAG + Local SLM architecture.
* Behaviour Tree-based reasoning and execution control.
* Confidence-driven decision making (to be extended with dynamic reward-penalty scoring).
* Shared context for multi-sentence requirement understanding.
* Explainable inference through evidence tracing.
* Modular architecture for future software design artefacts.

---

# Future Modules

The AI-Based Software System Designer is planned to evolve through multiple modules:

1. Database Design (Current Work)

   * ER Diagram Generation

2. Relational Schema Generation

3. SQL vs NoSQL Recommendation

4. UML Diagram Generation

5. API Specification Generation

6. Software Architecture Recommendation

7. End-to-End AI-Assisted Software System Design

---

# Key Difference

Unlike existing research, which generally focuses on solving a single modelling task (ER or UML generation), the proposed work aims to build a reusable AI-driven requirement understanding engine that can support multiple software design activities. The current research focuses on the first module—automatic database design through ER model generation—while establishing the architectural foundation for future modules.
