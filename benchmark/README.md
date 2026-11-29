# Name benchmark

`pairs.csv` holds the name pairs. `run.py` scores every method on them, per category.

```
python3 benchmark/run.py
```

## Rules

- The person who writes the pairs is not the person who writes the matching rules.
- The rules are frozen before the final run. Changing a rule after seeing a result means adding new pairs.
- About a third of the pairs must be genuinely different people.
- Invented names only.

## Columns

| Column | Meaning |
| --- | --- |
| `category` | `phonetic`, `initials`, `abbreviation`, `word_order`, `honorific`, `missing_part`, `script`, `near_match`, `different_person` |
| `expected_person` | `same_person`, `unclear` or `different_person` |
| `expected_reason` | Optional exact reason expected from Ek Naam; the benchmark reports its accuracy for rows that provide one. |
| `cashfree_category` | Cashfree's result for the pair, typed as shown: `Direct Match`, `Good Partial Match`, `Moderate Partial Match`, `Poor Partial Match`, `No Match`. Leave blank if not tested. |
