"""Minimal operational audit events; never log medical images or identifiers."""
import logging,json
from datetime import datetime,timezone
def record(event,outcome):
    logging.getLogger("medical.audit").info(json.dumps({"timestamp":datetime.now(timezone.utc).isoformat(),"event":event,"outcome":outcome}))
