# Daybook API

A single-user, local FastAPI service combining daily entries from scripts or manual imports. No automatic third-party sync. Use Python 3.12.

```sh
pip install -r requirements.txt
python test.py
export DAYBOOK_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
uvicorn main:app --host 127.0.0.1 --port 8765 &
curl -X PUT http://127.0.0.1:8765/days/2026-01-01 -H "Authorization: Bearer $DAYBOOK_KEY" -H 'Content-Type: application/json' -d '{"sleep_hours":7.5,"exercise_minutes":20,"pages":14,"commits":3}'
curl -H "Authorization: Bearer $DAYBOOK_KEY" 'http://127.0.0.1:8765/life?start=2026-01-01&end=2026-01-07'
```

PUT replaces the entire day. DELETE /days/YYYY-MM-DD removes it. Sleep averages exclude missing days. Keep the key private. Data is stored unencrypted in daily.sqlite or DAYBOOK_PATH. Restrict file access and keep the server on loopback.
