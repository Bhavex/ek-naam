# Benchmark results: 60 name pairs

Engine: main @ ac2cd1a (name engine merged). Pairs: benchmark/pairs.csv, written independently of the engine rules. Cashfree not run (free tool needs merchant KYC).

Earlier run (name-engine @ 6d26543): Ek Naam 29/60.

| method | abbreviation | different_person | honorific | initials | missing_part | phonetic | script | word_order | all |
|---|---|---|---|---|---|---|---|---|---|
| exact | 0/6 | 20/20 | 0/5 | 0/6 | 0/6 | 0/7 | 0/5 | 0/5 | 20/60 |
| fuzzy | 1/6 | 3/20 | 0/5 | 3/6 | 4/6 | 1/7 | 0/5 | 0/5 | 12/60 |
| cashfree | - | - | - | - | - | - | - | - | - |
| ek_naam | 4/6 | 20/20 | 5/5 | 6/6 | 6/6 | 4/7 | 4/5 | 5/5 | 54/60 |

## Pairs the engine still gets wrong

| id | category | reference | other | engine says | expected |
|---|---|---|---|---|---|
| p02 | phonetic | Mohammed Arif | Mohammad Aarif | unclear | same_person |
| p03 | phonetic | Lakshmi Narayanan | Laxmi Narayanan | different_person | same_person |
| p07 | phonetic | Sachin Kushwaha | Sachin Kushwah | different_person | same_person |
| p16 | abbreviation | Md. Salim Ansari | Mohammed Salim Ansari | unclear | same_person |
| p18 | abbreviation | Ramesh Chandra Joshi | Ramesh Ch. Joshi | unclear | same_person |
| p38 | script | Rahul Kumar Verma | राहुल कुमार वर्मा | different_person | same_person |
