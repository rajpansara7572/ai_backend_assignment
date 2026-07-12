# Engineering Approach Document

This document outlines the core design decisions, architectural patterns, and trade-offs considered while building the Medical Device QA AI Backend.

## 1. Data Model
The overarching data model is split into two distinct tiers to accommodate the vastly different characteristics of our data:
1. **Relational / Structured**: The parsed hierarchical document nodes and user selections are inherently relational. They require rigorous constraints, foreign keys, and structured querying, which is handled securely by an ACID-compliant engine.
2. **Document-Oriented / Unstructured**: The LLM outputs (QA test cases) are variable in length, dynamic, and potentially deeply nested. Relying on a NoSQL database prevents our SQL schema from needing constant migrations every time the LLM prompt's JSON output structure evolves.

## 2. Markdown Parser Design
The Markdown parser (`app/services/markdown_parser.py`) uses a **Stack-based single-pass algorithm** to construct the node hierarchy natively in Python. 
- **Algorithm**: As the algorithm iterates through lines, it determines the depth of a heading by counting the `#` symbols. It pops elements off an active "stack" until it finds a parent with a higher tier (lower number), natively attaching the new node as a child. 
- **Modularity**: It is refactored into strict, single-responsibility helper functions (e.g., `is_image()`, `parse_heading()`).
- **Heuristics**: Simple regex heuristics discard non-essential tokens like inline images and ASCII table row borders, extracting only meaningful textual data to be fed into the LLM.

## 3. SQLite Schema (SQLAlchemy)
SQLite serves as the relational backbone. The schema consists of three core tables mapping to SQLAlchemy ORM models:
- `DocumentNode`: Represents a hierarchical document element. It uses an **Adjacency List Pattern** (self-referential `parent_id` foreign key) to model infinite levels of nested tree data natively in SQL. It collapses the raw heading and body text into a unified `content` column, simplifying full-text searches.
- `Selection`: Represents a user's action to group elements together. 
- `SelectionNode`: A many-to-many associative junction table. It includes an `order_index` to perfectly preserve the chronological ordering of how the user built their selection.

## 4. TinyDB Usage (NoSQL)
We chose TinyDB to act as our NoSQL storage layer for the generated LLM QA Test Cases.
- **Why TinyDB?**: It requires zero infrastructural overhead, saving data directly into a local `.json` file. It's incredibly fast to query on limited datasets and seamlessly integrates directly into Python workflows.
- **Structure**: We store the entire generated payload directly, along with the specific injected `prompt`, a timestamp, and references back to the SQLite ecosystem (`selection_id`, `node_ids`). 

## 5. LLM Prompt Design (Prompt Engineering)
The Gemini LLM prompt is engineered within `app/services/prompt_service.py` to minimize hallucinations and enforce strict structural outputs.
- **Persona Establishment**: Setting the model behavior as an "expert Medical Device QA Engineer" aligns the LLM's latent space toward strict, compliance-heavy technical writing.
- **Strict Schema Enforcement**: The prompt explicitly embeds a JSON schema containing `title`, `preconditions`, `steps`, `expected_result`, and `requirement_reference`. 
- **Deterministic Pipeline**: The prompt expressly forbids the LLM from appending conversational filler or Markdown blocks (` ```json `). This guarantees the text can be piped directly into `pydantic.model_validate_json()` without complex regex stripping.

## 6. Tradeoffs
- **SQLite vs. PostgreSQL**: SQLite was chosen for zero-configuration, seamless assignment reviews. However, SQLite struggles with concurrent deep writes. A production environment would trade the simplicity of SQLite for PostgreSQL to leverage advanced features like `ltree` for recursive parent-child tree queries.
- **Inline Text Processing vs. Vector Embeddings**: Currently, we inject raw text linearly into the prompt. While effective for small documents, it doesn't scale to massive PDF manuals. A trade-off was made prioritizing immediate accuracy over scaling; a production version would require chunking the text into a Vector Database.
- **Synchronous LLM Execution**: The Gemini API executes synchronously within the architecture, meaning the HTTP thread is blocked until the AI responds. This drastically limits maximum API throughput but vastly simplifies the assignment codebase.

## 7. Future Improvements
1. **Asynchronous Background Processing (Celery/Redis)**: Implement background tasks so the `/generate` endpoint immediately returns a `202 Accepted` and a `task_id`. The client can then long-poll or connect via WebSockets to stream the LLM response asynchronously.
2. **Retrieval-Augmented Generation (RAG)**: Replace the standard SQLite text search with an integration of a Vector Database (e.g., Pinecone or pgvector) to allow for semantic search across massive hardware manuals.
3. **Native Structured Outputs SDK**: Upgrade the Pydantic schemas to leverage the official Gemini Structured Outputs API native SDK integration. This mathematically guarantees 100% JSON schema adherence instead of relying entirely on text-based prompt instructions.
