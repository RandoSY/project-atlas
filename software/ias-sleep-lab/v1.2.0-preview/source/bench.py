"""Offline acceptance test. No Google login, open port or personal data."""
import asyncio
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def run():
    import lab, desktop, ias_mcp as tools
    from main import parse, query
    # Import lazily loaded dependencies now to catch incomplete packages.
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import AuthorizedSession
    first, last = '2026-09-01', '2026-10-30'
    with TemporaryDirectory() as tmp, patch.object(lab, 'DEMO', Path(tmp)/'test.db'), \
            patch.object(desktop, 'DEMO', True), patch.object(tools, 'demo', True):
        with closing(lab.database(True)) as db:
            lab.seed(db)
        # Follow three independent routes into the same analysis engine.
        args = parse(['cli', '--demo', 'association', first, last])
        cli = query(args, tools)
        gui = desktop.dispatch(dict(op='report', first=first, last=last,
                                    x='steps', y='awake'))['analysis']
        _, mcp = asyncio.run(tools.server.call_tool('sleep_association',
                                                    dict(first=first, last=last)))
        if not (cli == mcp == dict(simulated=True, **gui) and cli['n'] == 56 and cli['rho'] == -0.876):
            raise RuntimeError('Interface results disagree or fixture changed.')
        print('PASS | GUI handler = CLI = MCP tool | 56 pairs | rho', cli['rho'])
