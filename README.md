<p align="center"><img src="images/banner.svg" alt="InternSignal. Less searching. More opportunities. Three doors under signal lights: green is open, grey is ajar, red is locked." width="100%"></p>

<p align="center">
<img alt="Python: rules engine" src="https://img.shields.io/badge/Python-rules%20engine-1fa85a?style=for-the-badge&labelColor=12453a">
<img alt="SQL: SQLite" src="https://img.shields.io/badge/SQL-SQLite-ffd23f?style=for-the-badge&labelColor=12453a">
<img alt="Dashboard: interactive" src="https://img.shields.io/badge/Dashboard-interactive-ff7a59?style=for-the-badge&labelColor=12453a">
<img alt="Data: 50 real postings" src="https://img.shields.io/badge/Data-50%20real%20postings-7f8d88?style=for-the-badge&labelColor=12453a">
</p>

<h3 align="center"><a href="https://agarwalsrishti9771-eng.github.io/InternSignal/">Open the live dashboard and try a door</a></h3>

International students often read a whole internship posting before finding out they can't apply, or never find out at all. InternSignal reads what the employer wrote about work authorization and shows which doors are open.

<img src="images/signals.svg" alt="Green: the door is open. Grey: knock and ask. Red: the door is locked." width="100%">

| Signal | Meaning |
|---|---|
| 🟢 **Green** | Open to student work authorization, or offers sponsorship |
| 🔘 **Grey** | Silent, vague or mixed. Worth asking. |
| 🔴 **Red** | Rules out most F-1 students |

## 💡 What 50 real postings showed

The dataset has 50 real internship postings from about 40 employers, almost all for summer 2027. Each one links to its source.

- **Grey is the hard part.** 34 of the 50 don't clearly say yes or no to F-1 students. Many only say "no sponsorship".
- **"No sponsorship" can hide either answer.** Mastercard's consulting posting says F-1 students with CPT or OPT aren't eligible, while the excerpt from its product posting only says there is no sponsorship. Illumio offers no sponsorship either, but says it may consider F-1 students with CPT or OPT.
- **Red is most common in defense and manufacturing**, where 5 of 8 postings ask for U.S. citizenship, U.S. person status or a security clearance.

These postings were picked because they mention work authorization, and some searches used terms such as CPT and sponsorship. The counts describe this set, not the whole market.

## 🚪 Why "no sponsorship" is Grey, not Red

An F-1 student on Curricular Practical Training (CPT) is authorized through their school, so the employer doesn't have to sponsor a visa for the internship ([University of Northern Colorado explains this](https://unco.edu/global/services-programs/international-student-scholar-services/f-1_immigration/curricular_practical_training_cpt.aspx)). A posting that says "we do not sponsor" may still accept CPT students, or it may not. The wording doesn't settle it, so InternSignal marks it Grey and lists it as worth an email.

## ⚙️ How it works

<img src="images/how-it-works.svg" alt="One posting checked in three steps: read it, catch the no's first, then look for a yes. The result is Green." width="100%">

1. `config/rules.json` holds the wording patterns for each signal.
2. `src/classify.py` applies them in a fixed order. Exclusions are checked and removed first, so "we do not accept CPT" can't be mistaken for "accept CPT".
3. `src/build.py` classifies every posting, loads the results into SQLite and runs `sql/analysis.sql`.
4. The same script writes the dashboard to `docs/index.html`. The dashboard uses the same rules file, so its checker follows the same rules as Python.

```mermaid
flowchart LR
    A[Postings] --> B(classify.py)
    R[rules.json] --> B
    B --> C[(SQLite)]
    C --> D(analysis.sql)
    D --> E[Dashboard]
    R --> E
    classDef src fill:#ffd23f,stroke:#12453a,color:#12302a
    classDef step fill:#8fe3b0,stroke:#12453a,color:#12302a
    classDef out fill:#ff9d85,stroke:#12453a,color:#12302a
    class A,R src
    class B,C,D step
    class E out
```

## ▶️ Run it

```bash
pip install -r requirements.txt
python src/build.py
python src/classify.py "CPT students are welcome to apply."
python -m pytest
```

## 🎯 Accuracy

| Test | Correct |
|---|---|
| Original rules on 50 real postings they had never seen | 42 of 50 |
| Always guessing Grey, for comparison | 34 of 50 |
| Improved rules on the 25 postings held back from the fixes | 24 of 25 |

The original rules caught only 8 of the 16 Green and Red postings, so the overall score made them look better than they were. They missed phrases such as "US Person Required". The rules were then improved using 25 postings and checked on the other 25, where they caught 6 of 7. That is a small test, so expect more misses on new postings.

One known miss: the Met's "open to international applicants" comes out Grey.

The expected signals were labelled with AI help before the rules were run, and they still need a human review.

## 🧭 Next steps

- [ ] Review all 50 expected signals by hand
- [ ] Add full-text postings, including ones that say nothing about work authorization
- [ ] Collect a random sample, so shares by industry mean something
- [ ] Test the rules on a fresh set of postings

## ⚠️ Limits

- A signal describes the employer's wording. It doesn't mean a student is authorized to work.
- CPT and OPT decisions depend on the student's program and school. This is not legal advice.
- The rules only read English and will miss unusual phrasing.
