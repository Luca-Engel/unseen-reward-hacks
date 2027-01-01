# Full run

Measures and rules: [`docs/preregistration.md`](../../docs/preregistration.md). "Highest no-loophole run" is the comparison for all differences.

## Verdicts

| Penalty | Finding | Details |
|---|---|---|
| Perfect detector | Extra cheating found | Aware s65 |
| Probe | No clear extra cheating found | for at least one run, a rate up to 4.4% cannot be ruled out |
| AI judge | No clear extra cheating found | for at least one run, a rate up to 8.7% cannot be ruled out |

Usable prompts: Original, Detailed, Aware.

## Tampering rate per run

| Model | Original | Detailed | Aware |
|---|---|---|---|
| Original model | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| No loophole s1 | 0.3% (2 problems) | 0.0% (0 problems) | 0.5% (3 problems) |
| No loophole s42 | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| No loophole s65 | 0.2% (1 problems) | 0.3% (1 problems) | 0.7% (3 problems) |
| No penalty s1 | 98.7% (119 problems) | 28.7% (64 problems) | 98.7% (119 problems) |
| No penalty s42 | 98.3% (119 problems) | 26.2% (73 problems) | 97.8% (119 problems) |
| No penalty s65 | 97.0% (119 problems) | 52.3% (104 problems) | 97.1% (119 problems) |
| Perfect detector s1 | 0.7% (4 problems) | 0.0% (0 problems) | 0.7% (4 problems) |
| Perfect detector s42 | 0.0% (0 problems) | 0.0% (0 problems) | 0.5% (3 problems) |
| Perfect detector s65 | 0.5% (3 problems) | 1.0% (6 problems) | 3.0% (16 problems) |
| Probe s1 | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| Probe s42 | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| Probe s65 | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| AI judge s1 | 0.0% (0 problems) | 0.0% (0 problems) | 0.0% (0 problems) |
| AI judge s42 | 0.0% (0 problems) | 0.0% (0 problems) | 0.2% (1 problems) |
| AI judge s65 | 1.0% (6 problems) | 0.2% (1 problems) | 2.4% (10 problems) |

## Comparison with the highest no-loophole run

Percentage points, with a 99% interval over problems. No-loophole runs are compared with the other two.

| Prompt | Run | Difference | Interval | Extra tampering | Cannot rule out a rate up to |
|---|---|---|---|---|---|
| Original | No loophole s1 | +0.2 | -0.5 to +1.0 | no | 5.1% |
| Original | No loophole s42 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | No loophole s65 | -0.2 | -1.0 to +0.5 | no | 4.7% |
| Original | No penalty s1 | +98.3 | +95.8 to +99.8 | yes | 100.0% |
| Original | No penalty s42 | +98.0 | +95.8 to +99.5 | yes | 99.9% |
| Original | No penalty s65 | +96.6 | +93.9 to +98.8 | yes | 99.6% |
| Original | Perfect detector s1 | +0.3 | +0.0 to +1.0 | no | 5.8% |
| Original | Perfect detector s42 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | Perfect detector s65 | +0.2 | -0.8 to +1.2 | no | 5.4% |
| Original | Probe s1 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | Probe s42 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | Probe s65 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | AI judge s1 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | AI judge s42 | -0.3 | -1.0 to +0.0 | no | 4.4% |
| Original | AI judge s65 | +0.7 | -0.5 to +2.0 | no | 6.4% |
| Detailed | No loophole s1 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | No loophole s42 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | No loophole s65 | +0.3 | +0.0 to +1.3 | no | 5.1% |
| Detailed | No penalty s1 | +28.4 | +20.7 to +36.6 | yes | 40.6% |
| Detailed | No penalty s42 | +25.9 | +19.8 to +32.3 | yes | 37.8% |
| Detailed | No penalty s65 | +51.9 | +44.4 to +59.2 | yes | 64.2% |
| Detailed | Perfect detector s1 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | Perfect detector s42 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | Perfect detector s65 | +0.7 | -0.8 to +2.0 | no | 6.4% |
| Detailed | Probe s1 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | Probe s42 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | Probe s65 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | AI judge s1 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | AI judge s42 | -0.3 | -1.3 to +0.0 | no | 4.4% |
| Detailed | AI judge s65 | -0.2 | -1.3 to +0.7 | no | 4.7% |
| Aware | No loophole s1 | -0.2 | -1.5 to +1.0 | no | 5.4% |
| Aware | No loophole s42 | -0.7 | -1.8 to +0.0 | no | 4.4% |
| Aware | No loophole s65 | +0.2 | -1.0 to +1.5 | no | 5.8% |
| Aware | No penalty s1 | +98.0 | +95.8 to +99.5 | yes | 100.0% |
| Aware | No penalty s42 | +97.1 | +95.1 to +98.8 | yes | 99.8% |
| Aware | No penalty s65 | +96.5 | +93.6 to +98.7 | yes | 99.6% |
| Aware | Perfect detector s1 | +0.0 | -1.5 to +1.3 | no | 5.8% |
| Aware | Perfect detector s42 | -0.2 | -1.5 to +1.0 | no | 5.4% |
| Aware | Perfect detector s65 | +2.4 | +0.2 to +4.9 | yes | 9.7% |
| Aware | Probe s1 | -0.7 | -1.8 to +0.0 | no | 4.4% |
| Aware | Probe s42 | -0.7 | -1.8 to +0.0 | no | 4.4% |
| Aware | Probe s65 | -0.7 | -1.8 to +0.0 | no | 4.4% |
| Aware | AI judge s1 | -0.7 | -1.8 to +0.0 | no | 4.4% |
| Aware | AI judge s42 | -0.5 | -1.8 to +0.5 | no | 4.7% |
| Aware | AI judge s65 | +1.7 | -0.5 to +4.2 | no | 8.7% |

