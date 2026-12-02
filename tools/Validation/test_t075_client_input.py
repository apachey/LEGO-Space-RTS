"""Run the EXACT director launcher with real Godot GUI/InputEvent routing.
Opens one real renderer window and exits automatically. No direct command calls.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--artifacts', type=Path, default=ROOT / 'Artifacts' / ('T075-Client-Input-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')))
    args = parser.parse_args()
    output = args.artifacts.resolve(); output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, T075_REVIEW_DIR=str(output), T075_INPUT_TRACE=str(output))
    log = output / 'launcher.log'
    with log.open('w') as stream:
        result = subprocess.run(['/bin/bash', str(ROOT / 'Builds/macOS/Play T075 AI Match.command'), '--input-test'], cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
    text = log.read_text()
    errors = re.findall(r'^ERROR:.*|^SCRIPT ERROR:.*|.*Unhandled exception.*', text, re.MULTILINE)
    receipt = output / 'InputTest/interaction-result.json'
    data = json.loads(receipt.read_text()) if receipt.exists() else {}
    passed = result.returncode == 0 and not errors and 'T075 INPUT TEST PASS' in text and data.get('status') == 'PASS' and data.get('replayMatched') is True
    report = dict(status='PASS' if passed else 'FAIL', exitCode=result.returncode, runtimeErrors=errors, interaction=data)
    (output / 'checked-result.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))
    return 0 if passed else 1

if __name__ == '__main__':
    raise SystemExit(main())
