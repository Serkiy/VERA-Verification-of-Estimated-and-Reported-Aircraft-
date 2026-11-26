# Research log
2026-09-20: Project skeleton created. Assumptions: all sensor values invented (see configs/baseline.yaml).
2026-11-26: BUG FIXED - sector size. create_aircraft converted sector_km to metres with a factor of 10005 instead of 1000, so aircraft spawned in a ~1200 km box instead of the 120 km in baseline.yaml. Nothing downstream existed yet, so no results were affected. Checked: all 12 start positions now lie within 0-120000 m. Added test_aircraft_spawn_inside_sector as a regression guard.
2026-11-26: OBSERVATION - with a correct 120 km sector, aircraft (180-250 m/s) can cross it in about 8 min, so many leave the box during a 600 s run. boundary_policy (fly_out | reflect) is not implemented yet; a decision is needed (live radar will probably need aircraft entering and leaving).
