# Annotation guide (validation set)

File: `data/validation/validation_sample.xlsx`, sheet `sample`. 150 Q&As, stratified;
`split = dev` (100) is used to tune the rules, `split = test` (50) is evaluated **once**, at the end.

## How to annotate

- Read only the sheet: official fields, question, background and answer. **Do not open the
  Q&A in the web app**: the derived box would anchor your judgement. The sheet contains no
  prediction on purpose.
- Fill `annotator` with your initials. Leave a column empty if you cannot decide: empty cells
  are not evaluated. Use `notes` for doubts; doubtful cases are discussed, not forced.
- Check the sheet with `python scripts/evaluate_validation.py --check-only`.
- Macro topic ids are in the sheet `macro_topics` (and in `config/taxonomy.json`).

## Columns

| Column | What to write |
|---|---|
| `primary_topic_true` | One macro topic id: what the question is about (rules below) |
| `topics_true` | All the macro topics the Q&A substantially deals with, including the primary one, separated by `;` (usually 1-3) |
| `templates_true` | Every QRT code explicitly referenced in the Template field or in the texts, 3 levels (`S.06.02`; `S.06.02.01.01` -> `S.06.02`; `SR.25.01`/`SE.06.02` -> `S.25.01`/`S.06.02`; FICOD 2 levels `FC.01`). `-` if none |
| `cells_true` | Cells written as an explicit row/column pair: `R0600/C0020`, with the template if it is written right before (`S.26.01 R0600/C0020`). Not ranges, not rows and columns mentioned separately. `-` if none |
| `status_true` | `answered`, `rejected`, `partially_rejected`, `no_answer` |
| `applicability_true` | Optional. `in_force`, `repealed`, `mixed`, `to_verify`: fill it only if you know whether the act cited in Regulation Reference is still applicable |
| `notes` | Doubts, alternative topics |

## Rules for the primary topic

1. **The subject, not the act.** Choose what the question asks about, as a user searching the
   archive would look for it. The regulation where it was submitted is context.
2. **How to fill a template:** primary = the content of the template (S.06.02 -> `investments`,
   S.23.01 -> `own_funds`, S.12/S.17 -> `technical_provisions`, S.25/S.26 -> SCR modules);
   add `reporting` to `topics_true`.
3. **Reporting mechanics** (which templates to submit, scope, frequency, deadlines, S.01.01/S.01.02,
   identifiers and LEI, exemptions, first submission): primary = `reporting`.
4. **Validation rules** (BV/EV rules, a rule that fails or looks wrong): primary = `data_quality`;
   add the content topic of the template to `topics_true`.
5. **Taxonomy and XBRL** (instance documents, taxonomy releases, DPM, filing): primary = `taxonomy_xbrl`.
6. **SCR:** a question on one module uses the module: `market_risk`, `underwriting_risk`,
   `counterparty_risk`. Use `scr` for the SCR as a whole: aggregation, BSCR, operational risk,
   loss-absorbing capacity, simplifications, internal models, USPs. Add `scr` to `topics_true`
   when the primary is a module.
7. **Groups:** questions specific to groups (consolidation, method 1/2, group templates S.32-S.37,
   intra-group transactions, risk concentration) -> `group_solvency`; the content topic goes in
   `topics_true` (e.g. group own funds: `group_solvency; own_funds`).
8. **Public disclosure** (SFCR structure and public templates): `disclosure`; if the question is
   about the content of a public template (e.g. S.23.01 in the SFCR) follow rule 2 and add `disclosure`.
9. **Other frameworks:** DORA, IDD, PRIIPs, PEPP, IORP, FICOD, sustainable finance always use their
   macro topic as primary.
10. **Balance sheet vs investments:** valuation and recognition of balance sheet items, deferred
    taxes, S.02 -> `balance_sheet`; the asset list, CIC, funds, look-through, derivatives (S.06-S.11)
    -> `investments`.
11. **Risk-free rates** (VA, MA, extrapolation, transitional on the RFR, S.22) -> `risk_free_rates`.
12. **Rejected Q&As** are annotated like the others: the topic is what the question asks.
13. **`other`** only when no topic fits.

## Rules for the status

- `rejected`: EIOPA rejects the whole question (every part), also when it then explains the
  point anyway ("rejected as already addressed in the ITS. EIOPA confirms that ...", "rejected,
  however please find the answer below"): this is the official status. The pipeline marks these
  cases with `rejected_with_explanation`.
- `partially_rejected`: one part of the question rejected, another part answered.
- `no_answer`: the answer is empty.
