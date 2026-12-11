"""Reject mutable action dependencies and unnecessary checkout credentials."""
from pathlib import Path
import re
errors=[]
for path in Path(".github/workflows").glob("*.y*ml"):
    text=path.read_text()
    for match in re.finditer(r"uses:\s*([^\s#]+)",text):
        action=match.group(1)
        if not action.startswith("./") and not re.fullmatch(r"[\w./-]+@[0-9a-f]{40}",action):
            errors.append(f"{path}: action must use a full commit SHA")
    for match in re.finditer(r"uses:\s*actions/checkout@[^\n]+\n(.*?)(?=\n      -|\Z)",text,re.S):
        if "persist-credentials: false" not in match.group(1):
            errors.append(f"{path}: checkout must not persist credentials")
    if re.search(r"^\s*contents:\s*write\s*$",text,re.M):
        errors.append(f"{path}: review write permissions; release uses its separate scoped token")
    if "pull_request_target:" in text:
        errors.append(f"{path}: privileged PR events require a separate security review")
if errors:
    raise SystemExit("\n".join(errors))
print("PASS: workflow action pins, checkout credentials and token permissions")
