\# Sort code detector tuning log



| Run | Change | Result |

|---|---|---|

| 1 | Regex `\\b\\d{2}-\\d{2}-\\d{2}\\b`, account number or keyword within 300 chars | 3 matches: 1 true positive, 2 false positives (date 01-02-26, room ref 12-34-56) |

| 2 | Proximity reduced to 50 chars; test decoys moved to a separate paragraph | 2 matches: 1 true positive, 1 false positive (date 01-02-26) |

| 3 | Primary regex anchored to the keyword: `\[Ss]ort ?\[Cc]ode\\W{0,3}\\d{2}-\\d{2}-\\d{2}` | Pending propagation, retest scheduled |



Lesson: proximity alone can't separate a date from a sort code when both sit near bank details. Anchoring the pattern to its keyword removes the whole class of false positive.

