from __future__ import annotations

import argparse
import hashlib
import shutil
import urllib.error
import urllib.request
import zipfile

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "frontend" / "public" / "fonts" / "harmonyos-sans"
SRC_CACHE = ROOT / "temps" / "fonts-src"
ARCHIVE_CACHE = ROOT / "temps" / "cache" / "harmonyos-sans-v2.zip"
SOURCE = "https://developer.huawei.com/images/download/next/HarmonyOS-Sans-v2.zip"
WEIGHTS = ("Regular", "Semibold", "Bold")
CHECK_TABLES = ("cmap", "name", "OS/2", "maxp", "hhea", "post")
MIN_WOFF2_BYTES = 1_000_000
MIN_ARCHIVE_BYTES = 40_000_000
WOFF2_QUALITY = 9


def woff2_files() -> list[Path]:
    return [TARGET / f"HarmonyOS_SansSC_{weight}.woff2" for weight in WEIGHTS]


def fonts_ready() -> bool:
    return all(path.exists() and path.stat().st_size >= MIN_WOFF2_BYTES for path in woff2_files())


def download_archive() -> Path:
    ARCHIVE_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if ARCHIVE_CACHE.exists() and ARCHIVE_CACHE.stat().st_size >= MIN_ARCHIVE_BYTES:
        print(f"复用已下载的发行包：{ARCHIVE_CACHE}")
        return ARCHIVE_CACHE
    print(f"下载 HarmonyOS Sans（约 59MB）：{SOURCE}")
    with (
        urllib.request.urlopen(SOURCE, timeout=180) as response,
        ARCHIVE_CACHE.open("wb") as handle,
    ):
        shutil.copyfileobj(response, handle)
    if ARCHIVE_CACHE.stat().st_size < MIN_ARCHIVE_BYTES:
        raise OSError(f"发行包体积异常：{ARCHIVE_CACHE.stat().st_size} 字节")
    return ARCHIVE_CACHE


def extract_sources(archive: Path) -> list[Path]:
    SRC_CACHE.mkdir(parents=True, exist_ok=True)
    wanted = {
        f"HarmonyOS_SansSC_{weight}.ttf": SRC_CACHE / f"HarmonyOS_SansSC_{weight}.ttf"
        for weight in WEIGHTS
    }
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.namelist():
            name = member.rsplit("/", 1)[-1]
            if name not in wanted:
                continue
            with bundle.open(member) as source, wanted[name].open("wb") as sink:
                shutil.copyfileobj(source, sink)
    missing = [path.name for path in wanted.values() if not path.exists()]
    if missing:
        raise OSError(f"发行包内缺少字体文件：{'、'.join(missing)}")
    return list(wanted.values())


def outline_digest(font) -> str:
    digest = hashlib.sha256()
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        digest.update(name.encode("utf-8"))
        digest.update(str(glyph.numberOfContours).encode("ascii"))
        if glyph.numberOfContours == 0:
            continue
        coordinates, end_points, _ = glyph.getCoordinates(glyf)
        digest.update(_coordinate_bytes(coordinates))
        digest.update(b",".join(str(value).encode("ascii") for value in end_points))
    return digest.hexdigest()


def _coordinate_bytes(coordinates) -> bytes:
    for attr in ("array", "_a"):
        raw = getattr(coordinates, attr, None)
        if raw is not None:
            return raw.tobytes()
    return str(list(coordinates)).encode("utf-8")


def compare_tables(ttf: Path, woff2: Path) -> list[str]:
    from fontTools.ttLib import TTFont

    original = TTFont(str(ttf))
    converted = TTFont(str(woff2))
    try:
        if original.getGlyphOrder() != converted.getGlyphOrder():
            return ["glyph order"]
        problems = [
            f"table {tag}"
            for tag in CHECK_TABLES
            if original.getTableData(tag) != converted.getTableData(tag)
        ]
        if original["hmtx"].metrics != converted["hmtx"].metrics:
            problems.append("hmtx")
        if outline_digest(original) != outline_digest(converted):
            problems.append("glyf outlines")
        return problems
    finally:
        original.close()
        converted.close()


def convert(ttf: Path) -> Path:
    import brotli

    from fontTools.ttLib import TTFont

    staged = SRC_CACHE / f"{ttf.stem}.woff2"
    original_compress = brotli.compress

    def compress(data, *args, **kwargs):
        kwargs.setdefault("quality", WOFF2_QUALITY)
        return original_compress(data, *args, **kwargs)

    brotli.compress = compress
    try:
        font = TTFont(str(ttf))
        try:
            font.flavor = "woff2"
            font.save(str(staged))
        finally:
            font.close()
    finally:
        brotli.compress = original_compress
    problems = compare_tables(ttf, staged)
    if problems:
        staged.unlink(missing_ok=True)
        raise ValueError(f"转码校验失败：{ttf.stem} 表不一致 {problems}")
    if staged.stat().st_size < MIN_WOFF2_BYTES:
        raise OSError(f"转码产物体积异常：{staged.name} {staged.stat().st_size} 字节")
    dst = TARGET / staged.name
    shutil.move(str(staged), str(dst))
    return dst


def manual_hint() -> str:
    return (
        f"手工方式：下载 {SOURCE}，解压后把 HarmonyOS Sans/HarmonyOS_SansSC/ 下的三档 TTF 放进 {SRC_CACHE}，"
        "再执行 python -m utils.fetch_fonts --force（需要 fonttools[woff]）。"
        "已入库的 woff2 保持原样，构建不因此中断。"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="取用 HarmonyOS Sans 官方原包并生成入库 woff2")
    parser.add_argument("--force", action="store_true", help="woff2 已就位时也重新取用与转码")
    parser.add_argument(
        "--soft", action="store_true", help="只校验不下载：缺字体时打印提示并以 0 退出"
    )
    args = parser.parse_args(argv)

    if fonts_ready() and not args.force:
        print("字体已就位，跳过：" + "、".join(path.name for path in woff2_files()))
        return 0

    if args.soft:
        missing = [path.name for path in woff2_files() if not path.exists()]
        print(f"WARN 字体未就位（缺 {'、'.join(missing)}），--soft 模式不下载")
        print(manual_hint())
        return 0

    try:
        archive = download_archive()
        sources = extract_sources(archive)
        for ttf in sources:
            target = convert(ttf)
            print(f"已生成 {target.name}（{target.stat().st_size} 字节）")
        if not fonts_ready():
            raise OSError("转码后字体仍不完整")
        return 0
    except ImportError as exc:
        print(f"WARN 缺少转码依赖：{exc}")
        print(manual_hint())
        return 0
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"WARN 取用字体失败：{exc}")
        print(manual_hint())
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
