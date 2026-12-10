import argparse
import json
import sys
from pathlib import Path
from .core import build, verify, plan, RCMError

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def main(argv=None):
    parser=argparse.ArgumentParser(prog='cortex-rcm',description='Local context packaging and advisory resource planning')
    sub=parser.add_subparsers(dest='command',required=True)
    b=sub.add_parser('build'); b.add_argument('--root',required=True); b.add_argument('--files',required=True); b.add_argument('--out',required=True); b.add_argument('--budget',type=int,default=65536); b.add_argument('--max-file',type=int,default=32768)
    v=sub.add_parser('verify'); v.add_argument('--root',required=True); v.add_argument('--out',required=True)
    p=sub.add_parser('plan'); p.add_argument('--jobs',required=True); p.add_argument('--total-mib',type=int,required=True); p.add_argument('--reserve-mib',type=int,required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=='build':
            root=Path(args.root).resolve(strict=True); out=Path(args.out).resolve()
            if out.is_relative_to(root): raise RCMError('Output must be outside context source root')
            bundle,manifest=build(root,load(args.files),args.budget,args.max_file)
            out.mkdir(parents=True,exist_ok=False)
            (out/'context.txt').write_bytes(bundle)
            (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
            print(json.dumps(manifest,indent=2))
        elif args.command=='verify':
            out=Path(args.out)
            ok=verify(args.root,(out/'context.txt').read_bytes(),load(out/'manifest.json'))
            print('VERIFIED' if ok else 'VERIFICATION FAILED')
            return 0 if ok else 1
        else:
            print(json.dumps(plan(args.total_mib,args.reserve_mib,load(args.jobs)),indent=2))
        return 0
    except (OSError,ValueError,TypeError) as e:
        print(f'RCM error: {e}',file=sys.stderr)
        return 2

if __name__=='__main__':
    raise SystemExit(main())
