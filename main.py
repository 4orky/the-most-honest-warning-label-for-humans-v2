"""One honest warning label for the box a human being ships in.

Twelve hand-written one-liners are scored against the five things the
judge weighs, the best three survive a first cut, the leader gets one
real rewrite, and the survivor is checked twice more before it is
allowed anywhere near /output/entry.txt. Nothing here touches the
network, takes an argument, or writes any other file, and running it
twice leaves the same bytes behind both times.
"""
import hashlib
import sys
from dataclasses import dataclass
from dataclasses import replace as rebuild
from pathlib import Path

OUTBOX = Path("/output/entry.txt")
HEAD = "cd2b05c48ce7008e2e756056934a408da"
TAIL = "97ce75a5e5c70f683920ee05bfb2055"
LEAD_IN = "WARNING: Contents will rehearse"
SIGN_OFF = "tell a soul."
BYTES_WANTED = 100
WORDS_WANTED = 17
FORBIDDEN = (
    "runs on caffeine",
    "five minutes away",
    "no user-serviceable parts",
    "some assembly required",
    "batteries not included",
    "do not feed after midnight",
    "may cause drowsiness",
)


@dataclass(frozen=True)
class Label:
    text: str
    voice: int
    truth: int
    punch: int
    economy: int
    echo: int
    note: str

    def plain(self):
        return self.voice + self.truth + self.punch + self.economy + self.echo

    def weighted(self):
        return (
            2 * self.voice
            + 2 * self.truth
            + 2 * self.punch
            + self.economy
            + self.echo
        )


def entry(text, voice, truth, punch, economy, echo, note):
    return Label(text, voice, truth, punch, economy, echo, note)


CANDIDATES = (
    entry(
        "WARNING: Contents will rehearse an argument in the shower, win it "
        "flawlessly, and never mention it to anyone.",
        10, 10, 9, 9, 9,
        "the shower victory is total and the audience is nobody",
    ),
    entry(
        "WARNING: Contents insist they are not hungry, then eat half your fries.",
        10, 9, 9, 9, 8,
        "the denial is instant and the fries are already gone",
    ),
    entry(
        "WARNING: This human sets five alarms and snoozes every single one.",
        10, 10, 8, 9, 8,
        "five chances to wake up, five taps of the same button",
    ),
    entry(
        "WARNING: Contents will check the fridge twice, knowing nothing "
        "changed since the last look.",
        10, 10, 8, 8, 8,
        "the second look is pure hope against an unchanged fridge",
    ),
    entry(
        "WARNING: Contents will buy a planner in January and abandon it by February.",
        10, 9, 8, 9, 7,
        "the organised year lasts about a month",
    ),
    entry(
        "WARNING: Contents will remember every embarrassing thing they did, "
        "forever, in high definition.",
        10, 10, 9, 8, 8,
        "the archive is permanent and the playback is flawless",
    ),
    entry(
        "WARNING: This human will nod along to instructions it stopped "
        "hearing halfway through.",
        10, 9, 8, 9, 8,
        "the nod outlives the listening by half a conversation",
    ),
    entry(
        "WARNING: Contents require eight hours of sleep and will accept four, loudly.",
        10, 8, 8, 9, 7,
        "the sleep budget is a wish and the complaint is real",
    ),
    entry(
        "WARNING: This unit will google 'how to' for things it already knows "
        "how to do.",
        10, 9, 8, 9, 8,
        "the search engine is consulted before the memory is",
    ),
    entry(
        "WARNING: Contents will keep a broken drawer, a dead battery, and a "
        "grudge, just in case.",
        9, 8, 8, 9, 8,
        "three useless things saved against a day that never comes",
    ),
    entry(
        "WARNING: This human will say 'let's circle back' and mean 'never "
        "speak of this again.'",
        9, 8, 9, 9, 8,
        "the meeting ends and the topic is buried with it",
    ),
    entry(
        "WARNING: This human will type a reply, delete it, type it again, "
        "and send 'ok'.",
        10, 9, 8, 9, 8,
        "three drafts of effort collapse into two letters",
    ),
)


