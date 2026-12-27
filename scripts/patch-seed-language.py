#!/usr/bin/env python3
"""Teach the core make-macos-data-seed.py --language/--locale so the seeded Data
volume starts in the chosen language (system-wide and for the seeded account)."""
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    text = path.read_text()
    if '--language' in text:
        print('seed tool already patched')
        return
    anchor = ("    parser.add_argument('--keyboard-type', action='append', default=[], metavar='PRODUCT-VENDOR-COUNTRY=TYPE',\n"
              "                        help='a keyboard whose layout type is known (40 = ANSI); may repeat')\n")
    assert anchor in text, 'keyboard-type anchor missing'
    text = text.replace(anchor, anchor +
                        "    parser.add_argument('--language', default='', help='preferred languages, comma separated')\n"
                        "    parser.add_argument('--locale', default='', help='preferred locale')\n", 1)
    anchor2 = "def build(parser, args, os_mount):\n"
    assert anchor2 in text, 'build anchor missing'
    helper = '''def add_language(mount, languages, locale, user=None):
    """Write the system and user language preferences so the first login uses the chosen language."""
    prefs = {'AppleLanguages': [item for item in languages.split(',') if item]}
    if locale:
        prefs['AppleLocale'] = locale
    targets = [(mount / 'Library/Preferences/.GlobalPreferences.plist', 0, 0)]
    if user:
        library = mount / 'Users' / user / 'Library'
        if library.is_dir():
            prefs_dir = library / 'Preferences'
            if not prefs_dir.is_dir():
                prefs_dir.mkdir()
                os.chown(prefs_dir, 501, 20)
            targets.append((prefs_dir / '.GlobalPreferences.plist', 501, 20))
    for target, uid, gid in targets:
        current = plistlib.loads(target.read_bytes()) if target.is_file() else {}
        current.update(prefs)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(plistlib.dumps(current, fmt=plistlib.FMT_BINARY))
        os.chown(target, uid, gid)
        target.chmod(0o644)


def add_timezone(mount, zone):
    """Point the seeded Data volume's localtime links at the chosen zone."""
    for rel in ('private/etc/localtime', 'private/var/db/timezone/localtime'):
        target = mount / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.exists():
            target.unlink()
        target.symlink_to('/var/db/timezone/zoneinfo/' + zone)
        os.lchown(target, 0, 0)


'''
    text = text.replace(anchor2, helper + anchor2, 1)
    anchor3 = "            if args.keyboard_type:\n                add_keyboard_types(scratch, args.keyboard_type)\n"
    assert anchor3 in text, 'keyboard call anchor missing'
    text = text.replace(anchor3, anchor3 +
                        "            if args.language:\n"
                        "                add_language(scratch, args.language, args.locale, args.user.split(':', 1)[0] if args.user else None)\n"
                        "            if args.language:\n"
                        "                add_timezone(scratch, 'Asia/Shanghai')\n", 1)
    path.write_text(text)
    print('seed tool language support added')


if __name__ == '__main__':
    main()
