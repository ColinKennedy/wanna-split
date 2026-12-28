# Can a reviewer tell what moves?

Two AI readers each saw four reports from the 0.1.2 CLI. Each reader
received two `--style caller` reports and two with `--show-source` added.
They saw opposite formats for each case, without the other report or
the original file. We asked for the exact ranges and the location of
two decisions per function, with an expression to support each answer.
Readers answered “unknown” when the report lacked evidence.

Both formats gave the correct 11 ranges. With source, readers located
all five decisions inside the proposed helpers. The plain reports gave
enough information to locate none of those five. Neither format showed
the three decisions that stay in the caller. **Open the surrounding
function to check what the caller still explains.**

| Case | Decisions visible in the preview | Decisions left in the caller | Bytes, caller → preview |
| --- | --- | --- | ---: |
| [Booking](../cases/booking/source.py) | Reject overlapping slots | Choose the minimum available room | 572 → 1,555 |
| [Shipping](../cases/shipping/source.py) | Round weight up | Enforce the minimum charge | 551 → 1,934 |
| [Dependencies](../cases/dependencies/source.py) | Reject invalid directories and skip modules with no file path | | 721 → 2,440 |
| [Alerts](../cases/alerts/source.py) | Skip duplicate event IDs | Return early on an empty batch of messages | 623 → 2,181 |

For each fixture at [99f7638](https://github.com/ColinKennedy/wanna-split/tree/99f763835f43a1bbdb0e42fb6badb8c17c24cb35/experiments/cases),
run these commands in its directory and capture stdout as UTF-8.
The combined reports grew from 45 lines (2,467 bytes) to 146 lines
(8,110 bytes). The path spelling affects padding and layout.

```sh
wanna-split --style caller source.py
wanna-split --style caller --show-source source.py
```

This checks what readers could verify from these four examples.
It does not measure whether a rewrite improved or whether people
reviewed the code faster.
