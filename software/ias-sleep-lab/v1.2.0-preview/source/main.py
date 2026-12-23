"""Start here. One invocation selects one interface to the IAS laboratory."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
from contextlib import closing

VERSION = '1.2.0-preview'


def parse(argv):
    # Double-clicking a Windows console program supplies no extra arguments.
    # Insert "gui" so double-click and an explicit "ias gui" follow one path.
    if not argv:
        argv = ['gui']
    parser = argparse.ArgumentParser(prog='ias', description=__doc__)
    parser.add_argument('--version', action='version', version=VERSION)
    modes = parser.add_subparsers(dest='mode', required=True)
    gui = modes.add_parser('gui', help='open the local dashboard')
    gui.add_argument('--no-browser', action='store_true', help='print private link only')
    gui.add_argument('--tunnel', action='store_true', help='use fixed OAuth port 8765 for SSH')
    cli = modes.add_parser('cli', help='ask one question and exit')
    mcp = modes.add_parser('mcp', help='serve read-only tools over standard I/O')
    for mode in (gui, cli, mcp):
        mode.add_argument('--demo', action='store_true', help='use separate synthetic data')
    # Put --demo directly after the mode so all commands have the same shape.
    commands = cli.add_subparsers(dest='action', required=True)
    for name in ('summary', 'association'):
        sub = commands.add_parser(name)
        sub.add_argument('first', help='first activity date YYYY-MM-DD')
        sub.add_argument('last', help='last activity date, inclusive')
    import lab
    commands.choices["association"].add_argument('--x', choices=lab.X, default='steps')
    commands.choices["association"].add_argument('--y', choices=lab.Y, default='awake')
    commands.add_parser('hours').add_argument('day')
    commands.add_parser('config', help='print MCP client configuration')
    commands.add_parser('test', help='offline check using a temporary database')
    return parser.parse_args(argv)


def config(demo):
    # A client needs an absolute path because its working directory may differ.
    # The Pi launcher records its permanent location before unpacking Python.
    if os.getenv('IAS_PI_LAUNCHER'):
        command, args = os.environ['IAS_PI_LAUNCHER'], []
    elif getattr(sys, 'frozen', False):
        command, args = sys.executable, []
    else:
        command, args = sys.executable, [str(Path(__file__).resolve())]
    args += ['mcp'] + (['--demo'] if demo else [])
    name = 'ias-demo' if demo else 'ias-live'
    return {'mcpServers': {name: {'command': command, 'args': args}}}


def query(args, tools):
    # This is the whole CLI adapter. The functions are also MCP tools.
    # We never parse a printed table to get the numbers back.
    if args.action == 'hours':
        return tools.hourly_activity(args.day)
    if args.action == 'summary':
        return tools.daily_summary(args.first, args.last)
    return tools.sleep_association(args.first, args.last, args.x, args.y)


def main(argv):
    os.umask(0o077)
    args = parse(argv)
    if args.mode == 'gui':
        import desktop
        desktop.run(args.demo, args.no_browser)
        return
    if args.mode == 'cli' and args.action == 'config':
        print(json.dumps(config(args.demo), indent=2))
        return
    if args.mode == 'cli' and args.action == 'test':
        import bench
        bench.run()
        return

    import lab
    import ias_mcp as tools
    tools.demo = args.demo
    if args.demo and args.mode == 'cli':
        # Only CLI and GUI can initialize the synthetic file. The MCP server
        # never creates a database, even on its first request.
        with closing(lab.database(True)) as db:
            lab.seed(db)
    if args.mode == 'mcp':
        # stdout belongs to the protocol. Even a friendly welcome message
        # here would be mistaken for a JSON-RPC response by the client.
        tools.server.run(transport='stdio')
    else:
        print(json.dumps(query(args, tools), indent=2))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (ValueError, sqlite3.Error, OSError) as error:
        print(f'IAS: {error}', file=sys.stderr)
        if isinstance(error, sqlite3.Error):
            print('Initialize the matching archive in the dashboard first.', file=sys.stderr)
        if not sys.argv[1:] and sys.stdin.isatty():
            input('Press Enter to close.')
        sys.exit(1)
