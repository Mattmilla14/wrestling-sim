import random
from typing import Optional
import utils


def seed_rng(seed: Optional[int] = None) -> random.Random:
    if seed is None:
        seed = random.randrange(2 ** 30)
    return random.Random(seed)


def generate_random_wrestler(rng: random.Random,
                             template_style: Optional[str] = None,
                             scale_from_player: Optional[object] = None) -> object:
    from nearfall import Wrestler

    style_choices = ["Brawler", "High-Flyer", "Technical", "Powerhouse", "Submission"]
    style = template_style or rng.choice(style_choices)
    name = utils.generate_name(rng)
    signature = f"{name} Special"
    finisher = f"{name} Finish"

    # base stats by style
    presets = {
        "Brawler": (8, 12, 10, 9),
        "High-Flyer": (14, 8, 10, 11),
        "Technical": (10, 9, 14, 10),
        "Powerhouse": (7, 15, 9, 8),
        "Submission": (9, 10, 13, 9),
    }
    base = presets.get(style, (10, 10, 10, 10))

    # scale from player if provided
    if scale_from_player is not None:
        avg = (scale_from_player.agility + scale_from_player.strength + scale_from_player.technique + scale_from_player.charisma) / 4
        modifier = 0
        if avg > 12:
            modifier = 1
        elif avg < 9:
            modifier = -1
        agility = utils.clamp(base[0] + modifier + rng.randint(-2, 2), 1, 20)
        strength = utils.clamp(base[1] + modifier + rng.randint(-2, 2), 1, 20)
        technique = utils.clamp(base[2] + modifier + rng.randint(-2, 2), 1, 20)
        charisma = utils.clamp(base[3] + modifier + rng.randint(-2, 2), 1, 20)
    else:
        agility = utils.clamp(base[0] + rng.randint(-2, 2), 1, 20)
        strength = utils.clamp(base[1] + rng.randint(-2, 2), 1, 20)
        technique = utils.clamp(base[2] + rng.randint(-2, 2), 1, 20)
        charisma = utils.clamp(base[3] + rng.randint(-2, 2), 1, 20)

    w = Wrestler(name=name,
                 style=style,
                 signature_move=signature,
                 finishing_move=finisher,
                 alignment=rng.choice(["Face", "Heel"]))
    w.health = 100
    w.stamina = 100
    w.agility = agility
    w.strength = strength
    w.technique = technique
    w.charisma = charisma
    w.momentum = 0
    w.body_position = rng.choice(["head", "torso", "legs", "back"])
    return w


def choose_actor_for_turn(player, enemy, rng: random.Random):
    # momentum helps actor act
    diff = player.momentum - enemy.momentum
    prob = 0.5 + diff / 100.0
    prob = max(0.1, min(0.9, prob))
    return player if rng.random() < prob else enemy


def choose_action(actor, opponent, rng: random.Random):
    # possible actions: basic, grapple, high_risk, signature (if momentum), finisher (if threshold)
    actions = ["basic", "grapple", "high_risk"]
    if actor.momentum >= 8:
        actions.append("signature")
    if opponent.health <= 25:
        actions.append("finisher")
    choice = rng.choice(actions)
    move_name = None
    if choice == "basic":
        move_name = "quick strike"
    elif choice == "grapple":
        move_name = "takedown"
    elif choice == "high_risk":
        move_name = "top-rope maneuver"
    elif choice == "signature":
        move_name = actor.signature_move
    elif choice == "finisher":
        move_name = actor.finishing_move
    return {"type": choice, "move": move_name}


def resolve_action(action: dict, actor, opponent, rng: random.Random) -> dict:
    # compute skill and defense
    actor_skill = (0.4 * actor.technique + 0.3 * actor.agility + 0.3 * actor.strength) / 20.0
    opp_def = (0.5 * opponent.technique + 0.3 * opponent.agility) / 20.0
    raw = 0.35 + 0.4 * (actor_skill - opp_def) + 0.01 * actor.momentum
    raw = max(0.05, min(0.95, raw))
    success = rng.random() < raw

    base_ranges = {
        "basic": (6, 12),
        "grapple": (8, 16),
        "high_risk": (12, 24),
        "signature": (18, 30),
        "finisher": (30, 60),
    }
    t = action.get("type")
    low, high = base_ranges.get(t, (6, 12))
    damage = 0
    momentum_change = 0
    if success:
        damage = int(rng.randint(low, high) * (1 + 0.02 * (actor.strength - 10)))
        stamina_cost = max(1, int(damage * 0.25))
        actor.stamina = max(0, actor.stamina - stamina_cost)
        opponent.health = max(0, opponent.health - damage)
        momentum_change = int(damage / 4) + 2
        actor.momentum += momentum_change
        opponent.momentum -= int(momentum_change / 2)
    else:
        # failed move costs stamina
        stamina_cost = 5
        actor.stamina = max(0, actor.stamina - stamina_cost)
        actor.momentum = max(-50, actor.momentum - 3)
        opponent.momentum = min(50, opponent.momentum + 2)

    # finisher special
    method = None
    if t == "finisher" and success:
        opponent.health = 0
        method = "Finisher"
    elif opponent.health <= 0:
        method = "Pinfall"

    return {
        "actor": actor.name,
        "move": action.get("move"),
        "type": t,
        "damage": damage,
        "success": success,
        "actor_health": actor.health,
        "opponent_health": opponent.health,
        "momentum_change": momentum_change,
        "method": method,
    }


def check_victory_conditions(player, enemy, turn_count: int, max_turns: int):
    if player.health <= 0:
        return {"winner": enemy.name, "method": "Pinfall"}
    if enemy.health <= 0:
        return {"winner": player.name, "method": "Pinfall"}
    if turn_count >= max_turns:
        # Judge's decision: higher health + momentum wins
        p_score = player.health + player.momentum
        e_score = enemy.health + enemy.momentum
        if p_score >= e_score:
            return {"winner": player.name, "method": "Decision"}
        else:
            return {"winner": enemy.name, "method": "Decision"}
    return None


def simulate_match(player, enemy, rng: random.Random, max_turns: int = 60) -> dict:
    timeline = []
    for turn in range(1, max_turns + 1):
        actor = choose_actor_for_turn(player, enemy, rng)
        opponent = enemy if actor is player else player
        action = choose_action(actor, opponent, rng)
        event = resolve_action(action, actor, opponent, rng)
        timeline.append(event)

        # check for immediate victory
        if event.get("method"):
            winner = actor.name
            return {"timeline": timeline, "winner_name": winner, "method": event.get("method"), "turns": turn}

        # check other termination conditions
        result = check_victory_conditions(player, enemy, turn, max_turns)
        if result:
            return {"timeline": timeline, "winner_name": result["winner"], "method": result["method"], "turns": turn}

        # small momentum decay
        if turn % 2 == 0:
            if player.momentum > 0:
                player.momentum -= 1
            elif player.momentum < 0:
                player.momentum += 1
            if enemy.momentum > 0:
                enemy.momentum -= 1
            elif enemy.momentum < 0:
                enemy.momentum += 1

    # reached max turns without decision earlier
    result = check_victory_conditions(player, enemy, max_turns, max_turns)
    return {"timeline": timeline, "winner_name": result["winner"], "method": result["method"], "turns": max_turns}
