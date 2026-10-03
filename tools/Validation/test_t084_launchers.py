#!/usr/bin/env python3
"""Exercise generated Finder launchers with a recording open command."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]

class T084Launchers(unittest.TestCase):
    def test_both_launchers_preserve_godot_user_argument_boundary(self):
        with tempfile.TemporaryDirectory(prefix='T084 launcher ') as tmp:
            directory = Path(tmp).resolve()
            output = directory / 'Build with spaces'
            subprocess.run(['bash', str(ROOT / 'tools/write-t084-launchers.sh'), str(output)], check=True)
            fake_open = directory / 'open'
            fake_open.write_text('#!/bin/bash\nprintf "%s\\0" "$@" > "$T084_TEST_ARGS"\n')
            fake_open.chmod(0o755)
            for title, mode in [('Review', 'review'), ('Play', 'game')]:
                with self.subTest(mode=mode):
                    recorded = directory / 'args'
                    environment = dict(os.environ, PATH=str(directory) + ':' + os.environ['PATH'],
                                       T084_TEST_ARGS=str(recorded))
                    launcher = output / f'{title} Hover Scout.command'
                    self.assertTrue(os.access(launcher, os.X_OK))
                    subprocess.run([str(launcher)], cwd='/', env=environment, check=True)
                    args = recorded.read_bytes().decode().split('\0')[:-1]
                    self.assertEqual(args, ['-n', '-a', str(output / 'LEGO Space RTS.app'),
                                           '--args', '--log-file', str(output / f'T084-{mode}.log'),
                                           '--', f'--t084-{mode}'])

if __name__ == '__main__':
    unittest.main()
