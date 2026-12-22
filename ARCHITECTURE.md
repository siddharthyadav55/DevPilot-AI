# Architecture

    React (Vite) -> FastAPI: api/ (routes) -> services/ (logic)
                                |-> SQLite, later PostgreSQL (users, files, chats)
                                |-> Qdrant (code chunks, filtered by user and repository)
                                |-> LLM service (Ollama or hosted API)

Indexing: upload -> safe extract -> scan -> parse -> chunk with line numbers -> embed -> store.
Chat: question -> embed -> search this repository -> build context -> LLM -> cited lines.
Uploaded code is only read, never run.
