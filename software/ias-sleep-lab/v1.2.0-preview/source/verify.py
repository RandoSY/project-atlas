"""An independent client exercising all three interfaces through real I/O.

Run from source with dependencies installed. Optional arguments replace the
default program, for example python verify.py ..\\Windows\\ias.exe
"""
import asyncio, sys, json, urllib.request, tempfile, os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

program = sys.argv[1:] or [sys.executable, str(Path(__file__).with_name('main.py'))]
first, last = '2026-09-01', '2026-10-30'


async def check():
    # A throwaway home isolates the demonstration from existing journal entries.
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home, USERPROFILE=home)
        async def launch(*args):
            return await asyncio.create_subprocess_exec(*program, *args, env=env,
                                                        stdout=asyncio.subprocess.PIPE)
        cli = await launch('cli','--demo','association',first,last)
        output, _ = await cli.communicate()
        assert cli.returncode == 0
        result = json.loads(output)
        assert result['n'] == 56 and result['rho'] == -0.876
        print('CLI passed')
        # The URL fragment carries a per-session key. Never print it to a log.
        gui = await launch('gui','--demo','--no-browser')
        try:
            url, key = (await gui.stdout.readline()).decode().split()[-1].split('#')
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            assert b'Sleep Lab' in opener.open(url,timeout=10).read()
            data = dict(op='report',first=first,last=last,x='steps',y='awake')
            req = urllib.request.Request(url+'api',json.dumps(data).encode(),
                                          {'Origin':url.rstrip('/'),'X-IAS':key})
            report = json.load(opener.open(req,timeout=10))
            assert dict(simulated=True, **report['analysis']) == result
            print('GUI HTTP report passed')
        finally:
            if gui.returncode is None:
                gui.terminate()
            await gui.wait()
        # The SDK handles initialization, tool discovery and JSON-RPC framing.
        params = StdioServerParameters(command=program[0], args=program[1:]+['mcp','--demo'],env=env)
        async with stdio_client(params) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                assert len(tools)==3 and all(t.annotations.readOnlyHint for t in tools)
                for tool in tools:
                    args = dict(day=first) if tool.name=='hourly_activity' else dict(first=first,last=last)
                    response = await client.call_tool(tool.name,args)
                    value = response.structuredContent
                    assert not response.isError and value['simulated']
                    if tool.name=='sleep_association':
                        assert value == result
                    elif tool.name=='daily_summary':
                        assert len(value['rows'])==60
                    else:
                        assert len(value['hours'])==24
                    print(tool.name,'passed')
if __name__ == '__main__':
    asyncio.run(check())
