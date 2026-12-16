# SO block rollout standard (2026-12-16)

All 12 guides get a block inserted after the TOC and before the existing topic blocks (build.py calls so_block_html(g) and injects it into __SO_BLOCK_HTML__). The log-splitter pilot is the visual exemplar:
content/so-blocks/choosing-a-log-splitter.html and .claims.json.

## Read order
1. README.md sections 2.8 / 2.9.
2. content/so-blocks/choosing-a-log-splitter.html (layout, voice, markup classes).
3. content/so-blocks/choosing-a-log-splitter.claims.json (ledger shape).
4. catalog.json and the guide's scenario copy in content/scenario_copy.json.
5. content/SO-CONTENT-CONTRACT.md for the SO rules.

## Required structure (same class names as the pilot; CSS already exists in assets/blog.css)
- section.so-brief#so-brief[aria-labelledby=so-brief-title] ... /section
- header.so-brief-head: p.so-kicker, h2#so-brief-title, p.so-deck
- div.so-findings: p.so-findings-label + UL of 3-4 conclusions
- div.so-picks-block: div.so-subhead (p.so-kicker, h2, p) + div.so-pick-grid with 3-5 article.so-pick[data-code] cards.
  Each card: a.so-pick-media > img src ../assets/products/CODE.webp; div.so-pick-body with p.so-pick-tag, h3 > a, p.so-pick-price, UL.so-pick-points, p.so-pick-note, a.so-pick-link (View product).
  Follow with p.so-picks-note for the not-shortlisted case.
- div.so-compare#group-compare: div.so-compare-head (kicker, h2, p) + div.so-table-wrap > table.so-table (thead + tbody rows with data-code).
  Include every material candidate for this guide (normally the guide's SKU scope; explain if narrower) - normally 4-10 rows. Mark real gaps "Not listed" (strong class so-unknown).
- div.so-questions: h2 + div.so-qa-grid of 4-5 article.so-rule (one can be .so-rule-wide), each p.so-rule-tag, h3, p(s), p.so-evidence.
- div.so-proof: blockquote + p evidence (one strong pull quote from an external source).
- div.so-sources#so-sources: h2 "Where the numbers come from"; OL.so-source-list with li#src-...; a.so-ref footnote links; p.so-method.
- Add claim marker comments in HTML: an HTML comment whose text is claim:ID, after the sentence they support. Ledger file must contain every marker id (and no orphan entries).

## Content standard
- The block must reference the actual guide topic and its existing scenario questions. Do not turn a guide into a generic fork/splitter article.
- 3-5 photo picks. The tag must be a real use-case, not "best" without a condition. The card reason bullets must be derivable from catalog data.
- The comparison table must use real catalog values (name, price, dimensions/capacity). Do not invent. Missing data = "Not listed"; treat unknown as unknown in prose.
- External sources: 2+ credible non-GARVEE sources per guide when possible (extension, agency, safety body) with exact quotes. Product facts from catalog/GARVEE. Every quoted sentence must be accurate. Use the current year checks where known.
- Voice: English, practical, specific, no internal "SO decision brief" in the visible copy. The methodology line can say how the guide is built. No huge all-caps h3 (CSS already fixes article-main h3, but use normal sentence-case headings).
- Use at most ~3500-4500 px at 1440 for the block. Avoid repeating the same sentence in findings, cards, questions.
- QA must still pass: do not touch answer-box, topic-block, topic-pick counts. Do not modify global files while others work.

## Claim ledger (schema semantic-claims-1)
Shape: {"schema_version":"semantic-claims-1","claims":[{id, object, judgment, quote, conditions:[{key,value,quote}], source:{type,url,quote} (or type editor + path), verification:{status,checked_at|note}, confidence?}]}
- source.type: manufacturer | extension | official | editor (SO semantics only).
- confirmed requires checked_at; do not mark a historical SO semantic claim confirmed.
- All quote strings must be real exact text (normalized whitespace/dashes allowed).
- Validate with SO workflow.semantic_claims.validate (no source_texts required for structure; errors must be 0).
- Use a unique claim id prefix per guide (e.g. prep_, pruning_, clear_, logs_, splitend_).

## Do NOT
- Do not run townline-shop/build.py or qa.cjs while the team is writing (they rewrite shared files).
- Do not edit build.py, assets/blog.css, qa.cjs, README, blog_groups.json.
- Only write your assigned content/so-blocks/<slug>.html and .claims.json.
- Do not claim a source quote you have not actually fetched/read.
