# PrepMate – P22 Placement Preparation Resource Finder

A Python conversational application for placement-preparation resource discovery.

## Phase I capabilities
- **L5 – Memory:** student preferences and goals persist in SQLite.
- **L6 – Semantic retrieval:** sentence embeddings are searched using FAISS.
- **L7 – Conversational context:** recent turns in SQLite are used to resolve elliptical follow-ups, carrying forward category and difficulty only when the new message depends on prior context.
- **L8 – Resource diversity:** resource IDs shown to the student are persisted per turn; "more" requests exclude previously displayed items and clearly report when the catalogue is exhausted.
- **L1–L3 foundation:** Streamlit conversational interface, application orchestration, controlled response logic and input validation.

The initial version does not require a paid LLM API. It uses controlled response generation so the retrieval and memory behavior is transparent and reproducible.

## Requirements
- Python 3.10+
- Internet access on first launch to download `sentence-transformers/all-MiniLM-L6-v2`

## Setup
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```
Use the same Profile ID in the sidebar to retrieve saved memory in a later session.

## Suggested demo conversation
1. `I'm preparing for a Data Scientist role. I prefer Python and Machine Learning. I have 3 months.`
2. `Suggest resources for advanced interview preparation.`
3. `Can you suggest some advanced ones?` (inherits Python from turn 1)
4. `What about SQL?` (switches topic while retaining Advanced)
5. `What do you remember about my profile?`

## Tests
```bash
python -m unittest discover -s tests -v
```

## Structure
```text
PrepMate_P22/
├── app.py
├── prepmate/ (chat engine, memory, database, retriever, config)
├── data/resources.json
├── tests/
├── evidence/
├── requirements.txt
└── README.md
```

## Current limitations
- The resource catalogue is a small curated prototype, not a comprehensive or live job-resource index.
- The embedding model downloads on first launch; this requires internet access.
- The response layer is deterministic and does not yet use a generative LLM.
- Profile extraction uses transparent regular expressions and may miss ambiguous phrasing.
- No live job listings, application tracking or external account integrations are included.

## Privacy
Data is stored in a local SQLite database under `.prepmate/`. Use synthetic profile IDs and do not enter sensitive information. The database is excluded from Git by `.gitignore`.

## Team ownership
Update `CONTRIBUTIONS.md` only after actual work and commits have been completed and verified.


## Expanded resource catalogue
The catalogue contains 71 curated resource records across aptitude, logical reasoning, verbal ability, Python, SQL, statistics, data science, data analytics, machine learning, ML engineering, NLP, deep learning, system design, projects and interview preparation.

New records include:
- `target_roles`: intended placement roles such as Data Scientist, Data Analyst, ML Engineer and General Placement.
- `resource_type`: course, practice, documentation, guide, learning path or similar resource format.

The retriever includes these metadata fields in the indexed text. The application displays title, category, level, description and source URL.

The catalogue is a curated starter set, not an exhaustive or independently audited ranking of learning materials. Check provider access, prerequisites, pricing and current availability before relying on a resource. Some providers may require an account or paid subscription.


## Version 6 improvements
- Explicit topics in the current request are treated as hard retrieval constraints.
- Multiple named topics can be retrieved together.
- A role explicitly stated in the current request takes precedence over a saved target role.
- Project requests return dedicated hands-on project briefs, rather than generic resources that merely mention projects.
- Project briefs include dataset links and implementation objectives.


## Version 6.6 – Multi-turn conversational context
- Reads recent conversation turns before processing the current request.
- Recognizes follow-up language such as "what about", "how about", "advanced ones", "more resources" and "same for".
- Inherits a missing topic and/or difficulty from the most recent relevant resource request.
- Explicit topics and difficulty levels in the current message take precedence over inherited context.
- A standalone new topic request does not inherit an old difficulty.
- Conversation context is derived from the recent conversation log; persistent student preferences remain in the separate `student_memory` table.


## Version 6.7 – Duplicate-free resource recommendations
- Persist stable resource IDs with each assistant response in SQLite.
- Automatically migrate existing V6.6 databases by adding the `resource_ids` column when absent.
- Detect explicit requests for additional resources separately from ordinary topic/difficulty changes.
- Exclude resources already shown in the active follow-up chain before ranking and returning new results.
- Return a clear no-more-results message instead of repeating resources when the matching catalogue is exhausted.
- Added tests for ID persistence, new-result pagination, and graceful catalogue exhaustion.


## Version 6.8 – Unsupported-topic handling and UI alignment
- Recognize explicit quantum-computing requests as a distinct topic, even though the current catalogue has no quantum-computing resources.
- Return a clear no-match response instead of allowing semantic similarity or a saved target role to surface unrelated resources.
- Display L5–L8 in the Streamlit sidebar so the visible capability list matches the implemented features.
- Add regression tests for unsupported-topic detection and saved-role fallback prevention.
- Ensure SQLite connections are closed after each transaction, eliminating resource warnings.


## Version 6.9 – Generic unsupported-topic handling
- Detect explicit subject phrases in common requests such as "resources for X", "courses about X" and "what about X".
- Compare requested subject terms with the resource catalogue taxonomy (categories, skills and resource titles), rather than hardcoding individual unsupported topics.
- If a request contains an unsupported topic, return a clear no-match response instead of surfacing semantically similar but unrelated resources.
- Mixed requests containing supported and unsupported topics are not silently narrowed to only the supported topic.
- Generic placement requests and recognized roles are excluded from unsupported-topic detection.
- Added regression tests for quantum computing, cybersecurity, blockchain, mixed-topic requests and supported-topic false positives.

This is a lightweight, catalogue-aware heuristic suitable for the assignment prototype. Ambiguous or unusually phrased topics may still require broader intent parsing or a language-model-based classifier.


## V7.0 update
- Added a visible V7.0 version marker in the Streamlit interface so the running deployment can be verified.
- Strengthened and regression-tested unsupported compound-topic handling, including the exact "Quantum Computing" request when the catalogue contains the generic word "computing" in an unrelated resource title.
- The saved target role must not be used as a fallback when an explicitly requested topic is unsupported.
