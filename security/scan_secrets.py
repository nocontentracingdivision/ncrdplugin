"""Run the open-source scanner locally; no source is sent to a scanning service."""
from pathlib import Path
import hashlib, io, json, os, platform, subprocess, tarfile, tempfile, urllib.request, zipfile
URL="https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz"
SHA256="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
WINDOWS=platform.system()=="Windows"
if WINDOWS:
    URL="https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_windows_x64.zip"
    SHA256="d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e"
with urllib.request.urlopen(URL,timeout=60) as response:
    archive=response.read()
if hashlib.sha256(archive).hexdigest()!=SHA256:
    raise SystemExit("Scanner checksum verification failed")
with tempfile.TemporaryDirectory() as tmp:
    binary=Path(tmp)/("gitleaks.exe" if WINDOWS else "gitleaks")
    if WINDOWS:
        with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
            binary.write_bytes(bundle.read("gitleaks.exe"))
    else:
        with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz") as bundle:
            member=bundle.getmember("gitleaks")
            if not member.isfile(): raise SystemExit("Invalid scanner archive")
            binary.write_bytes(bundle.extractfile(member).read())
    binary.chmod(0o700)
    # Current checkout, including all source files. Historical commits need a separate audit.
    report=Path(tmp)/"report.json"
    result=subprocess.run([str(binary),"dir",".","--redact=100","--no-banner","--report-format","json","--report-path",str(report)])
    if report.exists():
        for finding in json.loads(report.read_text()):
            print(f"Finding: {finding['RuleID']} at {finding['File']}:{finding['StartLine']}",flush=True)
    raise SystemExit(result.returncode)
