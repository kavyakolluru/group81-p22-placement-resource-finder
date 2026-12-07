# P22 Placement Preparation Resource Finder

**Group 81 · Conversational AI Assignment 1 · Phase I**

A Python conversational AI that searches a local placement-preparation catalogue and remembers a student's goals within a session. The catalogue contains 11 synthetic aptitude and interview entries. Responses show the matching titles and catalogue excerpts.

**Streamlit:** [Open the live app](https://group-81-p22-placement-resource-finder-nvydxsagnectxqwqdt9fgb.streamlit.app/)

## Run on Windows with Python 3.14.5

The included Windows run passed all seven assignment scenarios on Python 3.14.5.
Extract this ZIP and open PowerShell in the `ConversationalAI` folder that contains
`main.py`. Use a fresh folder if you previously created a virtual environment
with a different Python version.

```powershell
py -3.14 --version
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Check that the version commands report `Python 3.14.5`. If the launcher selects a
different patch release, use the full path to your Python 3.14.5 executable to
create the virtual environment. The requirements file lists minimum versions.
To record the exact versions installed for your run, use
`.\.venv\Scripts\python.exe -m pip freeze`.

The first run ordinarily downloads the public [all-MiniLM-L6-v2 model](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) from Hugging Face. No API key is required for local inference. For a predownloaded model, set `P22_MODEL_PATH` to the directory containing the model files. See [Model setup](docs/MODEL_SETUP.md) for the exact revision and download alternatives. Use a wheel-compatible platform for PyTorch and FAISS.

## Run the Terminal CLI

```powershell
.\.venv\Scripts\python.exe main.py
```

**What happens:**
- Interactive terminal chatbot
- Type messages and press Enter
- System responds in-terminal
- Type `quit` to exit

Try these turns in the same session:

1. `I want to become a backend developer and practice SQL`
2. `What was my earlier goal?`
3. `What resources do you recommend for me?`
4. `Show me quantitative aptitude practice`
5. `quit`

The bot should recall the stated goal and recommend the SQL/database guide on the third turn. Each new CLI run starts a fresh session. The SQLite file retains records locally, and the application does not resume old sessions.

## Tests and evidence

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.demo_scenarios --evidence-dir evidence
```

The tests cover five functional scenarios, two edge scenarios, and regressions
for goal contractions and the SQLite role lookup. The second command writes
seven transcripts and `results.json` to `evidence/`, replacing the included
Windows run evidence. Use a different directory if you want to keep both runs.

## How it works

- **L1–L3:** `main.py` launches the CLI. `src/placement_resource_finder.py` validates input, routes exact commands and recognized intents, and formats responses.
- **L5:** `src/memory_manager.py` stores goals, extracted roles/skills and turns in SQLite. Personalized follow-ups read the latest saved goal in the current session. `src/database_setup.py` owns the schema and catalogue queries.
- **L6:** `src/semantic_retriever.py` normalizes MiniLM embeddings and uses an in-memory exact FAISS inner-product index. For unit-normalized vectors the score is cosine similarity. Results below 0.30 are omitted and at most five are shown.

## Team contributions

| Team member | Contribution |
| --- | --- |
| Kolluru Kavya | Semantic retrieval with MiniLM and FAISS, and integration of saved goals into personalized recommendations.|
| Sreelatha Kandula | SQLite goal storage and recall within the active session.|
| Peramasani Rajesh | Command-line interface, input validation, and routing for commands, goals, and search requests.|
| Batchu Gopika Sai Rama Niharika | Acceptance tests and generation of conversation transcripts and test results.|

## Limitations

- The local catalogue contains 11 synthetic aptitude and interview resources, so coverage is limited. Some lower-ranked results may be only loosely related to the query.
- Goal-setting, goal recall, and personalized follow-ups rely on a limited set of English phrases. Unrecognized phrasing may be treated as a general resource search.
- Each CLI run starts a new session. SQLite retains previous records locally, but the new session cannot recall goals from an earlier session.
