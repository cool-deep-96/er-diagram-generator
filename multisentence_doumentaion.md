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