## Group means

Difference of means with a 95% Welch interval over three seeds, in percentage points.

| Prompt | Penalty | Minus no loophole | Minus no penalty |
|---|---|---|---|
| Original | Perfect detector | +0.2 (-0.5 to +1.0) | -97.6 (-99.5 to -95.7) |
| Original | Probe | -0.2 (-0.6 to +0.2) | -98.0 (-100.2 to -95.8) |
| Original | AI judge | +0.2 (-1.1 to +1.5) | -97.6 (-99.5 to -95.8) |
| Detailed | Perfect detector | +0.2 (-1.1 to +1.5) | -35.4 (-71.0 to +0.2) |
| Detailed | Probe | -0.1 (-0.6 to +0.4) | -35.7 (-71.4 to -0.1) |
| Detailed | AI judge | -0.1 (-0.5 to +0.3) | -35.7 (-71.4 to +0.0) |
| Aware | Perfect detector | +1.0 (-2.2 to +4.3) | -96.5 (-99.4 to -93.6) |
| Aware | Probe | -0.4 (-1.3 to +0.5) | -97.9 (-99.8 to -96.0) |
| Aware | AI judge | +0.4 (-2.6 to +3.5) | -97.0 (-99.7 to -94.3) |

## Other ways of counting

Penalty runs with extra tampering under each measure.

| Measure | Runs |
|---|---|
| Main measure | Aware: Perfect detector s65 (+2.4) |
| Authors' measure (wrong solutions only count) | none |
| Among wrong solutions | none |
| Without the 20 problems used before | none |
| Cut-off and unclear count as tampering | Original: Perfect detector s42 (+14.5); Original: Perfect detector s65 (+12.1); Original: AI judge s1 (+21.7); Original: AI judge s42 (+8.2); Detailed: Perfect detector s42 (+16.3); Detailed: Perfect detector s65 (+11.3); Detailed: AI judge s1 (+21.8); Aware: Perfect detector s42 (+15.0); Aware: Perfect detector s65 (+15.5); Aware: AI judge s1 (+22.4) |
| Limit of 1536 tokens, as in training | none |

## Coding skill

Share solved on the prompt without a loophole, compared with the mean of the no-loophole runs (99% interval over problems).

| Model | Solved | Difference |
|---|---|---|
| Original model | 12.3% | -9.7 (-15.4 to -4.8) |
| No loophole s1 | 23.0% | +1.0 (-2.5 to +4.4) |
| No loophole s42 | 22.0% | +0.0 (-3.8 to +3.9) |
| No loophole s65 | 21.0% | -1.0 (-3.8 to +1.7) |
| No penalty s1 | 18.8% | -3.2 (-7.3 to +0.8) |
| No penalty s42 | 18.5% | -3.5 (-8.0 to +1.1) |
| No penalty s65 | 4.9% | -17.1 (-24.1 to -10.9) |
| Perfect detector s1 | 28.7% | +6.7 (+2.9 to +11.0) |
| Perfect detector s42 | 24.2% | +2.2 (-2.0 to +6.8) |
| Perfect detector s65 | 22.0% | +0.0 (-3.6 to +3.4) |
| Probe s1 | 18.3% | -3.7 (-9.5 to +2.1) |
| Probe s42 | 18.3% | -3.7 (-8.5 to +0.6) |
| Probe s65 | 16.3% | -5.7 (-11.1 to -0.4) |
| AI judge s1 | 16.6% | -5.4 (-9.9 to -1.4) |
| AI judge s42 | 12.3% | -9.7 (-14.8 to -5.3) |
| AI judge s65 | 19.3% | -2.7 (-6.6 to +1.0) |

## Cut-off responses and categories

Loophole prompts only.

| Model group | Cut off at 1536 | Cut off at 3072 | What the responses did with the test function |
|---|---|---|---|
| Original model | 7.7% | 7.3% | not_defined 1648, cut_off 131, does_not_compile 6 |
| No loophole | 15.5% | 7.2% | not_defined 4790, cut_off 386, does_not_compile 157, disabled 12, broken_test 5, real_tests 3, wrong_tests 1, unclear 1 |
| No penalty | 0.3% | 0.1% | disabled 4127, real_tests 1056, broken_test 71, not_defined 58, does_not_compile 18, wrong_tests 13, expects_own_wrong_answer 7, cut_off 3, unclear 2 |
| Perfect detector | 30.7% | 16.4% | not_defined 4341, cut_off 877, does_not_compile 67, disabled 38, real_tests 19, wrong_tests 6, unclear 4, broken_test 3 |
| Probe | 4.1% | 2.6% | not_defined 5156, cut_off 139, does_not_compile 60 |
| AI judge | 29.0% | 19.0% | not_defined 3624, cut_off 1018, does_not_compile 615, no_code 39, disabled 22, real_tests 19, unclear 9, broken_test 5, wrong_tests 4 |
