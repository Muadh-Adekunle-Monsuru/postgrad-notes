
==populate vector db with most popular cyberattacks==

**Retrieval-augmented generation (RAG)** gives a large language model access to relevant source material when it answers a question. The application searches a knowledge source, adds the retrieved evidence to the model's input, and asks the model to answer using that evidence. In a typical application, adding or updating documents changes what the system can retrieve without retraining the LLM.

A useful way to remember the components: **the embedding model represents the content, the index speeds up lookup, the retriever selects evidence, and the LLM writes the answer.** The original RAG research combined knowledge held in model parameters with a searchable external collection. [Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html)

## 1. Why use RAG?

| Problem | What happens with an LLM on its own | How retrieval helps |
|---|---|---|
| **Hallucination** | The model can produce a plausible claim, quotation, or citation without evidence. | Retrieved passages give the model evidence to work from and the reader something to verify. |
| **Training knowledge cutoff** | The model may have incomplete knowledge of events or changes after its training data was collected. | An updated source can provide newer information at answer time. Freshness depends on how quickly the source and its searchable copy are updated. |
| **Private or specialized knowledge** | An internal policy, support manual, or project document may never have appeared in training. | The application can search authorized sources and provide the relevant sections. |
| **Traceability** | The reader may have no way to tell where an answer came from. | The application can attach a source title, section, page, or timestamp to a claim. |

**Grounding** means the answer's claims are supported by the supplied evidence. Retrieval can reduce unsupported claims, but errors can still come from missing evidence, outdated documents, poor search results, or a model misreading a correct passage. A citation is useful only if its source actually supports the claim. If the evidence is insufficient, a grounded system should say what it could verify and what remains unknown.

A **training cutoff** concerns what the model was exposed to during training. A **context window** is the amount of material the model can process in one request. Retrieval can bring in information beyond the training cutoff and help fit the relevant parts of a large collection into a limited context window.

## 2. The two stages of a RAG pipeline

| Stage | What the system does | What it produces |
|---|---|---|
| **Ingestion** | Collects and parses documents, splits them into chunks, records source metadata, and computes embeddings for vector search. It stores the chunks or their references and builds or updates search indexes as needed. | A searchable collection of passages with source references, plus vectors if dense retrieval is used. |
| **Answering** | Takes a question, retrieves candidate passages, optionally reranks them, selects evidence that fits the context budget, and sends it to the LLM with the question. | An answer grounded in the selected passages, ideally with citations. |

A **chunk** is a unit the system retrieves, such as a section, paragraph, or transcript segment. A chunk needs enough context to stand on its own. For example, the sentence “You have seven days” is ambiguous if its heading “Opened items” was dropped. Preserve headings and qualifiers. Overlap between adjacent chunks can help when a rule crosses a boundary, though too much overlap can fill the results with duplicates.

**Metadata** is information about a chunk, such as its document title, version, effective date, page number, language, or access permissions. It supports filtering and citations. A system can, for example, restrict retrieval to current policies that the user is allowed to read.

**Top-k** means the first *k* results returned by a search. The first pass can retrieve a wider set of candidates. A **reranker** can then score each query–passage pair more carefully before the application sends a smaller set to the LLM. In a typical text RAG system, the LLM receives the original passages and citation information. Embeddings are used to find those passages. [Sentence Transformers, *Semantic Search*](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)

## 3. Embeddings and the main techniques

An **embedding** represents an input as a vector, an ordered list of numbers. A text embedding model might turn a paragraph into hundreds of numbers. In a learned dense space, each number is a coordinate and usually has no simple standalone label. What matters for retrieval is how vectors compare. A retrieval model might place “send back an unopened item” near “returns for sealed products,” even when the phrases use different words.

The vector is a compressed representation for comparison. Keep the original content or a reference to it so the application can recover details such as exact wording, dates, and exceptions. For dense search, queries and documents must use compatible encoders that produce vectors in the same space. Some models offer different query and document modes, since a short question and a long passage play different roles. Matching vector dimensions alone does not make two models compatible. [Sentence Transformers, *Symmetric and Asymmetric Semantic Search*](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)

### Text representation methods

| Method | How it works | Where it helps or falls short |
|---|---|---|
| **Bag of words and TF-IDF** | Represents text using vocabulary-sized sparse vectors. Bag of words counts terms. TF-IDF also gives greater weight to terms that are uncommon across the collection. | Good for distinctive words, exact names, and interpretable baselines. It can miss paraphrases with little vocabulary overlap. |
| **Static word embeddings** | Models such as Word2Vec or GloVe learn a dense vector per word. Averaging word vectors is a simple way to represent a passage. | Captures some word relationships, but a word usually gets the same vector across contexts, and averaging loses word order. |
| **Contextual sentence or passage embeddings** | A Transformer encoder reads the whole input. A pooling step, such as averaging token representations or using a summary token, produces one vector. Retrieval-oriented models can learn to move matching query–passage pairs closer together and mismatched pairs farther apart. | A common dense retrieval method. It can find paraphrases, but may rank a closely related passage with the wrong exception, date, or number. |
| **Learned sparse embeddings** | A model assigns weights to selected vocabulary terms, sometimes adding related terms absent from the original wording. SPLADE is one example. | Can combine lexical matching with learned expansion and use sparse search infrastructure. |
| **Multi-vector embeddings** | Represents a passage with several vectors, often one per token or selected token, and combines fine-grained matches at query time. ColBERT is one example. | Can capture details lost in a single-vector summary, at additional storage and search cost. |

