"""The study's scope - which venues, which years - read from config/scope.toml.

This module is the one place that answers "is NAACL 2026 in scope?" and "which PMLR
volume is ICML 2027?". The collection and analysis scripts import it rather than
carrying their own copy of the year range.

    from repro import scope
    scope.load().venue("icml").volume_for(2027)

`repro selftest` checks this file against the constants the scripts used before it
existed, so editing config/scope.toml cannot quietly change the 2020-2026 tables.
"""
import dataclasses
import functools
import os
import tomllib

from repro import SCOPE_TOML


@dataclasses.dataclass(frozen=True)
class Venue:
    key: str                 # lowercase, as used in paper_id and raw filenames
    name: str                # as published, as used in the papers table's `venue`
    family: str              # "ml" or "nlp"
    source: str              # virtual | pmlr | jmlr | openreview | anthology
    first_year: int
    last_year: int
    tracks: tuple
    host: str = ""
    volumes: dict = dataclasses.field(default_factory=dict)   # year -> volume number
    not_held: tuple = ()     # years the venue did not take place
    virtual_export: bool = False   # has a <venue>.cc virtual-site JSON export

    @property
    def years(self):
        """Every year in scope that the venue actually held."""
        return tuple(y for y in range(self.first_year, self.last_year + 1)
                     if y not in self.not_held)

    def year_range(self):
        """The scope as a `range`, the shape the collection scripts used to hold."""
        return range(self.first_year, self.last_year + 1)

    def holds(self, year):
        return year in self.years

    def volume_for(self, year):
        """The PMLR or JMLR volume for a year, or None if nobody has looked it up yet."""
        return self.volumes.get(year)

    def missing_volumes(self):
        return tuple(y for y in self.years if self.volumes and y not in self.volumes)


@dataclasses.dataclass(frozen=True)
class Family:
    key: str
    label: str
    papers: str
    prefilter: str
    screening: str
    codes: str


@dataclasses.dataclass(frozen=True)
class Scope:
    first_year: int
    last_year: int
    partial_years: tuple
    freeze_date: str
    keywords: str
    venues: tuple
    families: dict
    anthology_collections: tuple
    anthology_excluded_findings: tuple
    runs: dict             # family -> {screening, coding_a, coding_b, adjudication}

    # -- lookups ---------------------------------------------------------------
    def venue(self, key):
        for v in self.venues:
            if v.key == key.lower() or v.name.lower() == key.lower():
                return v
        raise KeyError(f"{key!r} is not a venue in config/scope.toml; "
                       f"known: {', '.join(v.key for v in self.venues)}")

    def by_source(self, source):
        return tuple(v for v in self.venues if v.source == source)

    def by_family(self, family):
        return tuple(v for v in self.venues if v.family == family)

    def family(self, key):
        return self.families[key]

    def runs_for(self, family, stage):
        """The run directories a committed table was built from.

        stage: screening | coding_a | coding_b | adjudication. Returns () when that
        family has no such run, so a caller can tell "none yet" from a typo.
        """
        if family not in self.runs:
            raise KeyError(f"no runs recorded for family {family!r} in config/scope.toml")
        return tuple(self.runs[family].get(stage, ()))

    @property
    def partial_year(self):
        """The single partial year the analyses mark. None if there is none."""
        return self.partial_years[0] if len(self.partial_years) == 1 else None

    def years(self):
        return range(self.first_year, self.last_year + 1)

    def venue_years(self, family=None):
        """Every (venue name, year) pair that should exist in the papers table."""
        vs = self.by_family(family) if family else self.venues
        return tuple((v.name, y) for v in vs for y in v.years)

    # -- the shapes the collection scripts want --------------------------------
    def virtual_hosts(self):
        """{venue key: host} for every conference with a virtual-site export.

        ICML is here as well as in pmlr_volumes(): its export is the only source
        that says which of its papers are position papers.
        """
        return {v.key: v.host for v in self.venues if v.virtual_export}

    def pmlr_volumes(self):
        """{volume: year}, the mapping build_icml.py iterates."""
        return {vol: y for y, vol in self.venue("icml").volumes.items()}

    def jmlr_volumes(self):
        """{volume: year}, the mapping build_journals.py iterates."""
        return {vol: y for y, vol in self.venue("jmlr").volumes.items()}

    def ml_scope(self):
        """{venue name: range of years}, the grid build_database.py checks against."""
        return {v.name: v.year_range() for v in self.by_family("ml")}

    def anthology_missing(self):
        """The `<year>.<venue>.xml` collections that do not exist, by fact."""
        return tuple(f"{y}.{v.key}.xml" for v in self.by_source("anthology")
                     for y in range(v.first_year, v.last_year + 1) if y in v.not_held)


def _venue(raw):
    volumes = {int(y): int(n) for y, n in (raw.get("volumes") or {}).items()}
    return Venue(
        key=raw["key"], name=raw["name"], family=raw["family"], source=raw["source"],
        first_year=int(raw["first_year"]), last_year=int(raw["last_year"]),
        tracks=tuple(raw.get("tracks", ())), host=raw.get("host", ""),
        volumes=volumes, not_held=tuple(raw.get("not_held", ())),
        virtual_export=bool(raw.get("virtual_export", False)),
    )


@functools.cache
def load(path=None):
    """Parse config/scope.toml. Cached: the file is read once per process.

    Set REPRO_SCOPE to another TOML file to try a scope - a new year, say - without
    editing the committed one. Every script that reads the scope picks it up, so a
    trial run never needs a patched script.
    """
    path = path or os.environ.get("REPRO_SCOPE") or SCOPE_TOML
    with open(path, "rb") as f:
        raw = tomllib.load(f)
    study, anth = raw["study"], raw.get("anthology", {})
    sc = Scope(
        first_year=int(study["first_year"]), last_year=int(study["last_year"]),
        partial_years=tuple(study.get("partial_years", ())),
        freeze_date=study.get("freeze_date", ""), keywords=study["keywords"],
        venues=tuple(_venue(v) for v in raw["venues"]),
        families={k: Family(key=k, **v) for k, v in raw["families"].items()},
        anthology_collections=tuple(anth.get("collections", ())),
        anthology_excluded_findings=tuple(anth.get("excluded_findings", ())),
        runs={k: {s: tuple(v) for s, v in stages.items()}
              for k, stages in raw.get("runs", {}).items()},
    )
    _validate(sc, path)
    return sc


def _validate(sc, path):
    bad = []
    keys = [v.key for v in sc.venues]
    if len(set(keys)) != len(keys):
        bad.append("two venues share a key")
    for v in sc.venues:
        if v.family not in sc.families:
            bad.append(f"{v.key}: family {v.family!r} is not defined")
        if v.first_year > v.last_year:
            bad.append(f"{v.key}: first_year is after last_year")
        if v.first_year < sc.first_year or v.last_year > sc.last_year:
            bad.append(f"{v.key}: {v.first_year}-{v.last_year} is outside the study's "
                       f"{sc.first_year}-{sc.last_year}")
        for y in v.not_held:
            if not v.first_year <= y <= v.last_year:
                bad.append(f"{v.key}: not_held year {y} is outside its own range")
    for y in sc.partial_years:
        if y not in range(sc.first_year, sc.last_year + 1):
            bad.append(f"partial year {y} is outside the study's years")
    if bad:
        raise ValueError(f"{path} is inconsistent:\n  " + "\n  ".join(bad))
