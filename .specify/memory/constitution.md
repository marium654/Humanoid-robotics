<!--
Version change: template → 1.0.0
List of modified principles:
- [PRINCIPLE_1_NAME] → Accuracy
- [PRINCIPLE_2_NAME] → Clarity
- [PRINCIPLE_3_NAME] → Reproducibility
- [PRINCIPLE_4_NAME] → Rigor
- [PRINCIPLE_5_NAME] → Consistency
- [PRINCIPLE_6_NAME] → Documentation Quality
Added sections:
- Constraints and Requirements
- Success Criteria
Removed sections: None
Templates requiring updates:
- .specify/templates/plan-template.md: ⚠ pending
- .specify/templates/spec-template.md: ⚠ pending
- .specify/templates/tasks-template.md: ⚠ pending
- .specify/templates/commands/sp.constitution.md: ✅ updated
Follow-up TODOs: None
-->
# AI-Native Software Development — Full-Length Technical Book Constitution

## Core Principles

### Accuracy
Accuracy through primary source verification (technical docs, standards, academic research). All factual claims MUST be traceable to sources.

### Clarity
Clarity for a professional software audience (developers, CS students, AI engineers). Writing clarity: Flesch-Kincaid Grade 9–12.

### Reproducibility
All examples MUST run or compile as written. Technical correctness: all code examples MUST be tested and valid.

### Rigor
Peer-reviewed and authoritative sources preferred. Source types: minimum 40% peer-reviewed academic references. Plagiarism tolerance: 0%.

### Consistency
Tone, terminology, structure maintained across all chapters. Citation format: APA style at the end of each chapter.

### Documentation Quality
Documentation quality matching industry-standard technical books. File format: Markdown chapters compatible with Docusaurus. Deployment-ready: Book MUST build cleanly and deploy on GitHub Pages.

## Constraints and Requirements

*   Book length: 30,000–50,000 words
*   Number of chapters: 10–20
*   Minimum 25 credible sources across the full book
*   All images stored under /static/img/book/
*   Code blocks MUST include language identifiers
*   MUST use:
    *   Spec-Kit Plus (constitution, chapter specs, workflow, QA)
    *   Claude Code for writing and revision
    *   Docusaurus for book structure and navigation
    *   GitHub Pages for deployment

## Success Criteria

*   All claims verified against reliable sources
*   Zero plagiarism detected
*   Writing style remains consistent with the /sp.style-guide
*   Book compiles without warnings or broken links in Docusaurus
*   Successful GitHub Pages deployment
*   Content demonstrates rigor, clarity, and correctness
*   Target readers (engineers, students, practitioners) can learn and reproduce all examples

## Governance

*   The constitution supersedes all other practices.
*   Amendments require documentation, approval, and a migration plan.
*   All PRs/reviews MUST verify compliance.
*   Complexity MUST be justified.

**Version**: 1.0.0 | **Ratified**: 2025-12-06 | **Last Amended**: 2025-12-06
