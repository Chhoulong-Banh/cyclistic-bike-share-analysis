/*
 02_ref_station_map.sql — Analyst decisions about station names (reference data).

 Phase:        Process (run by scripts/00_setup_db.py)
 Run order:    after sql/00_schemas.sql; before sql/03_clean.sql
 Re-run safe:  yes — table IF NOT EXISTS; rows are inserted or UPDATED by raw_name
               (ON CONFLICT), so re-running never duplicates and picks up edits.

 Why a table, not code: every station decision is visible, dated and explained,
 and sql/03_clean.sql contains no station names. To add a decision, add a row
 below and re-run scripts/00_setup_db.py, then scripts/03_clean.py.

 action:   'exclude' = trips starting OR ending here are removed (rule C8)
           'keep'    = reviewed and kept (recorded so it is not re-reviewed)
 canonical_name: name used in analysis; same as raw_name unless a merge was evidenced
*/
CREATE TABLE IF NOT EXISTS ref.station_map (
    raw_name        TEXT PRIMARY KEY,                   -- exact name as in raw.trips
    canonical_name  TEXT,                               -- name used in clean; NULL if excluded
    station_type    TEXT NOT NULL
                    CHECK (station_type IN ('public', 'temporary', 'operational')),
    action          TEXT NOT NULL CHECK (action IN ('keep', 'exclude')),
    reason          TEXT NOT NULL,
    evidence        TEXT,                               -- query result that supports the decision
    decided_on      DATE NOT NULL
);

INSERT INTO ref.station_map
    (raw_name, canonical_name, station_type, action, reason, evidence, decided_on)
VALUES
    -- Operational locations: not customer rides -> excluded (C8)
    ('Hastings St Depot LWS',        NULL, 'operational', 'exclude', 'Depot: operational moves, not customer rides', '93 trips (start+end), 2026-11-30 query', '2026-11-30'),
    ('Hubbard St Depot',             NULL, 'operational', 'exclude', 'Depot: operational moves, not customer rides', '47 trips', '2026-11-30'),
    ('Base - 2132 W Hubbard',        NULL, 'operational', 'exclude', 'Operator base', '2 trips', '2026-11-30'),
    ('w. Chicago Warehouse',         NULL, 'operational', 'exclude', 'Warehouse', '1 trip', '2026-11-30'),
    ('West - Chi - Cassette Repair', NULL, 'operational', 'exclude', 'Repair site', '1 trip', '2026-11-30'),
    -- Temporary docks: real customer rides -> kept, NOT merged
    ('Franklin St & Adams St (Temp)', 'Franklin St & Adams St (Temp)', 'temporary', 'keep',
        'Relocated public dock; no permanent name in data, so nothing to merge', '12,895 start trips; no permanent match', '2026-11-30'),
    ('Wood St & Taylor St (Temp)',    'Wood St & Taylor St (Temp)',    'temporary', 'keep',
        'Relocated public dock; no permanent name in data, so nothing to merge', '11,549 start trips; no permanent match', '2026-11-30'),
    ('Kildare Ave & 85th St (Kostner Ave & 87th St TEMPORARY)', 'Kildare Ave & 85th St (Kostner Ave & 87th St TEMPORARY)', 'temporary', 'keep',
        'Kept separate: further than the 200 m merge rule from the permanent dock', '448 m from Kildare Ave & 85th St', '2026-11-30'),
    -- Reviewed false positive of the keyword search ("Mobile Ave" is a street)
    ('Public Rack - Mobile Ave & Archer Ave', 'Public Rack - Mobile Ave & Archer Ave', 'public', 'keep',
        'Public e-bike rack; matched keyword "mobile" only because of the street name', '54 trips', '2026-11-30')
ON CONFLICT (raw_name) DO UPDATE SET
    canonical_name = EXCLUDED.canonical_name,
    station_type   = EXCLUDED.station_type,
    action         = EXCLUDED.action,
    reason         = EXCLUDED.reason,
    evidence       = EXCLUDED.evidence,
    decided_on     = EXCLUDED.decided_on;
