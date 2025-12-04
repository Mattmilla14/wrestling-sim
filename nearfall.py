import random
import json
import time
from typing import Optional
from utils import clamp, generate_name, save_records, load_records
import wrestling_sim
import narration
from wrestlers import Wrestler

# let's get ready to rumble

#This function validates user input against a list of choices
def validate_choice(value: str, choices: list, default: Optional[str] = None) -> str:
    if not value and default is not None:
        return default
    v = value.strip()
    for c in choices:
        if v.lower() == c.lower():
            return c
    raise ValueError(f"Invalid choice '{value}'. valid: {choices}")

#This function should allow for manual stat allocation
def prompt_stats_manual(points: int = 40):
    print(f"You have {points} points to distribute across Agility, Strength, Technique, Charisma.")
    stats = {}
    remaining = points
    for stat in ["agility", "strength", "technique", "charisma"]:
        while remaining > 0:
            try:
                val = input(f"Allocate points to {stat} (1-20, remaining {remaining}): ").strip()
                if val == "":
                    print("Please enter a number.")
                    continue
                n = int(val)
                if n < 1 or n > 20:
                    print("Value must be between 1 and 20.")
                    continue
                if n > remaining:
                    print("Not enough points remaining.")
                    continue
                stats[stat] = n
                remaining -= n
                break
            except ValueError:
                print("Please enter an integer.")
    if remaining > 0:
        print(f"{remaining} unspent points will be ignored.")
    return stats

#This function should assign user-defined wrestler attributes
def create_wrestler_from_input(rng: random.Random) -> Wrestler:
    print("\n-- Create your wrestler --")
    name = input("Name: ").strip() or generate_name(rng)
    alignment = validate_choice(input("Alignment [Face/Heel/Tweener] (default Face): "), ["Face", "Heel", "Tweener"], "Face")
    styles = ["Brawler", "High-Flyer", "Technical", "Powerhouse", "Submission"]
    style = validate_choice(input(f"Style {styles} (default Brawler): "), styles, "Brawler")
    signature_move = input("Signature move (press Enter for default): ").strip() or f"{name}'s Strike"
    finishing_move = input("Finishing move (press Enter for default): ").strip() or f"{name} Special"

    #pick a random actor body position for narration purposes
    body_position = rng.choice(["knee", "head", "torso", "back", "leg", "arm"])

    # manual allocation option
    manual = input("Allocate stats manually? (y/N): ").strip().lower()
    if manual == "y":
        stats = prompt_stats_manual(points=40)
        agility = stats.get("agility", 10)
        strength = stats.get("strength", 10)
        technique = stats.get("technique", 10)
        charisma = stats.get("charisma", 10)
    else:
        # style-derived defaults with slight RNG variation
        presets = {
            "Brawler": (8, 12, 10, 9),
            "High-Flyer": (14, 8, 10, 11),
            "Technical": (10, 9, 14, 10),
            "Powerhouse": (7, 15, 9, 8),
            "Submission": (9, 10, 13, 9),
        }
        base = presets.get(style, (10, 10, 10, 10))
        agility = clamp(base[0] + rng.randint(-2, 2), 1, 20)
        strength = clamp(base[1] + rng.randint(-2, 2), 1, 20)
        technique = clamp(base[2] + rng.randint(-2, 2), 1, 20)
        charisma = clamp(base[3] + rng.randint(-2, 2), 1, 20)

    w = Wrestler(name=name,
                 style=style,
                 signature_move=signature_move,
                 finishing_move=finishing_move,
                 alignment=alignment,
                 momentum=0,
                 body_position=body_position,
                 wins=0,
                 losses=0,
                 health=100,
                 stamina=100,
                 agility=agility,
                 strength=strength,
                 technique=technique,
                 charisma=charisma)
    return w

#This function should format wrestler information to be displayed
def format_wrestler_line(w: Wrestler) -> str:
    return f"{w.name} ({w.alignment}) - Style: {w.style} | HP:{w.health} STA:{w.stamina} AGI:{w.agility} STR:{w.strength} TEC:{w.technique} CHA:{w.charisma}"

#This function should run the main program loop
def main():
    print("Welcome to Nearfall: Wrestling Simulator!")
    seed_input = input("Enter integer seed for reproducible matches (or blank for random): ").strip()
    seed = None
    try:
        if seed_input != "":
            seed = int(seed_input)
    except ValueError:
        print("Invalid seed; proceeding with random seed.")
        seed = None

    rng = wrestling_sim.seed_rng(seed)

    player = create_wrestler_from_input(rng)
    print("\nYour wrestler:")
    print(format_wrestler_line(player))

    # generate opponent scaled to player's average
    enemy = wrestling_sim.generate_random_wrestler(rng, template_style=None, scale_from_player=player)
    print("\nYour opponent:")
    print(format_wrestler_line(enemy))

    input("Press Enter to start the match...")

    result = wrestling_sim.simulate_match(player, enemy, rng, max_turns=60)

    # narrate timeline
    print("\n-- Match Narrative --\n")
    for i, ev in enumerate(result.get("timeline", []), start=1):
        # determine actor/opponent objects
        actor = player if ev.get("actor") == player.name else enemy
        opponent = enemy if actor is player else player
        text = narration.narrate_event(ev, actor, opponent, rng)
        print(f"{i}. {text}")
        time.sleep(1)

    # This function should display the match summary and update records accordingly
    summary = narration.narrate_match_summary(result)
    print("\n" + summary)

    # persist records
    if result.get("winner_name"):
        winner_name = result["winner_name"]
        if winner_name == player.name:
            player.wins += 1
            enemy.losses += 1
        else:
            enemy.wins += 1
            player.losses += 1
        save_records([player, enemy])

    print("\nThanks for playing!")


if __name__ == "__main__":
    main()

