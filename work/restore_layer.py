"""Verify the archive or export a historical file from local Git history."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'outputs/spb-geodata'
INDEX = DATA / 'reports/layer-archive.json'


def retrieve(record):
    name = record['name']
    if not name or Path(name).name != name or name in ('.', '..'):
        raise ValueError(name)
    blob = record['commit'] + ':outputs/spb-geodata/layers/' + name
    data = subprocess.check_output(['git', 'cat-file', 'blob', blob], cwd=ROOT)
    if len(data) != record['bytes'] or hashlib.sha256(data).hexdigest() != record['sha256']:
        raise ValueError('SHA-256 mismatch: ' + name)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument('--check', action='store_true', help='verify every archived blob without writing files')
    cmd.add_argument('--list', action='store_true', help='show available file names')
    cmd.add_argument('filename', nargs='?', help='export one verified file to archive-local/')
    args = parser.parse_args()
    records = json.loads(INDEX.read_bytes())
    if args.list:
        for record in records:
            print(record['name'])
    elif args.check:
        for record in records:
            retrieve(record)
        print(f"Verified {len(records)} archived files.")
    else:
        matches = [r for r in records if r['name'] == args.filename]
        if len(matches) != 1:
            parser.error('Choose an exact filename from --list')
        data = retrieve(matches[0])
        dest = DATA / 'archive-local' / args.filename
        if dest.resolve() != dest.absolute():
            parser.error('Unexpected output path')
        dest.parent.mkdir(exist_ok=True)
        if dest.exists():
            if dest.read_bytes() != data:
                parser.error('Refusing to overwrite an existing file')
        else:
            with dest.open('xb') as stream:
                stream.write(data)
        print(dest)


if __name__ == '__main__':
    main()