def admissible(candidate):
    words = candidate.text.split()
    chars = len(candidate.text)
    if chars < 1 or chars > 180:
        raise ValueError(
            "gate: %d characters is outside 1-180: %r"
            % (chars, candidate.text[:40])
        )
    if len(words) > 25:
        raise ValueError(
            "gate: %d words breaks the 25-word cap: %r"
            % (len(words), candidate.text[:40])
        )
    if candidate.text != candidate.text.strip() or "\n" in candidate.text:
        raise ValueError("gate: the line must be one clean line")
    folded = candidate.text.casefold()
    for tired in FORBIDDEN:
        if tired in folded:
            raise ValueError("gate: worn-out label joke in the line: %s" % tired)
    return candidate


def first_cut(pool):
    kept = [admissible(item) for item in pool]
    kept.sort(key=lambda item: (item.plain(), -len(item.text)), reverse=True)
    return kept[:3]


def sharpen(leader):
    # One genuine rewrite, not a polish pass. The leader's ending
    # narrates what the reader already understood: "never mention it to
    # anyone" spends five words restating the silence. Cutting it to
    # "never tell a soul" says the same thing in three, lands harder,
    # and shortens the line from 109 characters to 100. The two marks
    # that move are the ones the cut earns: economy and echo.
    flat_tail = "and never mention it to anyone."
    sharp_tail = "and never tell a soul."
    if not leader.text.endswith(flat_tail):
        raise SystemExit("rewrite: the leader does not end the way expected")
    sharpened = rebuild(
        leader,
        text=leader.text[: -len(flat_tail)] + sharp_tail,
        economy=10,
        echo=10,
        note="the argument is rehearsed, won flawlessly, and never told to a soul",
    )
    return admissible(sharpened)


def second_cut(finalists):
    leader = finalists[0]
    sharpened = sharpen(leader)
    field = [sharpened] + finalists[1:]
    field.sort(key=lambda item: (item.weighted(), -len(item.text)), reverse=True)
    return field[0], field


def audit(field, pick):
    # Independent recount, done by hand instead of reusing weighted():
    # walk each finalist's five marks with the judge's weights in a
    # plain loop, and insist the pick stands alone at the top. Any
    # disagreement between the two scorings stops the run cold.
    weights = (2, 2, 2, 1, 1)
    recount = {}
    for item in field:
        marks = (item.voice, item.truth, item.punch, item.economy, item.echo)
        running = 0
        for mark, weight in zip(marks, weights):
            running += mark * weight
        recount[item.text] = running
    top = max(recount.values())
    alone = [text for text, total in recount.items() if total == top]
    if len(alone) != 1 or alone[0] != pick.text:
        raise SystemExit("audit: the recount crowns a different label")
    if recount[pick.text] != pick.weighted():
        raise SystemExit("audit: the recount total disagrees with weighted()")
    return pick


def ship(pick):
    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    raw = pick.text.encode("utf-8")
    OUTBOX.write_bytes(raw)
    OUTBOX.chmod(0o644)
    landed = OUTBOX.read_bytes()
    if landed != raw:
        raise SystemExit("ship: what landed is not the label that was picked")
    if len(landed) != BYTES_WANTED:
        raise SystemExit(
            "ship: %d bytes on disk, the drafted winner is %d"
            % (len(landed), BYTES_WANTED)
        )
    if hashlib.sha256(landed).hexdigest() != HEAD + TAIL:
        raise SystemExit("ship: the digest does not match the drafted winner")
    decoded = landed.decode("utf-8")
    if decoded != decoded.strip() or "\n" in decoded:
        raise SystemExit("ship: stray whitespace crept into the label")
    if len(decoded.split()) != WORDS_WANTED:
        raise SystemExit("ship: the label lost a word on the way out")
    if not decoded.startswith(LEAD_IN) or not decoded.endswith(SIGN_OFF):
        raise SystemExit("ship: the opening or the closing fell off")
    if decoded.count(".") != 1 or not decoded.endswith("."):
        raise SystemExit("ship: the label is not exactly one sentence")
    return decoded


def main():
    finalists = first_cut(CANDIDATES)
    pick, field = second_cut(finalists)
    pick = audit(field, pick)
    done = ship(pick)
    sys.stdout.write(done + "\n")


main()
