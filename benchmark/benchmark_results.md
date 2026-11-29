# Benchmark results: 60 name pairs

Engine: name-engine branch @ 6d26543. Pairs: ws4-evidence benchmark/pairs.csv (written independently of the engine rules). Cashfree not run (free tool needs merchant KYC).

| method | abbreviation | different_person | honorific | initials | missing_part | phonetic | script | word_order | all |
|---|---|---|---|---|---|---|---|---|---|
| exact | 0/6 | 20/20 | 0/5 | 0/6 | 0/6 | 0/7 | 0/5 | 0/5 | 20/60 |
| fuzzy | 1/6 | 3/20 | 0/5 | 3/6 | 4/6 | 1/7 | 0/5 | 0/5 | 12/60 |
| cashfree | - | - | - | - | - | - | - | - | - |
| ek_naam | 0/6 | 3/20 | 3/5 | 6/6 | 6/6 | 5/7 | 1/5 | 5/5 | 29/60 |

## Pairs the engine got wrong

| id | category | reference | other | engine says | expected |
|---|---|---|---|---|---|
| p03 | phonetic | Lakshmi Narayanan | Laxmi Narayanan | unclear | same_person |
| p07 | phonetic | Sachin Kushwaha | Sachin Kushwah | different_person | same_person |
| p14 | abbreviation | Rahul Kumar Verma | Rahul Kr. Verma | unclear | same_person |
| p15 | abbreviation | Mohd Imran Khan | Mohammad Imran Khan | unclear | same_person |
| p16 | abbreviation | Md. Salim Ansari | Mohammed Salim Ansari | unclear | same_person |
| p17 | abbreviation | Sunil Kumar Singh | Sunil Kr Singh | unclear | same_person |
| p18 | abbreviation | Ramesh Chandra Joshi | Ramesh Ch. Joshi | unclear | same_person |
| p19 | abbreviation | Kumari Priyanka | Km. Priyanka | unclear | same_person |
| p26 | honorific | Pooja Kumari | Kumari Pooja Kumari | unclear | same_person |
| p27 | honorific | Harpreet Singh | Sardar Harpreet Singh | unclear | same_person |
| p36 | script | Ankit Sharma | अंकित शर्मा | unclear | same_person |
| p38 | script | Rahul Kumar Verma | राहुल कुमार वर्मा | unclear | same_person |
| p39 | script | Meera Nair | मीरा नायर | different_person | same_person |
| p40 | script | Aman Gupta | अमन गुप्ता | different_person | same_person |
| p42 | different_person | Aman Gupta | Amit Gupta | unclear | different_person |
| p43 | different_person | Rakesh Kumar | Rajesh Kumar | unclear | different_person |
| p44 | different_person | Sunita Devi | Anita Devi | unclear | different_person |
| p45 | different_person | Priya Sharma | Priya Verma | unclear | different_person |
| p46 | different_person | Mohit Singh | Rohit Singh | unclear | different_person |
| p47 | different_person | Deepak Yadav | Deepika Yadav | unclear | different_person |
| p48 | different_person | Sneha Reddy | Swetha Reddy | unclear | different_person |
| p49 | different_person | Imran Khan | Irfan Khan | unclear | different_person |
| p50 | different_person | Ravi Prasad Yadav | Ramesh Prasad Yadav | unclear | different_person |
| p51 | different_person | Neha Sharma | Nisha Sharma | unclear | different_person |
| p52 | different_person | Arjun Mehta | Karan Mehta | unclear | different_person |
| p53 | different_person | Kavita Joshi | Savita Joshi | unclear | different_person |
| p55 | different_person | Meera Nair | Meena Nair | unclear | different_person |
| p57 | different_person | Sai Teja Reddy | Ravi Teja Reddy | unclear | different_person |
| p58 | different_person | Gurpreet Kaur | Manpreet Kaur | unclear | different_person |
| p59 | different_person | Rahul Verma | Rohan Verma | unclear | different_person |
| p60 | different_person | Anjali Mishra | Akash Mishra | unclear | different_person |
