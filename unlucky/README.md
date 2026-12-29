# Who is the unluckiest footballer of the 21st century?

I wanted to settle a football argument with data instead of opinions. So I picked 120 of the best players since 2000 and scored every one of them on three kinds of bad luck.

Video: [https://youtu.be/UbVm1VZFLvw)]

## The players

Every man who finished in the Ballon d'Or top 23 at least twice between 2000 and 2026 (there was no award in 2020, and ties at 23rd are included). That gave me 120 players.

## The three factors

**1. Injuries** (`injury_rate`)
Games missed through injury or illness divided by games he was available for, from the 2005-06 season onwards. I started there because injury records before that are too patchy. Missing a final counts as 3 games, and pulling out of a major tournament counts as 3 per match missed.

**2. Finals and title races lost** (`runners_up_rate`)
Points lost divided by points played for. A Champions League, World Cup or Euros final is worth 3, a Europa League final or finishing second in the league is worth 2, and a main domestic cup final is worth 1. Wins count as chances too, so a player who reaches loads of finals and wins most of them doesn't get punished.

**3. Bad timing** (`bad_timing_per_exit`)
Trophy points his old club won in the season straight after he left, divided by how many times he left a club. Champions League is 3, a league title or Europa League is 2, a domestic cup is 1. Players who only ever played for one club are left blank, because they never left.

## How the score works

Each factor is turned into a percentile across all 120 players, then the three are averaged. So a score of 92.5 means that, across the three factors, a player sits above roughly 92% of the pool on average. One-club players get a neutral 50 for bad timing in the main ranking.

## Results

| Rank | Player | Score |
|---|---|---|
| 1 | Andriy Shevchenko | 92.5 |
| 2 | Michael Owen | 89.0 |
| 3 | Filippo Inzaghi | 84.7 |
| 4 | Gaizka Mendieta | 81.1 |
| 5 | Paul Pogba | 78.3 |
| 6 | Sergio Agüero | 77.0 |
| 7 | Francesco Totti | 77.0 |
| 8 | Paolo Maldini | 75.8 |
| 9 | Mesut Özil | 75.3 |
| 10 | Zinedine Zidane | 74.7 |

The full list is in `results/ranking.csv`.

## Stress test

I didn't want the result to depend on one choice I made, so I reran the ranking 11 different ways. I dropped each factor, doubled each factor, changed how one-club players are handled, removed Mendieta's estimated injury figure, and swapped percentiles for raw z-scores.

Shevchenko finished in the top 3 in all 11 tests and first in 7 of them. Every test's ranking is in `results/stress_test_ranks.csv`.

## Files

- `players.csv`: one row per player with the three factor values
- `stress_test.py`: builds the ranking and runs the 11 tests
- `results/`: the output from the script
- `METHODOLOGY.md`: the full rules I used

## Run it yourself

```
pip install -r requirements.txt
python stress_test.py
```

## Sources

- Ballon d'Or rankings: Wikipedia
- Injury histories: Transfermarkt (I've only published the rates I worked out, not their tables)
- Games played, finals, league finishes, transfers and trophies: Wikipedia and club records

## Limitations

- This only measures the three types of bad luck I defined. There are other ways to be unlucky.
- Injury data only starts in 2005-06, so players whose careers were mostly before that are judged on fewer seasons.
- Mendieta's injury figure is an estimate from press reports, which is why one of the stress tests removes it.
- Juninho has no usable injury record, so he's scored on the other two factors.
- Bad timing shows what happened after a player left. It doesn't mean he caused it.

Built with Python (pandas, scipy) and Excel.
