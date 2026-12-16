#!/usr/bin/env python3
"""Export quality-approved stored prices as a small, read-only Pages site.

Only price observations are exported. Database diagnostics, host details,
metrics, quarantined rows, and all credentials remain private to the runner.
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select

from kisanmandi.config import Settings
from kisanmandi.storage.db import (
    MandiPrice,
    get_engine,
    init_db,
    make_session_factory,
    session_scope,
)

TEMPLATE_PATH = Path(__file__).with_name("public_template.html")
PWA_ASSETS_DIR = Path(__file__).with_name("pwa")


def export_site(
    database_url: str, output_dir: Path, *, generated_at: datetime | None = None
) -> dict:
    engine = get_engine(database_url)
    init_db(engine)
    factory = make_session_factory(engine)
    with session_scope(factory) as session:
        rows = list(
            session.scalars(
                select(MandiPrice)
                .where(MandiPrice.state == "Karnataka")
                .order_by(MandiPrice.arrival_date.desc(), MandiPrice.id.desc())
            )
        )

    # These public records contain only reported market-price fields. No IDs,
    # ingest logs, quarantined details, environment values, or host metadata.
    records = []
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        identity = (
            row.state,
            row.district,
            row.market,
            row.commodity,
            row.variety,
            row.grade,
            row.arrival_date.isoformat(),
        )
        if identity in seen:
            continue
        seen.add(identity)
        records.append(
            {
                "state": row.state,
                "district": row.district,
                "market": row.market,
                "commodity": row.commodity,
                "variety": row.variety,
                "grade": row.grade,
                "arrival_date": row.arrival_date.isoformat(),
                "min_price": str(row.min_price) if row.min_price is not None else None,
                "max_price": str(row.max_price) if row.max_price is not None else None,
                "modal_price": str(row.modal_price) if row.modal_price is not None else None,
            }
        )

    if not records:
        raise RuntimeError("Refusing to publish an empty price snapshot.")
    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(f"Static site template is missing: {TEMPLATE_PATH}")
    if not PWA_ASSETS_DIR.is_dir():
        raise FileNotFoundError(f"PWA assets are missing: {PWA_ASSETS_DIR}")

    output_dir.mkdir(parents=True, exist_ok=True)
    generated_at = generated_at or datetime.now(timezone.utc)
    payload = {
        "source": "Agmarknet via data.gov.in",
        "generated_at": generated_at.astimezone(timezone.utc).isoformat(),
        "state_scope": "Karnataka",
        "records": records,
    }
    (output_dir / "prices.json").write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    (output_dir / "index.html").write_text(
        TEMPLATE_PATH.read_text(encoding="utf-8"), encoding="utf-8"
    )
    shutil.copytree(PWA_ASSETS_DIR, output_dir, dirs_exist_ok=True)
    return {"records": len(records), "generated_at": payload["generated_at"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("public"))
    parser.add_argument("--database-url", default=Settings().database_url)
    args = parser.parse_args()
    result = export_site(args.database_url, args.output_dir)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
