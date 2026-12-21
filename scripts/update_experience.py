#!/usr/bin/env python3
"""Automatically updates developer experience duration (since 02/2022) across profile files."""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

START_YEAR = 2022
START_MONTH = 2  # 02/2022
REPO_ROOT = Path(__file__).resolve().parent.parent


def current_brt_date() -> tuple[int, int]:
    override = os.environ.get("EXPERIENCE_REFERENCE_YM", "").strip()
    if override:
        year_s, month_s = override.split("-", 1)
        return int(year_s), int(month_s)
    brt = timezone(timedelta(hours=-3))
    now = datetime.now(brt)
    return now.year, now.month


def compute_duration(year: int, month: int) -> tuple[int, int]:
    total_months = max(0, (year - START_YEAR) * 12 + (month - START_MONTH))
    return divmod(total_months, 12)


def format_pt(years: int, months: int) -> str:
    y_label = f"{years} ano" if years == 1 else f"{years} anos"
    if months == 0:
        return y_label
    m_label = "1 mês" if months == 1 else f"{months} meses"
    return f"{y_label} e {m_label}"


def format_en(years: int, months: int) -> str:
    y_label = f"{years} year" if years == 1 else f"{years} years"
    if months == 0:
        return y_label
    m_label = "1 month" if months == 1 else f"{months} months"
    return f"{y_label} and {m_label}"


def format_svg_short(years: int, months: int) -> str:
    if months == 0:
        return f"{years} Year" if years == 1 else f"{years} Years"
    return f"{years} yrs {months} mos"


def format_badge_url(years: int, months: int) -> str:
    if months == 0:
        pt_compact = f"{years}_ano" if years == 1 else f"{years}_anos"
    else:
        m_word = "1_m%C3%AAs" if months == 1 else f"{months}_meses"
        y_word = f"{years}_ano" if years == 1 else f"{years}_anos"
        pt_compact = f"{y_word}_e_{m_word}"
    return (
        "https://img.shields.io/badge/"
        f"Experi%C3%AAncia_Dev-{pt_compact}_(desde_02%2F2022)-0EA5E9"
        "?style=for-the-badge&logo=clockify&logoColor=white"
    )


def update_markdown_file(path: Path, pt_text: str, en_text: str, badge_url: str) -> bool:
    original = path.read_text(encoding="utf-8")
    updated = re.sub(
        r"<!-- EXP_PT -->.*?<!-- /EXP_PT -->",
        f"<!-- EXP_PT -->{pt_text}<!-- /EXP_PT -->",
        original,
        flags=re.DOTALL,
    )
    updated = re.sub(
        r"<!-- EXP_EN -->.*?<!-- /EXP_EN -->",
        f"<!-- EXP_EN -->{en_text}<!-- /EXP_EN -->",
        updated,
        flags=re.DOTALL,
    )
    updated = re.sub(
        r"<!-- EXP_BADGE -->.*?<!-- /EXP_BADGE -->",
        (
            "<!-- EXP_BADGE -->"
            f"![Experiência como Desenvolvedor: {pt_text} (desde 02/2022)]({badge_url})"
            "<!-- /EXP_BADGE -->"
        ),
        updated,
        flags=re.DOTALL,
    )
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def update_banner_svg(path: Path, svg_short: str) -> bool:
    original = path.read_text(encoding="utf-8")
    updated = re.sub(
        r'(<text[^>]*id="exp-headline"[^>]*>).*?(</text>)',
        rf"\g<1>{svg_short}\g<2>",
        original,
        flags=re.DOTALL,
    )
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> None:
    year, month = current_brt_date()
    years, months = compute_duration(year, month)
    pt_text = format_pt(years, months)
    en_text = format_en(years, months)
    svg_short = format_svg_short(years, months)
    badge_url = format_badge_url(years, months)

    changed: list[str] = []
    for rel in ("README.md", "docs/CURRICULO_PT.md", "docs/RESUME_EN.md"):
        target = REPO_ROOT / rel
        if target.exists() and update_markdown_file(target, pt_text, en_text, badge_url):
            changed.append(rel)

    banner = REPO_ROOT / "assets/banner.svg"
    if banner.exists() and update_banner_svg(banner, svg_short):
        changed.append("assets/banner.svg")

    print(
        f"ref={year:04d}-{month:02d} | pt='{pt_text}' | en='{en_text}' | "
        f"svg='{svg_short}' | changed={changed}"
    )


if __name__ == "__main__":
    main()
