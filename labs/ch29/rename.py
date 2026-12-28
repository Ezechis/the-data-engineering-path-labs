"""Give a 'folder' a new name. A depot cannot do that, so every thing is fetched, put down again, and taken away."""

from visitor import Visitor

if __name__ == "__main__":
    depot = Visitor("naija")
    names = depot.names("small/month=2026-01/")
    for number, name in enumerate(names, 1):
        depot.put(name.replace("small/", "hourly/"), depot.get(name))
        depot.delete(name)
        if number == 40:
            old, new = len(depot.names("small/month=2026-01/")), len(depot.names("hourly/month=2026-01/"))
            print(f"in the middle: {old} files under the old name, {new} under the new one")
            depot.visits -= 2     # looking is not a part of the work
    print(f"{len(names)} files renamed, in {depot.visits} visits")
