import json
from flask import request

from database import db
from models import ActivityEvent


def log_activity(event_type, user_id=None, metadata=None, session_id=None):
    sid = session_id or request.headers.get("X-Session-ID") or request.cookies.get("finance_session")
    if metadata is not None:
        safe_metadata = json.dumps(metadata, separators=(",", ":"), default=str)
    else:
        safe_metadata = None
    db.session.add(ActivityEvent(
        user_id=user_id,
        event_type=event_type,
        session_id=sid,
        metadata_json=safe_metadata,
    ))
