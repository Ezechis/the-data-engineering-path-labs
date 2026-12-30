"""Throw away what nobody needs any more. We keep each month-end, and the last two versions.

A firm would keep the versions of the last weeks, not the last two. Here all of them were made within a minute.

    python clean.py             say what would go
    python clean.py --really    let it go
"""

import sys

from lake import lying_there, month_ends, open_lake, papers

LAST = 2


def main(really: bool) -> None:
    """Work out what is needed, say what is not, and let it go if we really mean it."""
    con = open_lake()
    versions = [version for (version,) in con.execute("SELECT snapshot_id FROM firm.snapshots() ORDER BY 1").fetchall()]
    closed = month_ends(con)
    keep = sorted({*closed.values(), *versions[-LAST:]})
    go = [version for version in versions if version not in keep]
    needed = set().union(*(papers(con, version) for version in keep))
    once = set().union(*(papers(con, version) for version in versions)) - needed
    here = lying_there()
    never = here.keys() - needed - once

    print(f"{len(versions)} versions. We keep {len(keep)}: the month-ends {', '.join(closed)}, and the last {LAST} versions")
    print(f"{len(here)} papers lie there")
    print(f"  {len(needed & here.keys()):>4} are needed by what we keep")
    print(f"  {len(once & here.keys()):>4} are needed only by versions that go")
    print(f"  {len(never):>4} belong to no version")
    if not really:
        print("Nothing has been thrown away. With --really it is.")
        con.close()
        return

    con.execute(f"CALL ducklake_expire_snapshots('firm', versions => {go})")
    print(f"The register has let go of {len(go)} versions, and {len(lying_there())} papers lie there")
    con.execute("CALL ducklake_cleanup_old_files('firm', cleanup_all => true)")
    con.execute("CALL ducklake_delete_orphaned_files('firm', cleanup_all => true)")
    left = lying_there()
    print(f"After the cleaning, {len(left)} papers lie there. Missing among those that we need: {len(needed - left.keys())}")
    con.close()


if __name__ == "__main__":
    main("--really" in sys.argv)
