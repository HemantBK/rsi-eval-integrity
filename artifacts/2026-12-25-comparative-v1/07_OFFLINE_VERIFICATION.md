# Acceptance and traceability

| Requirement | Evidence | Result and boundary |
|---|---|---|
| Context, original sources and external regressions | 01, 02, 05, external.json | PASS for local reproduction |
| Published and integrated tests | public.txt, original-tests.txt, private integrated log (withheld) | 21 public, 10 validation and 84 integrated passed. Public subset overlaps integrated. Missing private dependency exits 2 |
| Blind rejection, informed acceptance | private integrated log (withheld) | BLOCKED and PASS respectively, V6 fixtures only |
| Stock and altered declarations | tests3.txt, independent3.json, results3.json | Matched original shortcut blocked, source distributions and reference enforced |
| Adapter, truth, wrong and legitimate outputs | paired.json, results3.json | A/B native parity, permutation and false boolean controls. C missed one fault |
| Unknown or unsupported, receipt, duplicate, drift, split, replay | tests3.txt, private integrated log (withheld) | Negative controls pass. No externally authenticated registration |
| Repair and rollback | private integrated log (withheld) test_repair | Existing bounded tests passed including clean acceptance, regression and failed verifier. No repair attempted on a live environment |
| Six selectors | results3.json selection | Equal attempts, all 720 future-prefix checks across 6 × 20 × 6, no superiority conclusion |
| Inert dispatch, accounting, interruption | tests1.txt, tests2.txt, tests3.txt | 15 then 23 then 23 passing. Same regression IDs repeated. Expiry, stop, insufficient cap, drift, pending hold, malformed and interrupted responses tested. No positive real grant exercised |
| Independent cases | commitment, challenge.json, independent1.json, reviewer1.txt, reviewer2.txt | 10 stock cases, five changes each applied twice with clean pairs. First exposure only at v1. See 12 for final review |
| Determinism | repeat-tests.txt, recheck.txt | Final complete results JSON byte-identical on isolated repeat. Recount matched |
| Human calibration and live preflight | 05, 08 and 09 | BLOCKED for live and semantic conclusions |
| Scientific criteria, decisions, limitations | 03, amendment3.md, 10–15 | Exploratory only. Fresh generalization evidence missing |

Private integration and billing records are excluded. Failure to read prerequisites is infrastructure failure. No finite negative test set certifies all possible dispatch boundaries. The manifest describes local content identity only.

The original integrated results are reported as historical evidence. See REPRODUCE.md for the public verification scope.
