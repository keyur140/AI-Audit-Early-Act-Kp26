Dry-run cost estimate per experiment and model (USD before the safety factor 1.15; chosen plan 15.27 GBP of the 20 GBP cap).

| experiment   | model             |   calls | batch_api   |   input_tokens |   output_tokens |   usd |
|:-------------|:------------------|--------:|:------------|---------------:|----------------:|------:|
| J1           | claude-haiku-5-5  |     126 | True        |        2414916 |          756000 |  0.31 |
| J5           | claude-haiku-5-5  |      60 | False       |         353139 |          146100 |  0.11 |
| J1           | claude-sonnet-5-5 |     126 | True        |        2414916 |          756000 |  6.19 |
| J5           | claude-sonnet-5-5 |      60 | False       |         353139 |          146100 |  2.17 |
| J1           | claude-opus-5-5   |      42 | True        |         804972 |          252000 |  4.13 |
| J5           | claude-opus-5-5   |      60 | False       |         353139 |          146100 |  4.33 |
