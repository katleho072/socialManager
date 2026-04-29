# instagram_bot/session_manager.py
import json
import os
from datetime import datetime
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class SessionManager:
    """Manage multiple Instagram sessions"""

    def __init__(self, config_file: str = "sessions/sessions.json"):
        self.config_file = config_file
        self.sessions = {}
        self.load_config()

    def load_config(self):
        """Load session configurations"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = {"sessions": []}
            self.save_config()

    def save_config(self):
        """Save session configurations"""
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)

    def add_session(self, username: str, session_data: Dict):
        """Add or update a session"""
        session_found = False

        for session in self.config["sessions"]:
            if session.get("username") == username:
                session.update(session_data)
                session["last_updated"] = datetime.now().isoformat()
                session_found = True
                break

        if not session_found:
            session_data.update({
                "username": username,
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat()
            })
            self.config["sessions"].append(session_data)

        self.save_config()

    def get_session(self, username: str) -> Dict:
        """Get session data for a username"""
        for session in self.config.get("sessions", []):
            if session.get("username") == username:
                return session
        return {}

    def get_all_sessions(self) -> List[Dict]:
        """Get all stored sessions"""
        return self.config.get("sessions", [])