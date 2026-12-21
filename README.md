# Grounded

Check short English support answers against a policy, one claim at a time.
Python 3.9+ with the standard library is enough. Everything runs locally.

## Run

From the repository directory, try this single command in Bash or Zsh.

```sh
python3 main.py --reference <(echo 'Shipping is free. Refunds take up to 5 days. Exchanges take 7 days.') --answer <(echo 'Shipping is free. Refunds take 5 days. Exchanges take 9 days.')
```

For your own UTF-8 files, use `python3 main.py --reference policy.txt --answer answer.txt`.
Running `python3 main.py` alone runs completed pairs in `examples.py`.
Run the tests with `python3 -m unittest -v`.

## How to read a verdict

- **SUPPORTED** requires the same ordered tokens as a policy sentence after
  normalization. The checker ignores case and most punctuation, expands a few
  contractions and treats “may” and “can” as equivalent.
- **UNSUPPORTED** means the checker couldn't verify the claim. If the closest
  sentence includes a recognized condition the answer drops, the reason names it.
  This check takes precedence over numeric conflicts.
- **CONTRADICTED** requires matching surrounding words with a single changed
  whole number or a directly inserted or removed “not” after a recognized verb.
  A different subject or unit prevents that verdict.

The checker splits at sentence boundaries, newlines, semicolons and some simple
conjunctions. It uses Python's SequenceMatcher to find a nearby sentence.
For retrieval it also compares the text with known conditions removed so a
long condition won't hide a short match. A similarity below 0.5 is treated as
no close match. Similarity alone can never establish support.

## Where it can go wrong

A word list won't catch every condition. An unfamiliar restriction may get
a generic explanation. Equivalent paraphrases such as “a fortnight” and
“14 days” can fail. The number rule skips common bounds and multiple numbers, so it can miss
real conflicts involving deadlines. Compound claims can also be missed.

The checker misses exceptions stated in a separate sentence. For example,
if the policy says “Shipping is free. Oversized items are excluded.” the
checker marks “Shipping is free.” as supported because it matches the first
sentence without applying the exception.

The checker evaluates only what
the answer says and does not check for facts it should have included.

I'd improve numeric comparisons first by distinguishing exact values from
upper and lower bounds and testing compatible ranges.
