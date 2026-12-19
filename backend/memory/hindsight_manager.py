from hindsight_client import Hindsight

client = Hindsight(base_url="http://localhost:8888")
BANK_ID = "incidentmind-ai"
_bank_ready = False


def ensure_bank():
    global _bank_ready

    if _bank_ready:
        return

    try:
        client.create_bank(bank_id=BANK_ID, name="IncidentMind AI")
    except Exception as exc:
        # The bank may already exist from an earlier run.
        message = str(exc).lower()
        if not any(word in message for word in ("already exists", "already created", "duplicate")):
            raise

    _bank_ready = True


def store_incident(content: str):
    ensure_bank()
    client.retain(bank_id=BANK_ID, content=content)
    return {"message": "Incident successfully stored!"}


def recall_incidents(query: str):
    ensure_bank()
    result = client.recall(bank_id=BANK_ID, query=query)

    # Display only the top 10 retrieved memories.
    return [memory.text for memory in result.results[:10]]