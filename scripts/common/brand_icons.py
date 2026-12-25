#!/usr/bin/env python3
"""Verify, search, render, and validate MingDao core product capability icons."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Iterable


SKILL_ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = SKILL_ROOT / "assets" / "common" / "icons" / "brand-capabilities"
MANIFEST_PATH = ASSET_DIR / "manifest.json"
SOURCE_PATH = ASSET_DIR / "SOURCE.json"

MINGO_WORDMARK_ID = "mingo-wordmark"
MINGO_FLAMINGO_ID = "mingo-flamingo-1x1"
MINGO_WORDMARK_RATIO = 997.69 / 387.98  # ~2.5715
MINGO_FLAMINGO_SIZE = (1600, 1600)

TEXT_EXTENSIONS = {
    ".css",
    ".html",
    ".htm",
    ".js",
    ".jsx",
    ".json",
    ".md",
    ".mjs",
    ".py",
    ".ts",
    ".tsx",
}

TAG_WITH_BRAND_ICON_RE = re.compile(
    r"""<[a-zA-Z0-9:_-]+\b[^>]*\bdata-brand-icon\s*=\s*["']([^"']+)["'][^>]*>""",
    re.IGNORECASE | re.DOTALL,
)
DARK_BG_RE = re.compile(
    r"""background(?:-color)?\s*:\s*[^;"']*(?:#1677ff|#082c5e|#000000|#000\b|\bblack\b)""",
    re.IGNORECASE,
)
WIDTH_ATTR_RE = re.compile(r"""\bwidth\s*=\s*["']?([0-9]+(?:\.[0-9]+)?)(?:px)?["']?""", re.IGNORECASE)
HEIGHT_ATTR_RE = re.compile(r"""\bheight\s*=\s*["']?([0-9]+(?:\.[0-9]+)?)(?:px)?["']?""", re.IGNORECASE)
STYLE_ATTR_RE = re.compile(r"""\bstyle\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
STYLE_WIDTH_RE = re.compile(r"""(?:^|;)\s*width\s*:\s*([0-9]+(?:\.[0-9]+)?)px""", re.IGNORECASE)
STYLE_HEIGHT_RE = re.compile(r"""(?:^|;)\s*height\s*:\s*([0-9]+(?:\.[0-9]+)?)px""", re.IGNORECASE)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest() -> dict:
    if not MANIFEST_PATH.is_file():
        raise RuntimeError(f"Missing manifest file: {MANIFEST_PATH}")
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def build_lookup(manifest: dict) -> tuple[dict[str, dict], set[str]]:
    """Return mapping of icon/variant ID -> descriptor and full allowlist set."""
    lookup: dict[str, dict] = {}
    for item in manifest.get("icons", []):
        icon_id = item["id"]
        if icon_id == MINGO_WORDMARK_ID:
            lookup[icon_id] = {
                "id": icon_id,
                "name_zh": item["name_zh"],
                "name_en": item["name_en"],
                "category": item["category"],
                "format": "svg",
                "asset_path": ASSET_DIR / "svg" / "mingo-wordmark.svg",
                "colored": True,
                "light_bg_only": True,
                "keywords": item.get("keywords", []),
                "scenarios_zh": item.get("scenarios_zh", ""),
            }
            for variant in item.get("variants", []):
                vid = variant["id"]
                if vid == MINGO_FLAMINGO_ID:
                    lookup[vid] = {
                        "id": vid,
                        "name_zh": "Mingo 高清静态火烈鸟 (1:1 PNG)",
                        "name_en": "Mingo High-Res Flamingo PNG (1:1)",
                        "category": item["category"],
                        "format": "png",
                        "asset_path": ASSET_DIR / variant["path"],
                        "colored": True,
                        "light_bg_only": False,
                        "keywords": item.get("keywords", []) + ["flamingo", "火烈鸟", "png", "1x1"],
                        "scenarios_zh": "能力墙、小尺寸配图与伙伴物料用 1:1 透明底高清火烈鸟",
                    }
        else:
            lookup[icon_id] = {
                "id": icon_id,
                "name_zh": item["name_zh"],
                "name_en": item["name_en"],
                "category": item["category"],
                "format": "svg",
                "asset_path": ASSET_DIR / item["path"],
                "colored": bool(item.get("colored")),
                "light_bg_only": False,
                "keywords": item.get("keywords", []),
                "scenarios_zh": item.get("scenarios_zh", ""),
            }
    return lookup, set(lookup.keys())


def verify_assets() -> list[str]:
    errors: list[str] = []
    try:
        source = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read {SOURCE_PATH}: {exc}"]

    files_map = source.get("files", {})
    if not files_map:
        errors.append(f"SOURCE.json files map is empty: {SOURCE_PATH}")

    for rel_path, expected_digest in files_map.items():
        path = ASSET_DIR / rel_path
        if not path.is_file():
            errors.append(f"Missing asset: {path}")
            continue
        actual_digest = sha256_file(path)
        if actual_digest != expected_digest:
            errors.append(
                f"Checksum mismatch: {path} (expected {expected_digest}, got {actual_digest})"
            )

    try:
        manifest = load_manifest()
    except (OSError, json.JSONDecodeError, RuntimeError) as exc:
        errors.append(str(exc))
        return errors

    icons = manifest.get("icons", [])
    if len(icons) != 44:
        errors.append(f"Expected 44 icons in manifest.json, got {len(icons)}")

    mono_count = 0
    for item in icons:
        svg_path = ASSET_DIR / item["path"]
        if not svg_path.is_file():
            errors.append(f"Missing SVG for {item['id']}: {svg_path}")
            continue
        svg_text = svg_path.read_text(encoding="utf-8")
        if "viewBox=" not in svg_text:
            errors.append(f"Missing viewBox in {svg_path}")
        if item["id"] == MINGO_WORDMARK_ID:
            if 'viewBox="0 0 997.69 387.98"' not in svg_text:
                errors.append(f"Unexpected viewBox in {svg_path}")
        else:
            mono_count += 1
            if "currentColor" not in svg_text:
                errors.append(f"Monochrome SVG missing currentColor: {svg_path}")

    if mono_count != 43:
        errors.append(f"Expected 43 monochrome SVGs, got {mono_count}")

    flamingo_path = ASSET_DIR / "png" / "mingo-flamingo-1x1.png"
    if not flamingo_path.is_file():
        errors.append(f"Missing Mingo flamingo PNG: {flamingo_path}")
    else:
        try:
            from PIL import Image

            with Image.open(flamingo_path) as im:
                if im.size != MINGO_FLAMINGO_SIZE:
                    errors.append(
                        f"Expected flamingo PNG size {MINGO_FLAMINGO_SIZE}, got {im.size}"
                    )
        except ImportError:
            pass
        except OSError as exc:
            errors.append(f"Cannot inspect flamingo PNG {flamingo_path}: {exc}")

    return errors


def search_icons(query: str, lookup: dict[str, dict], category: str | None, limit: int) -> list[tuple[float, dict]]:
    q = query.strip().lower()
    tokens = [t for t in re.split(r"[\s_\-/]+", q) if t]
    scored: list[tuple[float, dict]] = []

    for item in lookup.values():
        if category and item["category"] != category:
            continue
        hay_fields = [
            item["id"].lower(),
            item["name_zh"].lower(),
            item["name_en"].lower(),
            item["scenarios_zh"].lower(),
            *[k.lower() for k in item.get("keywords", [])],
        ]
        score = 0.0
        if item["id"].lower() == q or item["name_zh"].lower() == q or item["name_en"].lower() == q:
            score = 10.0
        elif q in item["id"].lower() or q in item["name_zh"].lower() or q in item["name_en"].lower():
            score = 6.0
        elif any(q in f for f in hay_fields):
            score = 4.0
        else:
            joined = " ".join(hay_fields)
            hits = sum(1 for tok in tokens if tok in joined)
            if hits > 0:
                score = 2.0 * (hits / max(1, len(tokens)))
        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return scored[:limit]


def parse_color(value: str) -> tuple[str, tuple[int, int, int, int]]:
    normalized = value.strip().lstrip("#")
    if len(normalized) not in {6, 8} or not re.fullmatch(r"[0-9a-fA-F]+", normalized):
        raise ValueError("Color must be #RRGGBB or #RRGGBBAA")
    if len(normalized) == 6:
        hex_rgb = "#" + normalized.upper()
        rgba = tuple(int(normalized[i : i + 2], 16) for i in (0, 2, 4)) + (255,)
    else:
        hex_rgb = "#" + normalized[:6].upper()
        rgba = tuple(int(normalized[i : i + 2], 16) for i in (0, 2, 4, 6))
    return hex_rgb, rgba


def render_icon(args: argparse.Namespace, lookup: dict[str, dict]) -> Path:
    try:
        from PIL import Image, PngImagePlugin
    except ImportError as exc:
        raise RuntimeError(
            "Rendering requires Pillow. Install it with: python3 -m pip install Pillow"
        ) from exc

    icon_id = args.id.strip()
    if icon_id not in lookup:
        raise RuntimeError(
            f"Unknown brand capability icon: {icon_id!r}. "
            f"Run `python3 scripts/common/brand_icons.py search {icon_id}` first."
        )
    if args.size < 16:
        raise RuntimeError("--size must be at least 16")
    if args.padding < 0 or args.padding * 2 >= args.size:
        raise RuntimeError("--padding must leave a positive glyph area")

    spec = lookup[icon_id]
    revision = json.loads(SOURCE_PATH.read_text(encoding="utf-8")).get("revision", "unknown")
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Brand-Capability-Icon-Id", icon_id)
    metadata.add_text("Brand-Capability-Icon-Revision", revision)

    # Full-color Mingo variants must never be recolored
    if spec["colored"]:
        if args.color is not None:
            raise RuntimeError(
                f"{icon_id!r} is a fixed-color brand asset; do not pass --color."
            )
        if icon_id == MINGO_FLAMINGO_ID:
            with Image.open(spec["asset_path"]) as src_im:
                src_rgba = src_im.convert("RGBA")
                target_area = args.size - args.padding * 2
                src_rgba.thumbnail((target_area, target_area), Image.Resampling.LANCZOS)
                canvas = Image.new("RGBA", (args.size, args.size), (0, 0, 0, 0))
                ox = round((args.size - src_rgba.width) / 2)
                oy = round((args.size - src_rgba.height) / 2)
                canvas.paste(src_rgba, (ox, oy), src_rgba)
            metadata.add_text("Brand-Capability-Icon-Color", "original")
            metadata.add_text("Brand-Capability-Icon-Format", "png")
            out_path = output_dir / f"brand-icon__{icon_id}__s{args.size}.png"
            canvas.save(out_path, pnginfo=metadata, optimize=True)
            return out_path

        rsvg = shutil.which("rsvg-convert")
        if not rsvg:
            raise RuntimeError("Rendering SVG requires `rsvg-convert` on PATH.")
        target_w = args.size
        target_h = max(1, round(target_w / MINGO_WORDMARK_RATIO))
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_png:
            tmp_png_path = Path(tmp_png.name)
        try:
            subprocess.run(
                [rsvg, "-w", str(target_w), "-h", str(target_h), "-o", str(tmp_png_path), str(spec["asset_path"])],
                check=True,
                timeout=30,
                capture_output=True,
            )
            with Image.open(tmp_png_path) as rendered:
                img = rendered.convert("RGBA")
            metadata.add_text("Brand-Capability-Icon-Color", "original")
            metadata.add_text("Brand-Capability-Icon-Format", "svg")
            out_path = output_dir / f"brand-icon__{icon_id}__w{target_w}.png"
            img.save(out_path, pnginfo=metadata, optimize=True)
            return out_path
        finally:
            tmp_png_path.unlink(missing_ok=True)

    # Monochrome SVG icon
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        raise RuntimeError("Rendering SVG requires `rsvg-convert` on PATH.")
    raw_color = args.color if args.color is not None else "#082C5E"
    hex_rgb, _rgba = parse_color(raw_color)
    color_token = hex_rgb.lstrip("#")
    svg_text = spec["asset_path"].read_text(encoding="utf-8").replace("currentColor", hex_rgb)
    glyph_size = args.size - args.padding * 2

    with tempfile.NamedTemporaryFile(mode="w", suffix=".svg", encoding="utf-8", delete=False) as tmp_svg, tempfile.NamedTemporaryFile(
        suffix=".png", delete=False
    ) as tmp_png:
        tmp_svg.write(svg_text)
        tmp_svg_path = Path(tmp_svg.name)
        tmp_png_path = Path(tmp_png.name)

    try:
        subprocess.run(
            [rsvg, "-w", str(glyph_size), "-h", str(glyph_size), "-o", str(tmp_png_path), str(tmp_svg_path)],
            check=True,
            timeout=30,
            capture_output=True,
        )
        with Image.open(tmp_png_path) as rendered:
            rgba_im = rendered.convert("RGBA")
        ink = rgba_im.getchannel("A").getbbox()
        canvas = Image.new("RGBA", (args.size, args.size), (0, 0, 0, 0))
        if ink is None:
            raise RuntimeError(f"Rendered empty ink for {icon_id!r}")
        cropped = rgba_im.crop(ink)
        ox = round((args.size - cropped.width) / 2)
        oy = round((args.size - cropped.height) / 2)
        canvas.paste(cropped, (ox, oy), cropped)
        metadata.add_text("Brand-Capability-Icon-Color", hex_rgb)
        metadata.add_text("Brand-Capability-Icon-Format", "svg")
        metadata.add_text("Brand-Capability-Icon-Ink-Box", f"{ox},{oy},{ox + cropped.width},{oy + cropped.height}")
        out_path = output_dir / f"brand-icon__{icon_id}__s{args.size}-c{color_token}.png"
        canvas.save(out_path, pnginfo=metadata, optimize=True)
        return out_path
    finally:
        tmp_svg_path.unlink(missing_ok=True)
        tmp_png_path.unlink(missing_ok=True)


def iter_targets(paths: Iterable[str]) -> Iterable[Path]:
    for raw_path in paths:
        path = Path(raw_path).expanduser().resolve()
        if not path.exists():
            yield path
        elif path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and (
                    child.suffix.lower() in TEXT_EXTENSIONS
                    or child.suffix.lower() in {".png", ".pptx"}
                ):
                    yield child
        else:
            yield path


def _extract_dimension_pair(tag: str) -> tuple[float | None, float | None]:
    w_match = WIDTH_ATTR_RE.search(tag)
    h_match = HEIGHT_ATTR_RE.search(tag)
    w = float(w_match.group(1)) if w_match else None
    h = float(h_match.group(1)) if h_match else None
    style_match = STYLE_ATTR_RE.search(tag)
    if style_match:
        style_text = style_match.group(1)
        sw = STYLE_WIDTH_RE.search(style_text)
        sh = STYLE_HEIGHT_RE.search(style_text)
        if sw:
            w = float(sw.group(1))
        if sh:
            h = float(sh.group(1))
    return w, h


def validate_text(path: Path, allowlist: set[str]) -> tuple[list[str], int]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return ([f"{path}: cannot read text ({exc})"], 0)

    errors: list[str] = []
    seen_ids: set[str] = set()
    for match in TAG_WITH_BRAND_ICON_RE.finditer(text):
        tag = match.group(0)
        icon_id = match.group(1).strip().lower()
        seen_ids.add(icon_id)
        if icon_id not in allowlist:
            errors.append(f"{path}: unknown brand capability icon {icon_id!r}")
            continue
        if icon_id == MINGO_WORDMARK_ID:
            w, h = _extract_dimension_pair(tag)
            if w and h and h > 0:
                ratio = w / h
                if not (MINGO_WORDMARK_RATIO * 0.85 <= ratio <= MINGO_WORDMARK_RATIO * 1.15):
                    errors.append(
                        f"{path}: mingo-wordmark aspect ratio {ratio:.2f} out of range "
                        f"(expected ~{MINGO_WORDMARK_RATIO:.2f} ±15%)"
                    )
            if DARK_BG_RE.search(tag):
                errors.append(f"{path}: mingo-wordmark must only be placed on light backgrounds")
    return errors, len(seen_ids)


def validate_png(path: Path, allowlist: set[str], require_metadata: bool) -> tuple[list[str], int]:
    try:
        from PIL import Image
    except ImportError as exc:
        return ([f"{path}: PNG validation requires Pillow ({exc})"], 0)

    try:
        with Image.open(path) as image:
            icon_id = image.info.get("Brand-Capability-Icon-Id")
    except OSError as exc:
        return ([f"{path}: cannot read PNG ({exc})"], 0)

    if not icon_id:
        if require_metadata:
            return ([f"{path}: missing Brand-Capability-Icon-Id provenance metadata"], 0)
        return ([], 0)
    if icon_id not in allowlist:
        return ([f"{path}: unknown brand capability icon metadata id {icon_id!r}"], 1)
    return ([], 1)


def validate_pptx(path: Path, allowlist: set[str]) -> tuple[list[str], int]:
    errors: list[str] = []
    icon_count = 0
    try:
        with zipfile.ZipFile(path) as archive:
            for member in archive.namelist():
                if not member.startswith("ppt/media/") or not member.lower().endswith(".png"):
                    continue
                try:
                    from PIL import Image

                    with Image.open(io.BytesIO(archive.read(member))) as image:
                        icon_id = image.info.get("Brand-Capability-Icon-Id")
                except (ImportError, OSError) as exc:
                    errors.append(f"{path}:{member}: cannot inspect PNG ({exc})")
                    continue
                if not icon_id:
                    continue
                icon_count += 1
                if icon_id not in allowlist:
                    errors.append(f"{path}:{member}: unknown brand capability icon {icon_id!r}")
    except (OSError, zipfile.BadZipFile) as exc:
        errors.append(f"{path}: cannot read PPTX ({exc})")
    return errors, icon_count


def validate_targets(
    raw_paths: Iterable[str], allowlist: set[str], require_icons: bool
) -> tuple[list[str], int]:
    errors = verify_assets()
    icon_count = 0
    seen: set[Path] = set()
    for path in iter_targets(raw_paths):
        if path in seen:
            continue
        seen.add(path)
        if not path.exists():
            errors.append(f"Missing validation target: {path}")
            continue
        suffix = path.suffix.lower()
        if suffix in TEXT_EXTENSIONS:
            target_errors, count = validate_text(path, allowlist)
        elif suffix == ".pptx":
            target_errors, count = validate_pptx(path, allowlist)
        elif suffix == ".png":
            target_errors, count = validate_png(
                path, allowlist, require_metadata=path.name.startswith("brand-icon__")
            )
        else:
            errors.append(f"Unsupported validation target: {path}")
            continue
        errors.extend(target_errors)
        icon_count += count

    if require_icons and icon_count == 0:
        errors.append(
            "No verifiable brand capability icon references or rendered PNG metadata found"
        )
    return errors, icon_count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Verify, search, render, and validate MingDao core product capability icons."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "verify-assets", help="Verify bundled capability icons against SOURCE.json."
    )

    search_parser = subparsers.add_parser(
        "search", help="Search the 44 official core product capability icons."
    )
    search_parser.add_argument("query", nargs="+", help="Chinese/English keyword or ID.")
    search_parser.add_argument("--category", default=None, help="Filter by category id.")
    search_parser.add_argument("--limit", type=int, default=20)

    render_parser = subparsers.add_parser(
        "render", help="Render one official capability icon to a provenance-tagged PNG."
    )
    render_parser.add_argument("id", help="Canonical capability icon ID (or mingo-flamingo-1x1).")
    render_parser.add_argument("--output-dir", required=True)
    render_parser.add_argument("--size", type=int, default=256)
    render_parser.add_argument("--padding", type=int, default=24)
    render_parser.add_argument(
        "--color",
        default=None,
        help="Hex color for monochrome SVGs (default #082C5E). Forbidden for Mingo fixed-color assets.",
    )

    validate_parser = subparsers.add_parser(
        "validate", help="Validate data-brand-icon references and rendered PNG/PPTX metadata."
    )
    validate_parser.add_argument("paths", nargs="+", help="Files or directories.")
    validate_parser.add_argument(
        "--require-icons",
        action="store_true",
        help="Fail unless at least one verifiable brand capability icon is present.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "verify-assets":
            errors = verify_assets()
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
            print("OK: 44 official MingDao core capability icons (45 files) match SOURCE.json")
            return 0

        manifest = load_manifest()
        lookup, allowlist = build_lookup(manifest)

        if args.command == "search":
            if args.limit < 1:
                parser.error("--limit must be positive")
            results = search_icons(" ".join(args.query), lookup, args.category, args.limit)
            for score, item in results:
                print(
                    f"{item['id']}\t{item['name_zh']}\t{item['name_en']}\t"
                    f"{item['category']}\t{item['format']}\t{score:.1f}"
                )
            return 0

        if args.command == "render":
            errors = verify_assets()
            if errors:
                raise RuntimeError("; ".join(errors))
            out_path = render_icon(args, lookup)
            print(out_path)
            return 0

        if args.command == "validate":
            errors, icon_count = validate_targets(
                args.paths, allowlist, require_icons=args.require_icons
            )
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
            print(f"OK: validated {icon_count} brand capability icon reference(s)")
            return 0
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
