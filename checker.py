"""Conservative, sentence-level checks for short English policies."""
import re
from dataclasses import dataclass
from difflib import SequenceMatcher


@dataclass(frozen=True)
class Result:
    claim: str
    verdict: str
    evidence: str
    reason: str


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if s.strip()]


def claims(text):
    for sentence in sentences(text):
        # Avoid turning "if X and Y" into an unconditional second claim.
        if re.search(r"\b(if|unless|only|when)\b", sentence, re.I):
            yield sentence
        else:
            yield from re.split(r",?\s+(?:but|and)\s+(?=\w+\s+(?:is|are|can|may|take|takes|cost|costs)\b)",
                                sentence, flags=re.I)


def tokens(text):
    text = text.lower().replace("’", "'").replace("cannot", "can not").replace("can't", "can not")
    text = text.replace("n't", " not")
    return ["can" if w == "may" else w for w in
            re.findall(r"\d+(?:[.,]\d+)*|\w+|[%$€£+<>/-]", text)]


CONDITION = re.compile(
    r"\b(?:if|unless|when)\b[^,;.!?]*|\b(?:only|unopened|up to|at least|at most|within)\b",
    re.I,
)


def missing_condition(sentence, claim_words):
    # Keep the actual wording for the explanation, including the clause body.
    for match in CONDITION.finditer(sentence):
        phrase = match.group().strip()
        words = tokens(phrase)
        if not any(claim_words[i:i + len(words)] == words for i in range(len(claim_words))):
            return phrase


def conflict(reference, answer):
    # Require identical surrounding words, including units and qualifiers.
    bounds = {"within", "under", "over", "least", "most", "to", "before", "after", "<", ">"}
    if (len(reference) == len(answer) and len(reference) >= 3
            and not bounds.intersection(reference)
            and sum(w.isdecimal() for w in reference) == 1):
        changes = [(a, b) for a, b in zip(reference, answer) if a != b]
        if len(changes) == 1:
            old, new = changes[0]
            if (old.isdecimal() and new.isdecimal() and old.lstrip("0") != new.lstrip("0")
                    and any(w.isalpha() for w in reference[:reference.index(old)])):
                return f"Policy says {old}, answer says {new}."

    for negative, positive in [(reference, answer), (answer, reference)]:
        if negative.count("not") == 1 and "not" not in positive:
            i = negative.index("not")
            if (1 < i < len(negative) - 1 and negative[i + 1] != "only" and negative[i - 1] in
                    {"is", "are", "can", "will", "do", "does"} and
                    negative[:i] + negative[i + 1:] == positive):
                return "Negation reverses the policy."


def evaluate(claim, policy):
    words = tokens(claim)
    best = None
    best_score = 0
    for sentence, source in policy:
        if not source:
            continue
        if words == source:
            return Result(claim, "SUPPORTED", sentence, "Matches the policy.")
        score = SequenceMatcher(None, source, words).ratio()
        # A long condition can dominate the score. Compare the main clause
        # for retrieval only. Support always requires the full policy text.
        if CONDITION.search(sentence):
            core = tokens(CONDITION.sub(" ", sentence))
            score = max(score, SequenceMatcher(None, core, words).ratio())
        if score > best_score:
            best_score = score
            best = sentence, source

    if best_score < 0.5:
        return Result(claim, "UNSUPPORTED", "", "No close policy match.")

    sentence, source = best
    missing = missing_condition(sentence, words)
    if missing:
        return Result(claim, "UNSUPPORTED", sentence, f'Missing condition: "{missing}".')
    reason = conflict(source, words)
    if reason:
        return Result(claim, "CONTRADICTED", sentence, reason)
    return Result(claim, "UNSUPPORTED", sentence, "Policy does not establish this wording.")


def check(reference, answer):
    policy = [(s, tokens(s)) for s in sentences(reference)]
    return [evaluate(claim, policy) for claim in claims(answer)]
