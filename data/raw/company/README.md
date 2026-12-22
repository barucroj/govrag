# Company documents (not committed)

This folder holds the documents of **Meridian Logistics**, a fictional company created for GovRAG. The files are not in the remote repository. Only this README is tracked, as a template of what must be here.

Place these seven files in this folder before running the Phase 1 pipeline. The file names must match exactly.

| File | Format | Contents | Why it is in the corpus |
|---|---|---|---|
| `ai-usage-policy.md` | Markdown | Main generative AI usage policy. Numbered clauses (1.1, 1.2...), owner, version, effective date | Clean baseline source with clause-level citations |
| `ai-usage-policy.pdf` | PDF | The same policy as a PDF, with page headers and footers | Tests PDF extraction and removal of repeated headers and footers |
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