Dive deeper into [SPLADE's learned sparse representations](https://arxiv.org/abs/2107.05720) and [ColBERT's token-level matching](https://arxiv.org/abs/2004.12832).

**BM25** often appears alongside these methods. It is a **lexical ranking function** that scores documents based on query term matches, term rarity, term frequency with diminishing returns, and document length. It is commonly served by an **inverted index**. **Hybrid retrieval** combines ranked results from lexical and dense search. One approach is reciprocal rank fusion, which combines positions from the result lists without assuming their raw scores are on the same scale. [Manning et al., *Introduction to Information Retrieval*](https://nlp.stanford.edu/IR-book/pdf/irbookonlinereading.pdf) · [Sentence-BERT](https://aclanthology.org/D19-1410/) · [Sentence Transformers, *Sparse Semantic Search*](https://sbert.net/examples/sparse_encoder/applications/semantic_search/README.html) · [pgvector, *Hybrid Search*](https://github.com/pgvector/pgvector#hybrid-search)

### Images, audio, and video

| Input | Search through text | Search through learned media embeddings |
|---|---|---|
| **Image** | Embed a caption or text extracted with optical character recognition (OCR). | An image encoder can embed visual content. A model with a shared image–text space, such as CLIP, can match a text query against image vectors. |
| **Audio** | Transcribe speech and embed transcript segments with timestamps. | An audio model can represent sounds or speech features. Text queries can search those vectors directly only when their encoder is aligned with the audio space. |
| **Video** | Embed subtitles, transcripts, OCR, or scene descriptions. | Embed key frames or short clips and store timestamps. A still frame can capture objects, while a clip can also capture motion. |

You can store the embedding with a source ID and keep the original media in file or object storage. A text-only LLM can use the selected transcript or caption. Passing an image or clip itself requires a model and interface that accept that media type. [Radford et al., *Learning Transferable Visual Models From Natural Language Supervision*](https://proceedings.mlr.press/v139/radford21a.html)

## 4. Why use a vector database? Where does an RDBMS fit?

An **RDBMS** is a relational database management system. Relational queries are a natural fit for joins, exact conditions, transactions, and aggregates. A vector database specializes in finding nearby vectors and often combines similarity ranking with metadata filters. These capabilities can coexist. PostgreSQL with the **pgvector** extension can store relational data and run vector search within the same database. RAG can also retrieve from full-text search, a SQL query, or a search API. [pgvector documentation](https://github.com/pgvector/pgvector)

| What the user asks | Retrieval method that fits |
|---|---|
| “What is the status of invoice INV-2041?” | Exact SQL lookup by invoice ID. |
| “What's our policy for sending back unopened items?” | Dense semantic search over policy passages. |
| “What does error PBX-488 mean in our support manual?” | Lexical search for the identifier, potentially combined with semantic search for related explanations. |
| “How many cartons did we receive last month?” | SQL aggregation over transaction records, with an LLM optional for explaining the result. |
| “What does the latest policy say about a refund?” | Document retrieval with version or effective-date filters. |

For a document collection that already lives in PostgreSQL, pgvector can be a practical starting point. A separate vector database may make sense if search needs independent scaling or if testing shows it handles the project's query volume, filters, and latency requirements better. For a small collection, exact search may already be fast enough.

### What does “nearby” mean?

| Measure | What it compares |
|---|---|
| **Cosine similarity** | The angle between vectors. A higher cosine similarity means more similar direction. Cosine distance is commonly defined as 1 minus cosine similarity. |
| **Dot product** | Multiplies corresponding coordinates and sums them. Vector direction and magnitude can both affect the score. |
| **Euclidean distance (L2)** | Straight-line distance between vectors. A smaller distance means closer vectors. |

Use the measure recommended for the embedding model. For unit-normalized vectors, dot product equals cosine similarity, and Euclidean distance yields the same ordering when sorted from smallest to largest. A similarity score measures a match in the chosen space. It is not a probability that the passage answers the question or contains a true statement.

For a toy example, imagine the query vector is `[1, 0]` and two passage vectors are `[0.8, 0.6]` and `[0.6, 0.8]`. All three have length 1, so multiplying corresponding coordinates and adding gives cosine similarities of 0.8 and 0.6. The first passage ranks higher. These invented numbers illustrate ranking. An embedding model would learn its coordinates from data.

## 5. Indexing and why some indexes create clusters

An **index** is an auxiliary data structure that helps a search find candidates faster. Computing an embedding creates a representation. Building an index organizes those representations or search terms for lookup. RAG tutorials sometimes call the whole ingestion process “indexing,” but these are distinct operations.

| Search approach | What it does | Trade-off |
|---|---|---|
| **Exact vector search** | Compares the query against every eligible vector and returns the true nearest results according to the selected distance. | Simple baseline. The number of distance comparisons grows with the number of eligible vectors. |
| **IVFFlat** | Groups vectors into lists around learned cluster centers. At query time it probes the lists with the nearest centers, then compares vectors within those lists. | Probing more lists can improve recall at higher query cost. A relevant neighbor can be missed if its list is skipped. |
| **HNSW** | Builds a layered graph of vectors connected to nearby vectors. Search makes broad moves in upper layers and explores more locally in lower layers. | Uses a graph rather than cluster lists. Search effort can be tuned, and the graph adds build and memory costs. |
| **Inverted text index** | Maps vocabulary terms to the passages that contain them, often retaining term counts or positions. | Efficient for lexical search. Match behavior depends on the terms and text analysis used. |

IVFFlat and HNSW are examples of **approximate nearest neighbor (ANN)** indexes. They trade some certainty about returning the exact nearest vectors for faster retrieval. This explains the class note about “creating clusters”: it describes IVFFlat-style indexing, while HNSW uses graph connections. Exact nearest neighbors are a useful benchmark for the index, but human-labeled evidence is a better benchmark for whether the retrieval answers the question. [pgvector, *Indexing*](https://github.com/pgvector/pgvector#indexing) · [Malkov and Yashunin, *Hierarchical Navigable Small World Graphs*](https://arxiv.org/abs/1603.09320)

## 6. Worked example with a fictional Juniper Retail support handbook

Suppose the searchable handbook has these three passages. The rules and dates here are invented for the exercise.

| Chunk | Source metadata | Passage |
|---|---|---|
| A | Returns handbook, v3, current, §2.1 | “Unopened accessories may be returned within 14 days of purchase with the original receipt.” |
| B | Returns handbook, v2, superseded, §2.1 | “Unopened accessories may be returned within 7 days of purchase with the original receipt.” |
| C | Returns handbook, v3, current, §2.2 | “Opened accessories may be returned only if defective.” |

A customer asks, **“I bought an accessory 10 days ago. It's still sealed and I have the receipt. Can I send it back?”**

1. The retriever embeds the question. “Still sealed” and “send it back” can match “unopened” and “returned” in the handbook.
2. A current-version filter excludes chunk B. That filter matters because chunks A and B are almost identical and could receive similar scores.
3. The search or reranker puts A ahead of C because A discusses unopened accessories. The application passes A and its source details to the LLM.
4. The LLM answers, “Yes. The current handbook allows returns of unopened accessories within 14 days of purchase with the original receipt. Your purchase was 10 days ago. [Returns handbook, v3, §2.1]”

If the customer follows up with **“Who pays return shipping?”**, none of these passages support an answer. The system can search again for shipping guidance and say the available handbook passages do not specify who pays if no supporting policy is found. This illustrates the difference between finding a passage about the same topic and finding evidence for the exact claim.

## 7. How to tell whether RAG is working

Evaluate retrieval and answer generation separately. A polished answer can hide a search failure, and a correct search result can still be misread by the model.

| What to measure | Question to ask |
|---|---|
| **Retrieval recall@k** | Of the known relevant passages, what fraction appeared among the first *k* results? If there are four relevant passages and the top five include three of them, recall@5 is 3/4, or 75%. |
| **Answer correctness** | Does the answer agree with a verified reference answer or rule? |
| **Grounding and citations** | Does each material claim follow from the cited passage? |
| **Handling missing evidence** | Does the system say what it could establish when the collection lacks the answer or contains a conflict? |
| **Freshness and latency** | How long until a source update is searchable, and how long does it take to produce an answer? |

Run a small test set with paraphrases, exact IDs, superseded versions, exceptions, and questions that have no answer in the documents. If the correct passage is missing from the results, inspect the source, chunk boundaries, filters, search method, and ranking. If the correct passage is present but the answer is wrong, inspect which passages actually reached the LLM and how it used them.

## 8. RAG, fine-tuning, and long prompts

| Approach | What changes | Best fit |
|---|---|---|
| **RAG** | The system retrieves new evidence for each question and supplies it to the model. | Search over a large, private, or frequently updated collection with traceable sources. |
| **Fine-tuning** | Training updates model parameters. | Teaching a consistent output format, response style, or task behavior using examples. |
| **Directly supplying documents** | The application or user puts one or more known documents into the prompt. | A small, known set of documents that fits in the context window. |

These approaches can work together. For instance, a fine-tuned model can format a standard support answer while retrieval supplies the current policy for each case.

## Review questions

1. **What does RAG do about the training cutoff?** It provides relevant information at answer time from sources that may have been published after training.
2. **Is a vector database required for RAG?** No. A full-text index, relational query, or search API can retrieve the evidence.
3. **What is the difference between an embedding and an index?** The embedding represents an item as a vector. The index organizes searchable data so matching items can be found efficiently.
4. **Which of HNSW and IVFFlat uses clustering?** IVFFlat groups vectors around cluster centers. HNSW organizes them in a layered graph.
5. **How can a RAG answer still hallucinate?** The retrieved material may be incomplete or wrong, or the model may add claims that the supplied material does not support.
