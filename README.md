# PrepMate – Conversational Placement Preparation Resource Finder

PrepMate is a Python-based conversational application that helps students discover curated placement-preparation resources. Students can describe their target role, preferred skills, preparation timeline, experience level, and learning needs in natural language. The application uses saved profile information and conversational context to return relevant resources from its local catalogue.

## Implementation overview

PrepMate is implemented as a lightweight Streamlit application with a modular Python backend.

### Application flow

1. **Student interaction:** The Streamlit interface accepts natural-language requests and displays responses, resource details, links, and saved profile information.
2. **Request processing:** The application validates the input, identifies the request intent, and resolves relevant topic, role, and difficulty constraints.
3. **Context and profile handling:** The application reads recent conversation turns and saved student preferences to interpret follow-up requests and personalize retrieval.
4. **Semantic retrieval:** A Sentence Transformer encodes the resource catalogue and user query. FAISS performs similarity search to identify candidate resources.
5. **Filtering and ranking:** Candidate resources are constrained by explicitly requested topics, roles, and difficulty levels. Previously displayed resource IDs are excluded from additional-resource requests.
6. **Response generation:** The application assembles a deterministic response from the selected resource metadata and displays it in the Streamlit interface.

The application does not call a hosted generative LLM. Responses are assembled using controlled application logic and catalogue metadata.

## Core capabilities

- **Persistent student profile (L5):** Stores explicit student preferences and preparation goals in a local SQLite database. The same Profile ID can be used to retrieve the saved profile in a later session.
- **Semantic resource retrieval (L6):** Uses Sentence Transformers and FAISS to search the curated resource catalogue based on the meaning of a request.
- **Conversational context (L7):** Uses recent conversation turns to interpret follow-up requests. Missing topics or difficulty levels can be inherited from relevant context, while explicit details in the current message take precedence.
- **Duplicate-free recommendations (L8):** Stores the IDs of resources already displayed and excludes them from subsequent requests for more resources. If the matching catalogue is exhausted, the application returns a clear no-more-results response.
- **Topic and role constraints:** Treats explicitly requested topics as retrieval constraints, supports requests involving multiple topics, and gives a role stated in the current request precedence over a saved target role.
- **Unsupported-topic handling:** Checks explicit subject requests against the resource catalogue. If a requested subject is not represented, the application returns a no-match response rather than substituting unrelated resources. Mixed supported and unsupported topic requests are not silently narrowed.
- **Placement resource coverage:** Includes resources for aptitude, logical reasoning, verbal ability, Python, SQL, statistics, data science, data analytics, machine learning, ML engineering, NLP, deep learning, system design, projects, and interview preparation.

## Resource catalogue

The local catalogue is stored in `data/resources.json` and contains 71 curated resource records. Each record can include fields such as:

- Resource title and unique ID
- Category, skills, and difficulty level
- Description and source URL
- Target roles
- Resource type, such as course, practice, documentation, guide, or learning path

The catalogue is a curated starter collection, not a comprehensive or live index of learning materials. Provider access, prerequisites, pricing, and availability may change; check the source before relying on a resource.

## Technology stack

- **Python** – application logic and orchestration
- **Streamlit** – conversational user interface
- **SQLite** – persistent profile and conversation storage
- **Sentence Transformers (`all-MiniLM-L6-v2`)** – text embeddings
- **FAISS** – vector similarity search
- **JSON** – curated resource catalogue

## Project structure

```text
.
├── app.py
├── data/
│   └── resources.json
├── prepmate/
│   ├── chat_engine.py
│   ├── config.py
│   ├── database.py
│   ├── memory.py
│   └── retriever.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The `.prepmate/` directory is created locally at runtime to store the SQLite database. It is local application state and should not be committed to source control.

## Requirements

- Python 3.10 or later
- Internet access on first launch to download the Sentence Transformer model

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\\Scripts\\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the application

```bash
streamlit run app.py
```

Use the same Profile ID in the sidebar to access the saved profile and conversation history in later sessions.

## Example interaction

1. `I'm preparing for a Data Scientist role. I prefer Python and Machine Learning. I have 3 months.`
2. `Suggest resources for advanced interview preparation.`
3. `Can you suggest some advanced ones?`
4. `What about SQL?`
5. `What do you remember about my profile?`

## Run tests

Run the automated test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

## Limitations

- The resource catalogue is curated and limited in scope; it is not a live or exhaustive resource index.
- The embedding model is downloaded on first launch and requires internet access.
- Responses are deterministic and do not use a generative LLM.
- Profile extraction uses rule-based patterns and may not capture ambiguous or unusually phrased information.
- The application does not provide live job listings, application tracking, or external account integrations.

## Privacy

Student profile details and conversation history are stored in a local SQLite database under `.prepmate/`. Use a non-sensitive Profile ID and avoid entering sensitive personal information. The runtime database and local environment files are excluded from Git through `.gitignore`.
