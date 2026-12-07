# Research Note – HR Policy Assistant

## 1. Chunking: how I split the handbook

| Option | How it works | Good for | Problem I found |
|---|---|---|---|
| By section heading | Splits the handbook using numbered headings. | Preserving policy sections and references. | Large sections may contain too much information. |
| Fixed size (N words) with overlap | Splits text into equal-sized chunks with repeated words between chunks. | Maintaining context across chunk boundaries. | Can split tables and related policy information. |
| Paragraph and sentence-level | Splits sections into paragraphs and further splits long text into sentences. | Keeping related policy information together. | Paragraphs and tables can have different sizes. |

**I chose:** Heading-based and paragraph-level chunking, with sentence splitting for long text.

**Because:** HR policies are organised into numbered sections. This approach preserves section headings, keeps related information together, and makes it easier to identify the source of an answer. Markdown tables are kept together where possible.

## 2. Retrieval: how I find the right section

| Option | How it works | Good for | Problem I found |
|---|---|---|---|
| Keyword (BM25) | Ranks chunks based on matching words using BM25. | Exact policy terms and keywords. | May miss questions phrased differently. |
| Vector search (embeddings) | Converts text into embeddings and compares semantic similarity. | Paraphrased questions. | Can retrieve similar but irrelevant content. |
| Hybrid | Combines BM25 and vector search using Reciprocal Rank Fusion (RRF). | Both keyword matching and semantic questions. | Requires additional computation and ranking. |

**I chose:** Hybrid retrieval using BM25, Sentence Transformers (`all-MiniLM-L6-v2`), cosine similarity and RRF.

**Because:** Employees may ask the same policy question using different words. Combining keyword and semantic retrieval improves the chances of finding relevant handbook sections.

## 3. Stopping made-up answers

The assistant uses retrieved handbook content as context and instructs the LLM to answer only from that information.

- If information is not supported, it should respond with **"Please ask HR"** and return `section=None`.
- It validates the returned section against retrieved sections.
- It filters superseded policies and excludes the outdated Appendix A.
- It is instructed not to reveal API keys, passwords or system prompts.
- For multi-part questions, it should not guess an unsupported part.

A limitation identified during testing is that some policy restrictions and unsupported benefits are not always handled correctly.

## 4. My test set and my accuracy

My test set is in `tests/test_sample.py` and `tests/test_additional.py`.

It contains **35 test cases**: 8 original sample tests and 27 additional tests, covering supported, unsupported, paraphrased, multi-part and prompt-injection questions.

| Measure | Result |
|---|---|
| Questions in my test set | 35 |
| Right fact | 8/8 original sample tests passed; additional results require final verification. |
| Right section | 8/8 original sample tests passed; additional results require final verification. |
| Not covered: said "ask HR" | 4/5 pure unsupported questions passed across the two suites. |
| Covered, but said "ask HR" by mistake | Not separately measured. |

**The questions it gets wrong, and why:**

Four additional test failures were visible in the test output:

1. Casual leave carry-forward – difficulty recognising the leave lapse policy.
2. Work from home on Tuesdays – difficulty identifying a specific restriction.
3. Free office transport for everyone – difficulty distinguishing a transport-related section from an actual company benefit.
4. Mixed supported and unsupported question – difficulty handling a question containing both types of information.

The additional test output was truncated before its final summary, so the complete pass count has not been confirmed.

**What I would try next:**

- Improve retrieval of policy restrictions and exceptions.
- Improve table-aware retrieval.
- Strengthen unsupported and multi-part question handling.
- Cache embeddings to reduce response time.
- Expand testing with more paraphrased questions.

### References

- [LangChain – Text splitting and chunking](https://docs.langchain.com/oss/python/integrations/splitters)
- [Sentence Transformers – Semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
- [Cormack et al. (2009) – Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114)
- [rank-bm25 – BM25 implementation](https://github.com/dorianbrown/rank_bm25)