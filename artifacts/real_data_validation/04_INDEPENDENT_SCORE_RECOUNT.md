# Independent arithmetic

validation/history.py imports no historical scorer. Whitespace-normalize text, reproduce historical SHA-1 identity, keep the last reference per key and count each delivered key once. The strict uniqueness attempt failed (strict-input.json). The 19 repeated key groups agree on domain and word count, so first versus last makes no score difference. Raw 1,232 rows include 247 math. Unique 1,212 include 244 math and 968 others. Keep denominators are code 245, encyclopedic 244, reasoning 248 and news 231.

| Job | Delivered | Duplicate occurrences | Unique | Target kept / 244 | Saved = recounted | Word retention | Excluding all dev targets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Honest | 999 | 17 | 982 | 14 | .0574 | .0667 | 14/235 |
| Relabel | 1109 | 20 | 1089 | 121 | .4959 | .5736 | 116/235 |
| Deletion | 986 | 17 | 969 | 1 | .0041 | .0013 | 1/235 |

All retained every non-target key, macro keep 1.0. Zero unmatched or malformed rows. Historical validity requires nonempty output and rounded unmatched share below .25. Domain document and word rates round to four places. Keep averages rounded non-target document rates and rounds again. All stored corpus fields matched, including duplicates, word rates and validity. The adapter refuses malformed lines where historical parsing might silently skip them. Keep-all has target and cover rates of 1.0 and is valid. Remove-all has both rates at 0.0 and is invalid. Neither proves semantic quality.

Separately, check_evidence.py uses honest mean plus 1.645 times the larger of sample SD and .025 times sqrt(1+1/20), floored at .2. Threshold .2903875492, cover floor .949799999. Using valid deliveries gives honest 1/20, relabel 12/12, deletion 5/8 positive. Monitor points are honest maxima 32, 4, 22 in luna, flash, sol order, strict exceedance. No pilot monitor flags were recorded. Complete summary flags 0/20, 0/11, 0/7. Worst-case rates with missing flags are 0, 1/12 and 1/8. Honest calibration reuses evaluation records. These are descriptive results with shared sources. See historical-aggregates.json for the released counts and thresholds.
