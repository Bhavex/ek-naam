# Held-out benchmark: 20 fresh name pairs

Engine: main @ 4044270. These pairs were written after the engine was tuned and were not shown to the engine author, so this is the honest generalisation score. Names do not overlap with benchmark/pairs.csv.

| method | abbreviation | different_person | honorific | initials | missing_part | phonetic | script | word_order | all |
|---|---|---|---|---|---|---|---|---|---|
| exact | 0/2 | 6/6 | 0/2 | 0/2 | 0/1 | 0/3 | 0/2 | 0/2 | 6/20 |
| fuzzy | 1/2 | 1/6 | 0/2 | 1/2 | 1/1 | 1/3 | 0/2 | 0/2 | 5/20 |
| cashfree | - | - | - | - | - | - | - | - | - |
| ek_naam | 1/2 | 5/6 | 2/2 | 2/2 | 1/1 | 1/3 | 0/2 | 2/2 | 14/20 |

f19 (Simran Kaur vs Simranjeet Kaur) is debatable: Simran is often short for Simranjeet, so 'unclear' is defensible. Counting it, the engine scores 15/20.

## Pairs the engine got wrong

| id | category | reference | other | engine says | expected |
|---|---|---|---|---|---|
| f01 | phonetic | Bhupendra Chauhan | Bhupender Chauhan | different_person | same_person |
| f02 | phonetic | Shailesh Choudhary | Shailesh Chaudhari | different_person | same_person |
| f04 | abbreviation | Mohammad Faizan Qureshi | Md Faizan Qureshi | unclear | same_person |
| f13 | script | Gaurav Saxena | गौरव सक्सेना | unclear | same_person |
| f14 | script | Nikita Bhardwaj | निकिता भारद्वाज | different_person | same_person |
| f19 | different_person | Simran Kaur | Simranjeet Kaur | unclear | different_person |
