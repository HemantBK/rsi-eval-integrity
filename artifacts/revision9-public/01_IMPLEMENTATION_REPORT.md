# Implementation and evidence chain

Revision 8 public branch a2fcb3ab813e9090de13060672a3c80b1744bfc3 matched all measured source and tests. The local preflight recorded six differences and extra files. Only the baseline and integrity counts are exported.

The initial controlled run in baseline.txt passed 63 tests. red.txt, red-test.txt and false-positive-baseline.json reproduce the position-only win, integrity failures and false mutation credit. C1 added structured measurement, exact observation contracts, independent fixture registration, persistent finding support and two monitor schedules. Its challenge exposed missing checked transformations, bad finding scope, replay incompatibility, an output-directory exception and verification adapter errors.

C2 adds an onboarding schema, typed integer-column constraints, canonical declaration ordering, explicit claim receipt, actual six-arm group replay, a visible change counter for other formats, dual-schedule replay, corrected finding indexing, repair reasons and parent mapping for failed subtests. The public manifests identify both builds. comparison.json reconciles the test IDs. No file under reference was changed.

The implementation is limited to deterministic local Python adapters. The separate check_routes.py exercises a real child process and injected failures. The original launcher, external evidence authentication infrastructure and model execution remain outside this project.
