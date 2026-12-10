"""Offline context packaging and advisory resource planning."""
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

ALLOWED = {'.md', '.txt', '.json', '.toml', '.yaml', '.yml', '.rst'}
DENIED = {'private', 'secrets', 'credentials', 'node_modules', '__pycache__'}
SECRET = re.compile(r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16})\b|(?im:^\s*["\']?(?:api[_-]?key|password|access[_-]?token|secret[_-]?key)["\']?\s*[:=]\s*["\']?[^\s"\']{8,})')

class RCMError(ValueError):
    pass


def checked_path(root, name):
    if not isinstance(name, str) or '\\' in name or ':' in name:
        raise RCMError('Use relative POSIX-style paths')
    p = PurePosixPath(name)
    if not p.parts or p.is_absolute() or '..' in p.parts or p.as_posix() != name:
        raise RCMError(f'Invalid path: {name}')
    cur = root
    for part in p.parts:
        low = part.lower()
        if low in DENIED or low.startswith('.') or any(w in low for w in ('credential','secret','password','token')):
            raise RCMError(f'Excluded path: {name}')
        cur = cur / part
        if cur.is_symlink() or getattr(cur, 'is_junction', lambda: False)():
            raise RCMError(f'Link rejected: {name}')
    if p.suffix.lower() not in ALLOWED or not cur.is_file() or not cur.resolve().is_relative_to(root):
        raise RCMError(f'Unsupported or out-of-root file: {name}')
    return cur


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(root, names, budget=65536, max_file=32768):
    """Build deterministic byte-bounded context from an explicit priority-ordered list."""
    if type(budget) is not int or type(max_file) is not int or not (0 < budget <= 16777216 and 0 < max_file <= 16777216):
        raise RCMError('Budgets must be integer bytes between 1 and 16777216')
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not isinstance(names, list) or not names or any(not isinstance(n, str) for n in names) or len(set(names)) != len(names):
        raise RCMError('Require a directory and a nonempty unique file list')
    entries, chunks = [], []
    used = 0
    for name in names:
        path = checked_path(root, name)
        with path.open('rb') as f:
            data = f.read(max_file + 1)
        if len(data) > max_file:
            raise RCMError(f'File exceeds max-file budget: {name}')
        try:
            value = data.decode('utf-8')
        except UnicodeDecodeError as e:
            raise RCMError(f'Not UTF-8: {name}') from e
        if '\x00' in value or SECRET.search(value):
            raise RCMError(f'Potential secret or binary content in: {name}; review locally')
        chunk = (f'\n--- SOURCE: {json.dumps(name, ensure_ascii=True)} ---\n'+value+'\n').encode('utf-8')
        status = 'omitted_budget'
        if used + len(chunk) <= budget:
            chunks.append(chunk)
            used += len(chunk)
            status = 'included'
        entries.append({'path':name,'status':status,'bytes':len(data),'sha256':digest(data)})
    bundle = b''.join(chunks)
    return bundle, {'schema':1,'budget_bytes':budget,'max_file_bytes':max_file,'bundle_bytes':len(bundle),'bundle_sha256':digest(bundle),'files':entries}


def verify(root, bundle, manifest):
    """Compare current sources and reconstruction; not a digital signature."""
    try:
        if manifest['schema'] != 1: return False
        b, m = build(root,[x['path'] for x in manifest['files']],manifest['budget_bytes'],manifest['max_file_bytes'])
        return m == manifest and b == bundle
    except (ValueError,OSError,KeyError,TypeError,AttributeError):
        return False


def plan(total_mib, reserve_mib, jobs):
    """Greedy advisory admission, priority ordered with stable ties; no OS control."""
    if type(total_mib) is not int or type(reserve_mib) is not int or not 0 <= reserve_mib <= total_mib:
        raise RCMError('Require integer MiB: 0 <= reserve <= total')
    if not isinstance(jobs,list): raise RCMError('Jobs must be a list')
    seen=set()
    for j in jobs:
        if not isinstance(j,dict) or not isinstance(j.get('id'),str) or not j['id'].strip() or j['id'] in seen or type(j.get('memory_mib')) is not int or j['memory_mib'] <= 0 or type(j.get('priority',0)) is not int:
            raise RCMError('Jobs require unique nonempty id, positive integer memory_mib and integer priority')
        seen.add(j['id'])
    remaining=total_mib-reserve_mib
    decisions=[]
    for j in sorted(jobs,key=lambda x:-x.get('priority',0)):
        admitted=j['memory_mib']<=remaining
        if admitted: remaining-=j['memory_mib']
        decisions.append({'id':j['id'],'memory_mib':j['memory_mib'],'priority':j.get('priority',0),'status':'admit' if admitted else 'defer'})
    return {'advisory_only':True,'total_mib':total_mib,'reserve_mib':reserve_mib,'remaining_mib':remaining,'jobs':decisions}
