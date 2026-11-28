# Prose Quality, SEO/GEO, and Structured Localization

Use this reference for rewriting prose, auditing technical SEO/AI visibility, or localizing structured i18n files.

## 1. Prose Rewriting and Deslop Rules

Preserve truth first: never invent metrics, names, dates, citations, or claims, and never alter code blocks, commands, identifiers, URLs, tables, or link targets unless asked.

1. **Match the register**: technical/reference docs stay plain and precise; business/marketing prose stays direct without hype; personal prose preserves the author's voice.
2. **Cut predictable AI tells**:
   - Throat-clearing openers ("Here's the thing:", "It turns out that", "In today's fast-paced landscape...").
   - Empty hype and adverbs ("revolutionary", "seamlessly", "leverage", "empower", "really", "literally", "simply", "actually").
   - Formulaic binary contrasts ("Not X, it's Y") and forced three-item rhythms where one or two concrete items are stronger.
   - False agency (inanimate nouns doing human verbs like "the decision emerges" -> name who decided).
   - Passive voice hiding the actor, narrator-from-a-distance framing, and em-dash crutches (use commas or periods).
   - Meta-commentary and chatbot closers ("The rest of this essay...", "Hope this helps").
3. **50-point revision rubric** (score 1–10 per dimension; revise if `< 35/50`):
   - **Directness**: states facts instead of announcing them.
   - **Rhythm**: varied sentence lengths and paragraph endings.
   - **Trust**: skips hand-holding and unnecessary reassurance.
   - **Authenticity**: sounds like a knowledgeable human writer.
   - **Density**: nothing cuttable remains.

Clean transformation example:
- Before: `"Here's the thing: teams struggle with alignment. The uncomfortable truth is that nobody wants to admit confusion. Speed. Quality. Cost—you can only pick two."`
- After: `"Teams struggle with alignment because engineers hide confusion. Speed, quality, cost: pick two."`

## 2. Structured i18n Localization

Translate **human-facing content without mutating machine structure**:

1. **Classify every field**: `TRANSLATE` (UI labels, errors, descriptions, alt text), `PRESERVE` (keys, IDs, slugs, routes, enum values, URLs, hex colors, versions, ISO codes, code snippets), `MIXED`, or `AMBIGUOUS` (flag rather than guess).
2. **Protect runtime syntax**: never rename or drop `{name}`, `{0}`, `%s`, `%1$s`, `{{var}}`, `${var}`, HTML/XML tags, `@string/ref`, or ICU MessageFormat selectors (`plural`, `select`, `=0`, `one`, `other`). Translate only human text inside ICU branches.
3. **Preserve serialization**: keep key/array order, indentation, line endings, quoting, and comments intact across JSON/ARB, YAML, PO/POT, RESX, Android XML, Apple `.strings`, and CSV/TSV.
4. **Enforce a glossary**: keep paired UI terms consistent (`Save/Cancel`, `Sign in/Sign out`, `Enable/Disable`).
5. **Validate mechanically**: run `python scripts/validate_translation.py <source> <target>` before delivery and perform a native-reader QA pass.

## 3. Technical SEO and GEO (AI Visibility)

- **GitHub & package discoverability**: clear kebab-case repo name, concise <350-char description with primary problem/solution in the first 80 chars, 5–15 layered GitHub topics, valid homepage link, and H1/H2 README structure covering features, architecture, quick start, benchmarks, and objective comparison tables.
- **GEO / AEO (AI citation readiness)**: place concise, quotable, zero-fluff factual definitions near the top of docs; maintain a root `llms.txt` summarizing purpose, install commands, and module links; ensure `robots.txt` allows relevant search/AI crawlers when public indexing is intended.
- **Zero slop**: replace adjectives with concrete numbers, supported platforms, dependency counts, and reproducible commands.
