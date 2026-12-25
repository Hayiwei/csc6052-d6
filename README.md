# Does prompt layout improve Qwen3-14B rewrites?

I tested three ways of giving Qwen3-14B the same instructions for rewriting short English notices. Prompt A put the rules in a paragraph, B listed them, and C added priority labels.

## Results

Of 75 rewrites in the first test, 16 met the length and format requirements. **Only one of those 16** kept all three facts without adding a claim. One rewrite, for instance, turned “uses oat flour” into “utilizes oat flour as its primary ingredient.”

I then tested 60 new notices with three random seeds per prompt. The table shows how often each prompt met both the length and format requirements.

| Requested change | A. Paragraph | B. Checklist | C. Priorities |
| --- | ---: | ---: | ---: |
| Cut 6–10 words | 16/60 | 14/60 | 15/60 |
| Stay within 2 words | 32/60 | 41/60 | 36/60 |
| Add 6–10 words | 5/60 | 6/60 | 3/60 |
| **Total** | **53/180** | **61/180** | **54/180** |

When asked to add words, Qwen shortened the notice in 95 of 180 attempts.

## Reproduce the tables

From the repository root, run this command with Python 3.13. No additional packages are needed.

```sh
python analyze.py
```

The script rebuilds Tables 1–3 from the [task definitions](data/tasks.jsonl) and [item scores](data/scores.csv). The comparison with seven participants uses [counts by task](data/classmates.csv).

To generate new responses, serve the [configured model](config.json) locally on port 8140 and run `python run.py`. New responses need separate human ratings.
