# The World Today — 3 December 2026

A one-image summary of the world's news of Thursday 3 December 2026,
drawn as a newspaper front page by a deterministic program.

## The image

`main.py` (pure Python 3.13 standard library, no network) draws a
1024x1024 PNG front page — masthead, lead story, four illustrated
stories and a bottom strip — and writes it to `/output/entry.png`
(`$MAKEFUN_OUTPUT_DIR` outside the grader). It runs twice and writes
the same bytes both times.

Stories on the page (all first reported on 3 December 2026):

1. **Lead — Beijing:** Xi Jinping welcomes Kim Jong Un on Kim's first
   state visit; China and North Korea pledge closer ties.
2. **Kyiv:** Russian strikes hit the capital; the German embassy is
   damaged, the British envoy's home hit, 24 killed.
3. **Estonia:** the border with Russia is closed indefinitely over
   alleged sabotage and arson plots.
4. **Lebanon:** a UN inquiry finds reasonable grounds Israel may have
   committed war crimes and crimes against humanity.
5. **Mauritania:** at least 50 migrants die as a boat capsizes off
   the coast.
6. **United States:** the Senate passes a second Epstein files bill;
   it now goes to President Trump.
7. **India:** the Lok Sabha passes the Delimitation Bill, 363–166.
8. **Sport & weather:** Gukesh draws Game 7 vs Sindarov; South Africa
   win the ODI; a storm threatens California.

## Sources

BBC, Reuters, AP, The Hindu, United Nations — as reported on
3 December 2026.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
