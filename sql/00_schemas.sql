/*
 00_schemas.sql — Create the project schemas.

 Phase:        Prepare (run by scripts/00_setup_db.py)
 Run order:    first
 Re-run safe:  yes — IF NOT EXISTS; existing schemas and their data are untouched

 Layout:  raw   = data exactly as received (never changed)
          ref   = analyst decisions and lookup lists (e.g. station decisions)
          clean = results built from raw + ref (rebuilt, never edited by hand),
                  plus Analyse summary tables built from clean.trips (prefix l1_ = Level 1)
*/
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS ref;
CREATE SCHEMA IF NOT EXISTS clean;
