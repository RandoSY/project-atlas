"""Read-only local stdio server. No HTTP listener or Google API calls."""
import sys
from datetime import date
from contextlib import closing
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
import lab

demo=False
server=FastMCP('IAS Sleep Lab')
ro=ToolAnnotations(readOnlyHint=True,destructiveHint=False,openWorldHint=False)
# The decorators below register ordinary functions. The CLI calls them directly,
# while FastMCP derives tool names and argument schemas from their signatures.
# SQLite enforces read-only access. The annotations alone cannot enforce it.
def read(first,last):
    a,b=map(date.fromisoformat,(first,last))
    if not 0<=(b-a).days<366:
        raise ValueError('Choose 1 to 366 activity dates.')
    with closing(lab.database(demo,readonly=True)) as db:
        return lab.report(db,a,b)

@server.tool(annotations=ro)
def daily_summary(first:str,last:str)->dict[str,object]:
    """Inclusive YYYY-MM-DD Indianapolis activity dates, paired with following wake dates. No free text."""
    return dict(simulated=demo,rows=read(first,last))

@server.tool(annotations=ro)
def hourly_activity(day:str)->dict[str,object]:
    """One YYYY-MM-DD day of steps, distance in meters and mean bpm with local offsets."""
    with closing(lab.database(demo,readonly=True)) as db:
        rows=db.execute('select local,steps,meters,bpm from hourly where day=? order by utc',(date.fromisoformat(day).isoformat(),))
        return dict(simulated=demo,hours=[dict(zip(['time','steps','meters','bpm'],r)) for r in rows])

@server.tool(annotations=ro)
def sleep_association(first:str,last:str,x:str='steps',y:str='awake')->dict[str,object]:
    """Exploratory Spearman only. x: steps, evening, exercise, late_exercise, day_bpm, caffeine, nap. y: awake, awakenings, asleep, rested. Minutes except counts, binary caffeine and 1-5 rested."""
    return dict(simulated=demo,**lab.correlate(read(first,last),x,y))

