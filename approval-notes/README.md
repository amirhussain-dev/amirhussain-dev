# Approval Notes

Python 3.12 · pip install -r requirements.txt · python test.py

Register an MCP stdio server with command set to your virtual environment's absolute python executable and args containing the absolute path to server.py. Ask the client to propose a new note, then independently run python server.py review from a trusted terminal. Inspect the escaped JSON, including current text, before typing approve or reject. List notes to confirm. Requests expire after 15 minutes and are bound to a single revision.

SQLite stores real local notes and review history in plaintext. Set NOTES_DB to the same absolute private path in both processes. Deleted text may remain in history. Keep the database and reviewer shell inaccessible to the AI client. This protects against unapproved MCP calls only. It does not isolate an agent with shell or database access. All connected clients can read approved notes. No hosted backend is required.
