"""The outcome of a turn: the columns of the `prompts` dataset that measure how cleanly it went (ADR 0011).

Both collectors fill them with the same names and the same meaning, and the D3 rules of both improvement
reports count loops with `loop_calls`, so the report and the «Eficacia por modelo» panel agree.

    turns             1, to count turns when grouping
    calls             finished tool calls in the turn (main thread and subagents)
    avoidable_errors  of them, failed for a reason that is not the user's decision
    loop_calls        calls repeated with the same arguments (see loop_calls)
    interrupted       1 when the user stopped the answer
    retried           1 when, besides, they wrote again within coach_rules.D9_QUICK_RETRY_MS
    rejected          1 when the user turned down a tool call or a plan
    clean             1 when none of the above went wrong (retried implies interrupted)

Only metadata goes in: statuses, error classes and argument hashes the indexes already keep. No text.
"""
from collections import Counter

# A call repeated this many times with the same arguments in one turn is a loop (rule D3)
LOOP_MIN_REPEATS = 3
# Error classes that mean the user said no
REJECTED_CLASSES = frozenset(("user_rejected", "plan_rejected"))
COLUMNS = ("turns", "calls", "avoidable_errors", "loop_calls", "interrupted", "retried", "rejected", "clean")


def loop_calls(arg_keys):
    """Extra calls in the groups of LOOP_MIN_REPEATS or more calls with the same arguments."""
    return sum(n - 1 for n in Counter(arg_keys).values() if n >= LOOP_MIN_REPEATS)


def turn(calls, avoidable_errors, loop_keys, interrupted, retried, rejected):
    """The outcome columns of one turn. `loop_keys`: the argument hashes of the calls that can loop."""
    loops = loop_calls(loop_keys)
    interrupted, rejected = bool(interrupted), bool(rejected)
    return {"turns": 1, "calls": calls, "avoidable_errors": avoidable_errors, "loop_calls": loops,
            "interrupted": int(interrupted), "retried": int(interrupted and bool(retried)), "rejected": int(rejected),
            "clean": int(not (avoidable_errors or loops or interrupted or rejected))}
