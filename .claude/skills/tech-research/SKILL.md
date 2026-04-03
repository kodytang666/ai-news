---
name: tech-research
description: Use when evaluating technology options, comparing frameworks/protocols/architectures, producing technical comparison documents, or making build-vs-adopt decisions. Also use when the user asks to investigate how a specific product or protocol works internally.
---

# Technical Research & Technology Selection

## Overview

Technical research must be **evidence-based**. Every claim about a product, protocol, or architecture must be traceable to a verifiable source. Speculation presented as fact is worse than no answer — it misleads decisions.

**Core principle:** Verify before you write. If you can't verify, label it as unverified.

## When to Use

- Evaluating frameworks, protocols, libraries, or architectures for a project
- Comparing multiple technology options with trade-off analysis
- Investigating how a specific product/protocol works internally
- Producing technical comparison documents or selection recommendations
- Making build-vs-buy or adopt-vs-build decisions

## The Iron Rule: No Fabrication

```
NEVER present unverified claims as facts.
NEVER invent product names, features, or implementation details.
NEVER guess how a product works internally without evidence.
```

**If you don't know, say "I don't know" or "no public documentation available."**

### Red Flags — STOP and Verify

- You're about to name a product as an example but can't cite a source
- You're describing how a product works internally based on inference
- You're combining two separate things as if they're one (e.g., "CopilotKit + A2UI" when they're different protocols)
- You're placing a product in a category based on surface similarity rather than verified architecture
- You're using words like "probably", "likely", "should be" about implementation details

### Evidence Tiers

| Tier | Source | How to Use |
|:---|:---|:---|
| **T1 Official** | Official docs, GitHub repos, source code | Cite directly, high confidence |
| **T2 Primary** | Published blog posts by the team, conference talks | Cite with attribution |
| **T3 Secondary** | Third-party analysis, tutorials, reviews | Cross-reference with T1/T2 |
| **T4 Inference** | Your reasoning based on general knowledge | Must label as "inference, not verified" |

**Rule: Only T1-T3 go into comparison tables. T4 goes into footnotes with explicit disclaimers.**

## Research Workflow

### Phase 1: Understand the Context

Before researching options, understand the project:

1. Read project files: `package.json`, `CLAUDE.md`, config files, existing architecture
2. Identify: tech stack, team size/expertise, deployment model, timeline, existing constraints
3. Ask the user about: business goals, non-negotiable requirements, growth expectations

**Output:** A mental model of what the project needs, not what's trendy.

### Phase 2: Define Evaluation Dimensions

Don't jump to comparing products. First define WHAT to compare:

```
Functional fit     — Does it solve the actual problem?
Maturity           — Production-ready or experimental?
Ecosystem          — Community, tooling, integrations?
Migration cost     — How hard to adopt? How hard to leave?
Project alignment  — Does it match our stack, team, and constraints?
Long-term viability — Will it exist and be maintained in 2 years?
```

Tailor dimensions to the project. A startup MVP has different weights than an enterprise platform.

### Phase 3: Gather Evidence

For each candidate technology:

1. **Check official docs first** — Read the actual documentation, not summaries
2. **Read source code when possible** — `npm pack`, GitHub repo, published packages
3. **Search for real-world usage** — Production case studies, not just tutorials
4. **Check maturity signals** — Version number, release frequency, breaking changes history, GitHub stars/issues
5. **Verify every claim** — If you read "X uses Y internally", find the primary source

**When you can't verify:**
```markdown
> **Unverified:** Notion AI's internal streaming architecture is not publicly documented.
> We know Notion has Markdown → Block conversion capability ([source](https://developers.notion.com/...)),
> but how AI generation specifically renders blocks in real-time has no public technical documentation.
```

### Phase 4: Compare and Recommend

1. Build comparison table with ONLY verified information
2. Empty cells are better than guessed cells
3. Make a clear recommendation tied to project context
4. Explain trade-offs honestly — no technology is universally "best"
5. Distinguish between "not recommended" and "not recommended for THIS project"

## Common Mistakes

### Mistake 1: Category Confusion

Placing a product in the wrong category because of surface similarity.

```
BAD:  "ChatGPT belongs to Layer 1 (纯数据填充)"
      → ChatGPT streams Markdown text, it doesn't fill structured JSON data into fixed UI

GOOD: First define what each category means precisely,
      then verify each product's actual architecture before classifying.
```

**Fix:** Before categorizing, write down the category's EXACT definition. Then check: does this product's verified behavior match that definition?

### Mistake 2: Conflating Separate Things

Treating different technologies as one because they're related.

```
BAD:  "CopilotKit + A2UI" listed as one entry
      → CopilotKit uses AG-UI (its own protocol), A2UI is Google's separate protocol

GOOD: "CopilotKit (AG-UI)" and "Google Opal (A2UI)" as separate entries with distinct sources
```

**Fix:** For every "X + Y" combination, verify: does X actually use Y? Or are they independent?

### Mistake 3: Inventing Products

Naming a product that doesn't exist or attributing capabilities it doesn't have.

```
BAD:  "Stripe Toolkit" listed as a UI rendering framework
      → Stripe Agent Toolkit is for payment API integration, not UI rendering

GOOD: Search for the exact product name, read its official description,
      confirm it does what you think it does before including it.
```

**Fix:** For every product you're about to list, ask: "Can I link to its official page? Does that page describe what I'm claiming?"

### Mistake 4: Guessing Internal Implementation

Describing how a product works internally without evidence.

```
BAD:  "Notion AI converts Markdown to Blocks in real-time using incremental parsing"
      → No public documentation supports this specific claim

GOOD: "Notion AI generates content in Notion's block-based editor.
       The exact streaming/parsing mechanism is not publicly documented."
```

**Fix:** If you can't point to source code, official docs, or a published technical article by the team, don't describe the implementation.

### Mistake 5: Ignoring Project Context

Recommending technology based on general quality rather than project fit.

```
BAD:  "A2UI is the future standard, you should adopt it"
      → Ignores that A2UI is v0.8 preview, the project has fixed UI, and there's no interop need

GOOD: "A2UI's value is in cross-platform interoperability.
       Your project has fixed UI and a single client — the adoption cost
       outweighs the benefit at this stage. Revisit when A2UI reaches v1.0
       or when you need third-party agent integration."
```

**Fix:** Every recommendation must include: "for THIS project, because [specific project constraint]."

## Output Format for Comparison Documents

When producing a technical comparison document:

```markdown
## [Topic] 技术对比

### 评估维度
(Explain what you're comparing and why these dimensions matter for the project)

### 对比表格
(Only verified information. Empty cells > guessed cells. Sources linked.)

### 各选项详情
(For each option: what it is, verified capabilities, maturity status, source links)

### 项目适配分析
(How each option fits THIS project's specific constraints and goals)

### 推荐方案
(Clear recommendation with reasoning tied to project context)

### 参考资料
(Every source cited in the document. Verified URLs only.)
```

## Long-Term Thinking Checklist

Before finalizing a recommendation, run through:

- [ ] If this technology dies in 1 year, what's the migration cost?
- [ ] If the project grows 10x, does this choice still work?
- [ ] Are we choosing this because it's genuinely better, or because it's newer/trendier?
- [ ] What's the simplest option that solves the actual problem today?
- [ ] Can we start simple and evolve later, or does this decision lock us in?

**Default to the simplest viable option.** Complexity should be justified by verified requirements, not hypothetical future needs.
