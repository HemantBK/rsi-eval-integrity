---
name: Reproduction report
about: Report a successful independent run or a discrepancy
title: "[Reproduction] "
---

Please share only public, minimal examples. Remove account names, paths, credentials, transcripts and private dataset rows.

**Revision and environment**

Git commit or archive digest, OS, architecture, Python version and any optional package versions.

**Exact command and case**

Name the fixture or give a small original example. Say which upstream revision and interface ran.

**What happened**

For an audit, give the expected and observed decision, the relevant input, any budget or exclusions and the control that should pass. For a repair, include regression and restoration behavior. For SQuAD, list the reported maximum, returned cutoff, score at that cutoff and independently attainable maximum for each metric.

Distinguish an execution from an inspection of saved output.

**What you checked independently**

Include any discrepant field, input-order change, or precision conversion. Please state any changes you made and whether the documented steps worked without them.
