#!/usr/bin/env python3
"""Wire the UniXNU decompress protocol driver into the sheng firmware volume.

The sheng Mu-Silicium firmware has no EFI_DECOMPRESS_PROTOCOL provider, but
UniXNURamDiskDxe needs one to decode the packed UNXNFAT1 payload. This script
adds the UniXNUDecompressDxe driver (staged next to this script) to the FVD
list, the APRIORI list and the DSC components so it is dispatched before the
ramdisk driver.
"""
import sys
from pathlib import Path

COMPONENT = 'shengPkg/Drivers/UniXNUDecompressDxe/UniXNUDecompressDxe.inf'
RAMDISK = 'UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.inf'


def insert_before(path, anchor, new_line, marker):
    text = path.read_text(encoding='utf-8')
    if marker in text:
        print(f'{path.name}: already patched')
        return
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.strip() == anchor:
            lines.insert(index, new_line)
            break
    else:
        raise SystemExit(f'{path}: anchor {anchor!r} not found')
    path.write_text(''.join(lines), encoding='utf-8')
    print(f'{path.name}: added {new_line.strip()}')


def insert_apriori(path, new_line, marker):
    text = path.read_text(encoding='utf-8')
    if marker in text:
        print(f'{path.name}: already patched')
        return
    close = text.rstrip().rfind('}')
    if close < 0:
        raise SystemExit(f'{path}: APRIORI block not found')
    head, tail = text[:close], text[close:]
    if not head.endswith('\n'):
        head += '\n'
    path.write_text(head + new_line + tail, encoding='utf-8')
    print(f'{path.name}: added {new_line.strip()}')


def main():
    pkg = Path(sys.argv[1]).resolve()
    driver = pkg / 'Drivers' / 'UniXNUDecompressDxe' / 'UniXNUDecompressDxe.inf'
    if not driver.is_file():
        raise SystemExit(f'driver inf missing: {driver}')
    insert_before(pkg / 'Include' / 'DXE.inc', 'INF ' + RAMDISK,
                  '  INF ' + COMPONENT + '\n', 'UniXNUDecompressDxe')
    insert_apriori(pkg / 'Include' / 'APRIORI.inc',
                   '  INF ' + COMPONENT + '\n', 'UniXNUDecompressDxe')
    insert_before(pkg / 'sheng.dsc', RAMDISK,
                  '  ' + COMPONENT + '\n', 'UniXNUDecompressDxe')


if __name__ == '__main__':
    main()
