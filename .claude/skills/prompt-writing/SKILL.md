# Prompt Writing Skill

Use this skill when writing or modifying LLM prompts. Follow these guidelines to create effective, cache-optimized prompts.

## Quick Checklist

Before committing any prompt:
1. Is it **cache-optimized**? (static content first, variables last)
2. Does it use **XML tags** for structure?
3. Is the instruction **clear and specific**?
4. Are there **examples** for complex tasks?

## Reference Files

- **[caching.md](caching.md)** - Cache optimization (CRITICAL for cost/latency)
- **[xml-tags.md](xml-tags.md)** - XML tagging conventions
- **[best-practices.md](best-practices.md)** - Clarity, examples, chain-of-thought

## Prompt Template Structure

```
[STATIC CONTENT - cached]
├── System context/role
├── Instructions (numbered steps)
├── Examples wrapped in <example> tags
├── Reference documents in <document> tags
└── Output format specification

[VARIABLE CONTENT - not cached]
└── User input with {variable_name} placeholders
```

## Minimum Requirements

Every prompt MUST have:
1. **Clear task description** - What exactly should Claude do?
2. **Structured output format** - How should the response be formatted?
3. **XML tags** for any multi-part content

## Integration with prompts/

All prompts in this project go in the `/prompts/` directory:
- `prompts/core.yaml` - Core analysis prompts (definitions)
- `prompts/compliance_issues.yaml` - Compliance issue prompts with patterns

Each prompt has:
- `updated_at`: Date of last modification (YYYY-MM-DD format)
- `description`: What the prompt does
- `system`: Static content (cached)
- `template`: Dynamic content with `{variable}` placeholders

```yaml
# In prompts/core.yaml
my_new_prompt:
  updated_at: "2025-12-26"  # Update this when modifying the prompt
  description: |
    Brief description of what this prompt analyzes or generates.
  system: |
    [Static instructions here - this gets cached]
  template: |
    [Dynamic content with {variables}]
```

## Jurisdiction-Specific Legal Context

Never write one state's law into a prompt that runs for every jurisdiction (e.g. "New York's Article 23-A requires..."). Put the fact in `prompts/jurisdiction_context.yaml` under each jurisdiction and reference it with a placeholder such as `{criminal_records_law}`, `{language_access_context}`, or `{jurisdiction_full_name}`.

- `_default` holds neutral wording for jurisdictions without verified context; don't assert a statute you haven't checked against the official code.
- Code that loads a prompt must pass it through `render_jurisdiction_context(text, jurisdiction)` from `lib/prompt_context.py` before `str.format()`. Already wired in: the shared pattern searcher (compliance, fines, IBR), fines extraction, research pipeline `format_tier_prompt`, Barrier tournament, topic classification.
- Worked examples that cite real regulations (e.g. "9 NYCRR 5100.3") can stay; they illustrate a pattern, not the law that applies.
- `tests/test_prompt_context.py` fails if a placeholder is left unfilled for any jurisdiction.

## Updating Prompts

When you modify any prompt in `/prompts/`, always update the `updated_at` field to today's date:

```yaml
my_prompt:
  updated_at: "2025-12-26"  # <- Update to today's date
  description: |
    ...
```

This helps track when prompts were last changed and is displayed on the `/prompts` page.
