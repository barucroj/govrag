# Company documents (fictional)

**Meridian Logistics does not exist.** These documents were written for GovRAG, to have a realistic company policy to search and evaluate. The company, its tools, vendors, addresses and rules are invented, and any resemblance to a real organization is a coincidence. The "Internal use only" labels are part of the fiction. Nothing here is legal or compliance advice.

The file names must match `data/documents.json`.

| File | Format | Contents | Why it is in the corpus |
|---|---|---|---|
| `ai-usage-policy.pdf` | PDF | Main generative AI usage policy. Numbered clauses (1.1, 1.2...), with page headers and footers | Clause-level citations, PDF extraction and removal of repeated headers and footers |
| `incident-response-procedure.docx` | Word | AI incident procedure with severity levels and timelines | Tests DOCX extraction, tables and deadlines |
| `vendor-review-standard.pdf` | PDF | How AI vendors are scored and what evidence they provide | Second PDF with a different layout |
| `approved-ai-tools-register.csv` | CSV | One row per tool, see the columns below | Structured data: answers such as "is tool X approved for customer data?" |
| `ai-faq.html` | HTML | Old employee FAQ. Marked `superseded` in a `doc-status` meta tag. Has navigation, cookie banner and numbers that conflict with the policy | Tests boilerplate removal and that superseded documents lose to current ones |
| `personal-data-standard.md` | Markdown | Personal data standard that applies the GDPR | Questions that cross company rules with regulation |

## CSV columns

`approved-ai-tools-register.csv` has this header:

```
tool_id,tool_name,vendor,approved_use,max_data_class,dpa_signed,trains_on_inputs,status,last_review,next_review,notes
```

## Rules

- All content is fictional. Never put real company, customer or personal data here.
- These files are originals: read only. Cleaning code writes to `data/processed/`.
