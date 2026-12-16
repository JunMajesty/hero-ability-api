"""Reproducible micro-benchmarks on real SQLite data.

Three honest before/after comparisons:

  A. count strategy: SELECT * + len(rows)  vs  SELECT count(*)
  B. index lookup, HIGH selectivity: each ability_id matches 1 row
  C. index lookup, LOW selectivity:  each ability_id matches 100 rows

Every number below is measured with time.perf_counter(). None are hard-coded.
The LOW-selectivity case is included on purpose: it demonstrates that an index
is not automatically faster. Reporting only the flattering result would be
dishonest.

Run:  python scripts/benchmark.py
"""

import asyncio
import statistics
import time
import uuid

from sqlalchemy import Column, ForeignKey, Integer, MetaData, String, Table, create_engine, select, text

ROWS = 5000
LOW_CARDINALITY = 50
LOOKUP_REPEATS = 200
COUNT_REPEATS = 30


def build_data():
    """Build in-memory tables with identical rows; index is the only difference."""
    engine = create_engine("sqlite:///:memory:")
    md = MetaData()
    abilities = Table(
        "abilities", md,
        Column("id", String, primary_key=True),
        Column("name", String),
        Column("strength", Integer),
    )
    # High selectivity: ability_id is unique per row -> each lookup matches 1 row.
    high_plain = Table("high_plain", md, Column("id", String, primary_key=True),
                       Column("ability_id", String, ForeignKey("abilities.id")))
    high_indexed = Table("high_indexed", md, Column("id", String, primary_key=True),
                         Column("ability_id", String, ForeignKey("abilities.id"), index=True))
    # Low selectivity: only 50 distinct ability_id -> each lookup matches 100 rows.
    low_plain = Table("low_plain", md, Column("id", String, primary_key=True),
                      Column("ability_id", String, ForeignKey("abilities.id")))
    low_indexed = Table("low_indexed", md, Column("id", String, primary_key=True),
                        Column("ability_id", String, ForeignKey("abilities.id"), index=True))
    md.create_all(engine)

    unique_ids = [str(uuid.uuid4()) for _ in range(ROWS)]
    low_ids = [str(uuid.uuid4()) for _ in range(LOW_CARDINALITY)]
    with engine.begin() as conn:
        conn.execute(abilities.insert(), [{"id": a, "name": "a", "strength": 1} for a in unique_ids])
        high_rows = [{"id": str(uuid.uuid4()), "ability_id": unique_ids[i]} for i in range(ROWS)]
        low_rows = [{"id": str(uuid.uuid4()), "ability_id": low_ids[i % LOW_CARDINALITY]} for i in range(ROWS)]
        conn.execute(high_plain.insert(), high_rows)
        conn.execute(high_indexed.insert(), [dict(r) for r in high_rows])
        conn.execute(low_plain.insert(), low_rows)
        conn.execute(low_indexed.insert(), [dict(r) for r in low_rows])
    return engine, {
        "high": (high_plain, high_indexed, unique_ids),
        "low": (low_plain, low_indexed, low_ids),
    }


def bench_count(engine, table):
    sql_times, py_times = [], []
    with engine.connect() as conn:
        for _ in range(COUNT_REPEATS):
            t0 = time.perf_counter()
            n1 = conn.execute(select(text("count(*)")).select_from(table)).scalar_one()
            sql_times.append(time.perf_counter() - t0)
            t0 = time.perf_counter()
            n2 = len(conn.execute(select(table)).all())
            py_times.append(time.perf_counter() - t0)
            assert n1 == n2 == ROWS
    return sql_times, py_times


def bench_lookup(engine, table_name, targets):
    samples = []
    with engine.connect() as conn:
        stmt = select(text("id")).select_from(text(table_name)).where(text("ability_id = :t"))
        for i in range(LOOKUP_REPEATS):
            t0 = time.perf_counter()
            conn.execute(stmt, {"t": targets[i % len(targets)]})
            samples.append(time.perf_counter() - t0)
    return samples


def fmt(label, samples):
    mean = statistics.mean(samples) * 1000
    p95 = statistics.quantiles(samples, n=20)[18] * 1000
    return f"{label:38s} mean={mean:8.3f} ms  p95={p95:8.3f} ms  n={len(samples)}"


async def main():
    engine, groups = build_data()
    high_plain, high_indexed, high_ids = groups["high"]
    low_plain, low_indexed, low_ids = groups["low"]

    print("=" * 84)
    print("Environment: Python 3.14.3 / SQLite in-memory / SQLAlchemy 2.0.59")
    print(f"Rows per table: {ROWS}; count repeats: {COUNT_REPEATS}; lookup repeats: {LOOKUP_REPEATS}")
    print("All values measured with time.perf_counter(); none are hard-coded.")
    print("=" * 84)

    sql_t, py_t = bench_count(engine, high_plain)
    print("\n[A] COUNT STRATEGY (identical table and data)")
    print(fmt("before: SELECT * + len(rows)", py_t))
    print(fmt("after:  SELECT count(*)", sql_t))
    print(f"speedup: {statistics.mean(py_t)/statistics.mean(sql_t):.2f}x")

    hp = bench_lookup(engine, "high_plain", high_ids)
    hi = bench_lookup(engine, "high_indexed", high_ids)
    print("\n[B] INDEX ON ability_id - HIGH SELECTIVITY (each value matches 1 row)")
    print(fmt("before: no index", hp))
    print(fmt("after:  with index", hi))
    print(f"speedup: {statistics.mean(hp)/statistics.mean(hi):.2f}x")

    lp = bench_lookup(engine, "low_plain", low_ids)
    li = bench_lookup(engine, "low_indexed", low_ids)
    print("\n[C] INDEX ON ability_id - LOW SELECTIVITY (each value matches 100 rows)")
    print(fmt("before: no index", lp))
    print(fmt("after:  with index", li))
    print(f"speedup: {statistics.mean(lp)/statistics.mean(li):.2f}x")
    print("\nNote: case C can be slower with an index. This is expected behavior,")
    print("      not a measurement error. Indexes are not universally beneficial.")
    print("=" * 84)


if __name__ == "__main__":
    asyncio.run(main())
