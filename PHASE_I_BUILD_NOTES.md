# Phase I build notes

Implemented in this starter build:
- L1–L3: conversational interface, application orchestration, controlled response logic and input validation.
- L5: SQLite persistence for student profile facts and conversation history.
- L6: Sentence Transformer embeddings + FAISS inner-product search over normalized vectors.
- Curated placement resource catalogue in `data/resources.json`.

Validation still required:
- Install dependencies in a clean environment and run the app.
- Execute and capture all five assignment use cases.
- Execute at least two additional negative/edge tests.
- Review semantic retrieval quality using representative queries.
- Review memory extraction edge cases.
- Capture real screenshots/transcripts and record actual limitations.

No runtime evidence, Git commits, individual timestamps or Stream URL are claimed by this package.

## Iteration 2 fixes based on actual user execution
- Restricted experience-level extraction to explicit self-descriptions so requests for advanced resources do not overwrite the student's proficiency.
- Expanded memory-recall intent phrases to recognize preparation-preference questions.
- Removed duplicate saved-profile rendering for memory-recall responses.
- Added transparent ranking boosts for explicitly requested difficulty and stored skill matches.
- Added unit tests for the above regression cases.

## Version 3 retrieval refinement
- Difficulty words in the current query are treated as query constraints, not profile updates.
- When a difficulty is explicit, retrieval searches the full indexed catalogue before filtering to that level, then ranks by semantic similarity and saved-skill overlap.
- This prevents beginner/intermediate items from appearing in an explicitly advanced-only request.


## Version 4 retrieval refinement
- Added explicit topic/category constraints in addition to difficulty constraints.
- For a query such as “beginner resources for SQL”, results are restricted to the SQL category and Beginner level.
- For “intermediate Python resources”, results are restricted to the Python category and Intermediate level.
- The full FAISS catalogue is searched before constraints are applied, avoiding top-k candidate truncation.
- Automated regression tests cover both topic + difficulty combinations.


## Expanded resource catalogue
- Expanded from 30 to 66 resource records.
- Added placement aptitude, logical reasoning and verbal ability.
- Added role metadata for Data Scientist, Data Analyst, ML Engineer and general placement preparation.
- Added resource-type metadata (course, practice, documentation, guide, etc.).
- Updated semantic index text to include target roles and resource types.
- Added dataset integrity and domain-coverage tests.
- URLs are curated source destinations; availability and access conditions should be checked during final project validation.


## Version 6 retrieval and project-intent improvements
- Added explicit multi-topic detection so requests naming multiple domains retain all named domains.
- Added explicit current-turn role detection; an explicit role overrides the saved target role for retrieval.
- Added hard category and role constraints after semantic candidate retrieval.
- Added a dedicated project-intent path that returns only hands-on project briefs.
- Added five project briefs with dataset destinations and implementation objectives.
- Added regression tests for the four observed retrieval/personalization issues.


## Version 6.1 validation refinements
- Reclassified broad placement and coding collections so they no longer appear as strict Aptitude matches.
- Separated the Data Scientist role phrase from the Data Science topic classifier.
- Saved role context is no longer applied to a specifically named topic request.
- Added regression tests for the issues found in live screenshot validation.


## Version 6.2 memory-extraction refinement
- Restrict target-role extraction to explicitly named supported job roles.
- Prevent generic wording such as "resources for placements" from being saved as a target role.
- Preserve explicit role extraction for Data Scientist and ML Engineer project/preparation requests.
- Added regression tests for role-memory false positives.


## Version 6.3 legacy profile cleanup
- Added validation of previously saved target-role values whenever profile memory is updated.
- Invalid legacy values such as "Placements" are deleted from the saved target role.
- Recognized roles such as Data Scientist and ML Engineer are preserved.
- Added regression tests for stale-value cleanup and valid-role preservation.


## Version 6.4 target-role recall intent
- Added direct memory intent handling for "What is my target role?" and common variants.
- Returns the saved role without running semantic resource retrieval.
- If no role is saved, explicitly tells the student that no target role is currently stored.
- Added regression tests for both saved-role and missing-role scenarios.


## Version 6.5 target-role recall intent fix
- Added target-role recall phrases to the memory-intent routing list.
- The direct recall handler from V6.4 is now reachable for these user questions.
- Added tests proving the saved role is returned without invoking resource retrieval, including the no-role-saved case.


## Version 6.6 – Multi-turn conversational context
### Implementation
- The chat engine reads the latest conversation turns before saving the current message.
- Added deterministic follow-up detection for "what about", "how about", "advanced ones", "more resources", "another few", and related elliptical phrasing.
- Added context resolution that retrieves the latest explicit category and difficulty from prior user turns.
- Current-turn explicit category and difficulty override inherited values.
- Contextual category and level are added to the semantic query and applied as hard filters after retrieval.
- Saved profile preferences remain separate from short-term conversational context.

### Validation
- Follow-up difficulty request inherits the previous Python category.
- Topic switch to SQL retains the previous Advanced difficulty.
- "More resources" inherits the latest category and level.
- A standalone new SQL request does not inherit an old Advanced filter.
- Existing memory, retrieval, resource catalogue and role-filter tests remain passing.


## Version 6.7 – Duplicate-free resource recommendations
### Implementation
- Added a `resource_ids` JSON column to `conversation_log`; existing SQLite databases are migrated automatically at startup.
- Every assistant turn now stores the IDs of resources actually displayed.
- A follow-up asking for "more" or "another" collects IDs from the active recommendation chain and excludes them from subsequent results.
- Topic/difficulty follow-ups remain independent of duplicate exclusion unless the user explicitly asks for more.
- If no unseen resource matches the current topic and difficulty, PrepMate explains that the current catalogue is exhausted rather than repeating results.

### Validation
- Verified resource IDs persist and can be read from recent conversation turns.
- Verified a catalogue with seven matching items returns five initially and only the remaining two on a "more" request.
- Verified the actual catalogue's two Advanced Python resources are not repeated; the next request returns a clear exhaustion message.
- Existing context inheritance, memory, role filtering and catalogue tests remain passing.
