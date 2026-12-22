# What chunking taught us

GovRAG cuts documents into chunks, embeds them, and answers only from the chunks it retrieves. This note records how the way of cutting changed the results in Phase 1.

## Method

- Embeddings: `embeddinggemma-2` through Ollama, cosine similarity, no re-ranking.
- A question counts as a hit when a chunk in the top 5 contains the expected text **and** comes from an accepted document.
- Three question groups: company (26), regulation (11) and privacy (6).
- One change at a time, always measured with the same questions.

## Results

Hit rate in the top 5:

| Step | Chunks | Company | Regulation | Privacy |
|---|---|---|---|---|
| Company documents only, 800-character chunks | 17 | 100% | n/a | n/a |
| + EU AI Act, NIST AI RMF, OWASP LLM Top 10 | 1,164 | 69% | 100% | n/a |
| Split the AI Act by recital and article | 1,282 | 65% | 100% | n/a |
| Rank recitals slightly lower (x0.97) | 1,282 | 77% | 100% | n/a |
| + personal data standard, GDPR and AI primer | 1,896 | 77% | 100% | 50% |
| Split company documents by clause | 1,936 | 96% | 100% | 83% |
| Restore the GDPR articles, remove page footers, repeat the article title in each chunk | 1,973 | 96% | 100% | 100% |

## Lessons

1. **A small corpus hides bad chunking.** With 17 chunks, a top 5 covers almost a third of the corpus, so nearly any method looks perfect. The problems appeared only when 1,100 regulation chunks competed for the same places.

2. **Mixed chunks lose.** The retention rule (clause 7.1) shared a chunk with untrusted content, vendor review and incidents. Its vector described none of them well, and articles of the AI Act about logs ranked higher. Alone, with its section title, the clause is found.

3. **Fixed sizes cut rules in half.** The deadline "within 24 hours" was in one chunk and the obligation to report in the previous one. Cutting at clause boundaries removed the problem.

4. **Structure also gives better citations.** Each chunk knows its clause or article, so an answer can cite "page 2, clause 7.1" and not only a page.

5. **A paragraph needs its title.** Asked for the maximum fine for prohibited practices, the model answered EUR 1.5 million and cited Article 100. The chunk said "fines of up to EUR 1 500 000" but not that Article 100 covers only EU institutions. Repeating the article title in every chunk fixed it: the answer is now EUR 35 million, from Article 99.

6. **Check what cleaning removes.** The header filter ignored digits when it compared lines, so "Article 5" and "Article 6" looked like one repeated header, and all 99 article titles of the GDPR were deleted. The hit rate did not reveal it. Missing article numbers in the citations did.

## Limits

- The question set is small and was written by the project itself. One question is 4 points in the company group and 17 in the privacy group.
- The recital weight was chosen with the same questions that measure it, so it may be overfitted.
- "¿Quién aprueba una excepción a la política de IA?" still fails, while its English version works. Retrieval across languages is weaker.
- NIST and OWASP documents still use fixed-size chunks.
- The task prefixes some embedding models expect were tried. Results were mixed (better for privacy, worse for regulation in the top 3) and the official format for this model version was not confirmed, so they are not used.
