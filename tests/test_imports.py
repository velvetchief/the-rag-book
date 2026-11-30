"""Import smoke test for the lab code.

Each lab script must import with no API keys and with no network call.
The test imports the script in a new Python process. The process has empty
keys and a socket that refuses every connection.

Run all labs:      pytest tests
Run one lab only:  LAB=lab_01 pytest tests
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ALL_LABS = ["lab_01", "lab_02", "lab_03", "capstone"]
LABS = [os.environ["LAB"]] if os.environ.get("LAB") else ALL_LABS

KEY_NAMES = [
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
    "PINECONE_API_KEY",
    "COHERE_API_KEY",
    "CO_API_KEY",
    "LANGFUSE_PUBLIC_KEY",
    "LANGFUSE_SECRET_KEY",
]

BOOTSTRAP = """
import importlib.util
import socket
import sys


def refuse(*args, **kwargs):
    raise RuntimeError("network call during import")


socket.socket.connect = refuse
socket.socket.connect_ex = refuse
socket.create_connection = refuse

path = sys.argv[1]
spec = importlib.util.spec_from_file_location("lab_main", path)
module = importlib.util.module_from_spec(spec)
sys.modules["lab_main"] = module
spec.loader.exec_module(module)
print("IMPORT_OK")
"""


@pytest.mark.parametrize("lab", LABS)
def test_lab_imports_without_keys_or_network(lab, tmp_path):
    script = ROOT / lab / "main.py"
    assert script.is_file(), f"{script} is missing"

    env = dict(os.environ)
    # An empty value also stops python-dotenv from loading a key from a local .env file.
    for name in KEY_NAMES:
        env[name] = ""

    result = subprocess.run(
        [sys.executable, "-c", BOOTSTRAP, str(script)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stderr[-3000:]
    assert "IMPORT_OK" in result.stdout


@pytest.mark.parametrize("lab", LABS)
def test_lab_names_the_model_in_one_constant(lab):
    source = (ROOT / lab / "main.py").read_text()
    assert source.count('CLAUDE_MODEL = "') == 1
    assert "claude-sonnet-4-6-20250514" not in source
