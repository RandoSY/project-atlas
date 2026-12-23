# IAS Google Health Importer · 1.0.0 preview
Open START-HERE.html after extracting. Start with demo.html. Windows: setup.cmd then Start.cmd. Raspberry Pi: sh setup.sh then sh start.sh.

## Antigravity handoff
ias.py handles OAuth, source checks, hourly imports and SQLite. explorer.py serves console.tpl on loopback and maps metrics.json to API calls. dashboard.tpl generates the offline report. Run python -m unittest -v inside the venv. Test a single completed date first. The tests use mocks. Native Windows, Pi hardware, live OAuth and individual Google API collections need acceptance testing. Check beta schemas, source attribution, coverage and consent renewal before deployment. Keep private data and credentials outside the repository. Use synthetic fixtures only. Direct REST implementation, independent of ghealth. No production IAS internals included.
