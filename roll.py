"""
FastMCP Dice Rolling Server for D&D and RPGs
"""

import random
from enum import Enum
from typing import Optional

from fastmcp import FastMCP

# Create server
mcp = FastMCP("Dice Roller")


class DamageType(str, Enum):
    """D&D 5e damage types"""

    ACID = "acid"
    BLUDGEONING = "bludgeoning"
    COLD = "cold"
    FIRE = "fire"
    FORCE = "force"
    LIGHTNING = "lightning"
    NECROTIC = "necrotic"
    PIERCING = "piercing"
    POISON = "poison"
    PSYCHIC = "psychic"
    RADIANT = "radiant"
    SLASHING = "slashing"
    THUNDER = "thunder"


class RollType(str, Enum):
    """Roll advantage/disadvantage types"""

    NORMAL = "normal"
    ADVANTAGE = "advantage"
    DISADVANTAGE = "disadvantage"


@mcp.tool
def roll_dice(
    dice_count: int,
    dice_type: int,
    modifier: int = 0,
    roll_type: str = "normal",
    damage_type: Optional[str] = None,
) -> str:
    """
    Roll dice for D&D and RPGs with advantage/disadvantage support.

    Args:
        dice_count: Number of dice to roll (e.g., 2 for 2d6)
        dice_type: Type of die (4, 6, 8, 10, 12, 20, 100)
        modifier: Modifier to add to the total (default: 0)
        roll_type: "normal", "advantage", or "disadvantage" (default: "normal")
        damage_type: Optional damage type (e.g., "fire", "piercing", "bludgeoning")

    Returns:
        Formatted string with roll results and total

    Examples:
        roll_dice(2, 6, 3) -> "2d6+3: [4, 5] = 12"
        roll_dice(1, 20, 0, "advantage") -> "1d20 (advantage): [15, 12] = 15"
        roll_dice(3, 6, 0, "normal", "fire") -> "3d6 fire: [3, 4, 6] = 13"
    """
    # Validate inputs
    if dice_count < 1:
        return "Error: dice_count must be at least 1"

    if dice_type not in [4, 6, 8, 10, 12, 20, 100]:
        return f"Error: dice_type must be one of 4, 6, 8, 10, 12, 20, 100 (got {dice_type})"

    # Normalize roll_type
    roll_type = roll_type.lower()
    if roll_type not in ["normal", "advantage", "disadvantage"]:
        return f"Error: roll_type must be 'normal', 'advantage', or 'disadvantage' (got {roll_type})"

    # Validate damage_type if provided
    if damage_type:
        damage_type = damage_type.lower()
        valid_damage_types = [dt.value for dt in DamageType]
        if damage_type not in valid_damage_types:
            return f"Error: damage_type must be one of {', '.join(valid_damage_types)} (got {damage_type})"

    # Handle advantage/disadvantage (only for single d20 rolls)
    if roll_type in ["advantage", "disadvantage"]:
        if dice_count != 1 or dice_type != 20:
            return (
                "Error: advantage/disadvantage only applies to single d20 rolls (1d20)"
            )

        # Roll twice
        roll1 = random.randint(1, dice_type)
        roll2 = random.randint(1, dice_type)
        rolls = [roll1, roll2]

        # Select appropriate roll
        if roll_type == "advantage":
            result = max(rolls)
        else:  # disadvantage
            result = min(rolls)

        total = result + modifier

        # Format output
        modifier_str = (
            f"+{modifier}" if modifier > 0 else f"{modifier}" if modifier < 0 else ""
        )
        damage_str = f" {damage_type}" if damage_type else ""

        return f"1d20{modifier_str} ({roll_type}){damage_str}: {rolls} = {result}{f' + {modifier}' if modifier else ''} = {total}"

    # Normal rolls
    rolls = [random.randint(1, dice_type) for _ in range(dice_count)]
    subtotal = sum(rolls)
    total = subtotal + modifier

    # Format output
    dice_notation = f"{dice_count}d{dice_type}"
    modifier_str = (
        f"+{modifier}" if modifier > 0 else f"{modifier}" if modifier < 0 else ""
    )
    damage_str = f" {damage_type}" if damage_type else ""
    modifier_display = (
        f" + {modifier}"
        if modifier > 0
        else f" - {abs(modifier)}" if modifier < 0 else ""
    )

    return f"{dice_notation}{modifier_str}{damage_str}: {rolls} = {subtotal}{modifier_display} = {total}"


