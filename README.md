# HR Policy Assistant – AZ4C Campus Assignment Level 4

## Project Overview

The HR Policy Assistant is a Retrieval-Augmented Generation (RAG) application that answers employee questions using information from the Tarangini Softworks HR handbook.

It retrieves relevant policy sections using hybrid search and generates answers grounded in the retrieved handbook content. Each supported answer includes its corresponding section. If the handbook does not cover a question, the assistant should respond with **"Please ask HR"** instead of guessing.

## Features

- Answers employee questions using the HR handbook.
- Heading-based and paragraph-level document chunking.
- BM25 keyword retrieval and vector search.
- Cosine similarity for semantic retrieval.
- Reciprocal Rank Fusion (RRF) for combining search rankings.
- Section references in generated answers.
- Filtering of superseded policies.
- Handling of unsupported questions.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Library | Sentence Transformers |
| Vector Operations | NumPy |
| Keyword Search | BM25 (`rank-bm25`) |
| Semantic Search | Cosine Similarity |
| Ranking | Reciprocal Rank Fusion (RRF) |
| LLM Integration | OpenAI-compatible API |
| Local LLM Runtime | Ollama (llama3.2) |
| Testing | Pytest |

## Project Structure

```text
AZ4C-RAG_ASSISTANT/
│
├── assistant/
│   ├── __init__.py
│   ├── bm25_search.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── llm.py
│   ├── qa.py
│   └── retrieval.py
│
├── data/
│   ├── generate.py
│   ├── handbook.md
│   └── sample_qa.json
│
├── tests/
│   ├── test_additional.py
│   └── test_sample.py
│
├── .gitignore
├── conftest.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

## Your Notes

### 1. How to Run the Assistant

**Requirements:**

- Python 3.10 or newer
- Git
- An LLM endpoint compatible with the project's configuration

#### Step 1: Clone the repository

```bash
git clone https://github.com/richab2005/AZ4C-RAG_ASSISTANT.git
cd AZ4C-RAG_ASSISTANT
```

#### Step 2: Create and activate a virtual environment

```bash
python -m venv .venv
```

For Windows:

```cmd
.venv\Scripts\activate
```

#### Step 3: Install dependencies

Install the required Python libraries:

```bash
pip install -r requirements.txt
```

The main dependencies are:

- `numpy` – Vector operations and similarity calculations.
- `sentence-transformers` – Generates semantic embeddings using the all-MiniLM-L6-v2 model.
- `rank-bm25` – Performs keyword-based retrieval.
- `pytest` – Runs automated tests.

The Sentence Transformers library downloads the embedding model when it is first used.

#### Step 4: Generate the handbook

Use the email address associated with your AZ4C invitation:

```bash
python data/generate.py --me richabajari@gmail.com
```

This generates the handbook and sample question data required by the assistant.

#### Step 5: Configure the LLM

The application supports an OpenAI-compatible endpoint through environment variables:

- `LLM_BASE_URL`
- `LLM_MODEL`
- `LLM_API_KEY`

**Local execution using Ollama**

1. Install Ollama from https://ollama.com/
2. Download the Llama model:

```bash
ollama pull llama3.2
```

3. Start the Ollama service if it is not already running:

```bash
ollama serve
```

The default configuration uses:

```text
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=llama3.2
```

For another compatible LLM provider, configure the environment variables according to its endpoint, model and API key requirements.

Do not hard-code or commit API keys.

#### Step 6: Run the assistant

Run the following command from the project root:

```bash
python -c "from assistant.qa import answer; print(answer('How many casual leave days do employees get annually?'))"
```

The `answer()` function returns a dictionary containing the generated answer and its corresponding handbook section.

**Example response format:**

```python
{
    "answer": "Employees receive 7 casual leave days annually.",
    "section": "4.1 Casual leave"
}
```

The example illustrates the response format. Actual policy values depend on the generated handbook.

#### Step 7: Run the tests

Run the original sample tests:

```bash
python -m pytest -v tests/test_sample.py
```

Run the additional tests:

```bash
python -m pytest -v tests/test_additional.py
```

Run the complete test suite:

```bash
python -m pytest -v
```

**Recorded test results:**

| Test Suite | Passed | Failed |
|---|---:|---:|
| Original sample tests | 8 | 0 |
| Additional tests | 23 | 4 |

Some additional cases involving leave carry-forward, Tuesday work-from-home restrictions, unsupported transport questions and mixed supported/unsupported questions still need improvement.

### 2. What Was Hardest and How I Solved It

**Choosing an effective retrieval strategy**

One of the main challenges was retrieving the correct policy information when employees phrase questions differently from the handbook.

To address this, I implemented hybrid retrieval by combining BM25 keyword search and vector search using Sentence Transformers. BM25 helps identify exact keywords and policy terms, while vector search identifies semantically similar content.

Reciprocal Rank Fusion combines the rankings from both retrieval methods to identify relevant chunks.

**Preserving document structure**

The handbook contains numbered sections, paragraphs, tables and appendices. Splitting it without retaining section information could result in missing context or incorrect section references.

I implemented heading-based and paragraph-level chunking to preserve policy sections and their references. Long text is further split into sentences, while Markdown tables are kept together where possible.

**Preventing unsupported answers**

Another challenge was ensuring that the assistant does not invent HR policies or use outdated information.

I used context-based LLM instructions, section validation and superseded-policy filtering to reduce unsupported answers. The assistant is instructed to respond with "Please ask HR" when the handbook does not provide the requested information.

Testing also revealed cases where retrieval and answer validation need further improvement.

### 3. What I Would Improve With More Time

- Improve table-aware chunking and retrieval.
- Add a reranking stage to improve retrieval relevance.
- Cache embeddings to reduce repeated computation and improve response time.
- Improve handling of multi-part questions.
- Strengthen unsupported-question detection and refusal behaviour.
- Expand testing with more paraphrased questions and edge cases.
- Improve overall retrieval and answer accuracy.

### 4. How I Used AI Tools

AI tools, including ChatGPT, were used as development assistance to understand RAG concepts, explore chunking and retrieval approaches, debug implementation issues, review code and improve documentation.

I reviewed the implementation and test results during development. The final solution and its limitations are documented honestly.

## Research

Refer to [RESEARCH.md](RESEARCH.md) for the comparison of chunking and retrieval strategies, hallucination prevention, evaluation questions, test results and future improvements.