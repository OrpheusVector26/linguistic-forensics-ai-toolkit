"""File-based multi-session continuity store."""
import json,pathlib
class SessionMemory:
    def __init__(self,path="session.json"): self.path=pathlib.Path(path)
    def load(self): return json.loads(self.path.read_text()) if self.path.exists() else {}
    def save(self,data): self.path.write_text(json.dumps(data,indent=2)); return data