@mcp.tool
def roll_stats() -> str:
    """
    Roll ability scores for a D&D character using the standard 4d6 drop lowest method.

    Rolls 6 sets of 4d6, dropping the lowest die in each set.

    Returns:
        Formatted string with all ability score rolls and their totals
    """
    stats = []
    details = []

    for i in range(6):
        # Roll 4d6
        rolls = sorted([random.randint(1, 6) for _ in range(4)], reverse=True)
        # Drop the lowest (last in sorted list)
        kept = rolls[:3]
        dropped = rolls[3]
        stat = sum(kept)

        stats.append(stat)
        details.append(f"  Roll {i+1}: {rolls} (drop {dropped}) = {stat}")

    stats_str = ", ".join(map(str, stats))
    total = sum(stats)
    avg = total / 6

    result = "D&D Ability Score Rolls (4d6 drop lowest):\n"
    result += "\n".join(details)
    result += f"\n\nScores: [{stats_str}]"
    result += f"\nTotal: {total}, Average: {avg:.1f}"

    return result


@mcp.tool
def roll_attack(
    attack_bonus: int,
    damage_dice_count: int,
    damage_dice_type: int,
    damage_bonus: int = 0,
    roll_type: str = "normal",
    damage_type: Optional[str] = None,
    critical_multiplier: int = 2,
) -> str:
    """
    Roll a complete D&D attack with attack roll and damage.

    Args:
        attack_bonus: Bonus to add to the attack roll (e.g., +5)
        damage_dice_count: Number of damage dice (e.g., 2 for 2d6)
        damage_dice_type: Type of damage die (4, 6, 8, 10, 12)
        damage_bonus: Bonus to add to damage (default: 0)
        roll_type: "normal", "advantage", or "disadvantage" (default: "normal")
        damage_type: Optional damage type (e.g., "fire", "slashing")
        critical_multiplier: Dice multiplier on crit (default: 2)

    Returns:
        Formatted string with attack roll and damage

    Example:
        roll_attack(5, 2, 6, 3, "advantage", "slashing")
    """
    # Roll attack
    roll_type = roll_type.lower()
    if roll_type == "advantage":
        roll1, roll2 = random.randint(1, 20), random.randint(1, 20)
        attack_roll = max(roll1, roll2)
        attack_rolls_display = f"[{roll1}, {roll2}]"
    elif roll_type == "disadvantage":
        roll1, roll2 = random.randint(1, 20), random.randint(1, 20)
        attack_roll = min(roll1, roll2)
        attack_rolls_display = f"[{roll1}, {roll2}]"
    else:
        attack_roll = random.randint(1, 20)
        attack_rolls_display = str(attack_roll)

    attack_total = attack_roll + attack_bonus

    # Check for crit/fumble
    is_crit = attack_roll == 20
    is_fumble = attack_roll == 1

    result = f"Attack Roll (1d20+{attack_bonus}"
    if roll_type != "normal":
        result += f", {roll_type}"
    result += f"): {attack_rolls_display}"
    if roll_type != "normal":
        result += f" = {attack_roll}"
    result += f" + {attack_bonus} = {attack_total}"

    if is_crit:
        result += " ⚔️ CRITICAL HIT! ⚔️"
    elif is_fumble:
        result += " 💀 CRITICAL MISS! 💀"

    # Roll damage
    if not is_fumble:
        dice_count = (
            damage_dice_count * critical_multiplier if is_crit else damage_dice_count
        )
        damage_rolls = [random.randint(1, damage_dice_type) for _ in range(dice_count)]
        damage_subtotal = sum(damage_rolls)
        damage_total = damage_subtotal + damage_bonus

        damage_notation = f"{dice_count}d{damage_dice_type}"
        if damage_bonus:
            damage_notation += (
                f"+{damage_bonus}" if damage_bonus > 0 else str(damage_bonus)
            )

        damage_str = f" {damage_type}" if damage_type else ""
        bonus_display = (
            f" + {damage_bonus}"
            if damage_bonus > 0
            else f" - {abs(damage_bonus)}" if damage_bonus < 0 else ""
        )

        result += f"\nDamage ({damage_notation}{damage_str}): {damage_rolls} = {damage_subtotal}{bonus_display} = {damage_total}"

        if is_crit:
            result += f" (critical: {damage_dice_count}d{damage_dice_type} × {critical_multiplier})"

    return result


@mcp.resource("roll://d20")
def roll_d20_resource() -> str:
    """Quick d20 roll"""
    result = random.randint(1, 20)
    return f"d20: {result}"


@mcp.resource("roll://stats")
def roll_stats_resource() -> str:
    """Quick ability score generation"""
    return roll_stats()
