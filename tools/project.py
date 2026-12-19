"""Project layout and Bedrock pack I/O. Paths are independent of the caller's cwd."""
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'src' / 'templates'
SCRIPTS = ROOT / 'src' / 'scripts'
DIST = ROOT / 'dist'
IMAGES = ROOT / 'docs' / 'images'
CACHE = ROOT / 'build' / 'icons'
VERSIONS = {True: (2, 9, 7), False: (2, 9, 6)}


def release_path(dive):
    version = '.'.join(map(str, VERSIONS[dive]))
    prefix = 'Realship-Joint' if dive else 'Realship-Joint-Surface'
    return DIST / f'{prefix}-v{version}.mcaddon'


def archive(files):
    """Stable order and timestamps for both layers of the mcaddon."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as out:
        for name, data in sorted(files.items()):
            out.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def decode(name, data):
    return json.loads(data) if name.endswith('.json') else data


def templates(family):
    """Read only supported source assets. The two editions never share mutable state."""
    result = {}
    for kind in ('BP', 'RP'):
        base = TEMPLATES / f'{family}_{kind}'
        files = {}
        for path in sorted(base.rglob('*')):
            rel = path.relative_to(base)
            if any(part.startswith('.') for part in rel.parts):
                continue
            if path.is_file() and path.suffix in {'.json', '.png', '.lang', '.ogg'}:
                files[rel.as_posix()] = decode(path.name, path.read_bytes())
        if 'manifest.json' not in files:
            raise FileNotFoundError(base / 'manifest.json')
        result[kind] = files
    return result


def surface_variant(bp):
    """Keep 1.21.110 worlds on the original surface-only submarine controller."""
    data = bp['entities/kuroshio.json']
    data['format_version'] = '1.21.80'
    entity = data['minecraft:entity']
    components = entity['components']
    components.update(entity.pop('component_groups')['realship:afloat'])
    entity.pop('events')
    for key in ('on_rider_enter_event', 'on_rider_exit_event'):
        del components['minecraft:rideable'][key]
    components['minecraft:underwater_movement']['value'] = round(1.03 * .425, 5)
    components['minecraft:movement']['value'] = round(.04 * .425, 5)


def read_addon(path):
    result = {}
    with zipfile.ZipFile(path) as addon:
        for kind in ('BP', 'RP'):
            with zipfile.ZipFile(io.BytesIO(addon.read(f'Joint_{kind}.mcpack'))) as pack:
                result[kind] = {name: decode(name, pack.read(name)) for name in pack.namelist()}
    return result


def extract(name):
    return read_addon(DIST / f'Realship-{name}.mcaddon')
