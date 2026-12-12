# Intake amendment before inference

The first numeric conversion passed conference(433rows) and bedroom(975rows), then failed its integer-dtype assertion on officeRxID. The original converter and two partial NPZ files are preserved privately at sources/intake-first-partial. The traceback ended at convert_data.py line18 with AssertionError. No checkpoint prediction, calibration fit or test-error scoring had run.

Inspection found1907office rows,1907unique finitefloat64 IDs, all exactly integral; transmitter IDs were1.0. The converter now requires finite, unique, exactly integral IDs and canonicalizes them toint64 before hashing/splitting. This changes the numeric representation, not identities or channel data, and does not drop rows. The protocol explicitly fixes the ID string representation to decimal integers for all rooms. No other change to split rule or endpoints.

The released conference artifact has433valid rows after source-equivalent dropna, whereas the paper describes443. This study uses the actual released artifact and does not claim to reproduce that exact paper cohort.
