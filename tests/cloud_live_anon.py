"""Read-only live check: anonymous role must be denied table SELECT (no rows requested)."""
import json,re,urllib.request,urllib.error
from pathlib import Path
source=Path('cloud.js').read_text()
base,key=re.search(r"const BASE='([^']+)',KEY='([^']+)'",source).groups()
request=urllib.request.Request(base+'/rest/v1/echo_sessions?select=id&limit=0',headers={'apikey':key,'Accept':'application/json'})
try:
    with urllib.request.urlopen(request,timeout=20) as r:
        raise AssertionError(f'Anonymous SELECT returned HTTP {r.status}; expected permission denial')
except urllib.error.HTTPError as e:
    body=json.loads(e.read())
    assert e.code in (401,403) and body.get('code')=='42501',f'Expected PostgreSQL permission denial, got HTTP {e.code}, code {body.get("code")}'
print('Live anonymous SELECT denied by PostgreSQL privileges; authenticated cross-account RLS remains untested.')
