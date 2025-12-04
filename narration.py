import random

TEMPLATES = {
    "success": [
        "{actor} lands a {move}!",
        "The crowd roars as {actor} hits a {move} on {opponent}!",
        "{actor} executes {move} cleanly; leaving {opponent} staggered.",
    ],
    "fail": [
        "{actor} tries {move} but misses, leaving their {body_position} exposed.",
        "{actor}'s {move} fizzles — {opponent} dodges and takes advantage.",
    ],
    "finisher": [
        "{actor} hits the finisher {move}! It's over.",
        "{actor} locks in {move} — the opponent can't escape and taps out!",
    ],
}


def narrate_event(event: dict, actor, opponent, rng: random.Random = None) -> str:
    if rng is None:
        rng = random
    t = event.get("type")
    if t == "finisher" and event.get("success"):
        template = rng.choice(TEMPLATES["finisher"])
        return template.format(actor=actor.name, move=event.get("move"), opponent=opponent.name)

    if event.get("success"):
        template = rng.choice(TEMPLATES["success"])
        return template.format(actor=actor.name, move=event.get("move"), damage=event.get("damage"), opponent=opponent.name)
    else:
        template = rng.choice(TEMPLATES["fail"])
        return template.format(actor=actor.name, move=event.get("move"), opponent=opponent.name, body_position=actor.body_position)


def narrate_match_summary(result: dict) -> str:
    winner = result.get("winner_name")
    method = result.get("method")
    turns = result.get("turns")
    return f"Match result: {winner} wins by {method} after {turns} turns."
