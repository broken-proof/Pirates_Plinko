from dataclasses import dataclass

from backend.player import Card

#Text shown on the large card
@dataclass
class CardInfo:
    kind: str # "buff" or "nerf"
    tier: str
    effect: str
    line: str # Pirate saying

CARD_INFO = {
    #Buffs
    Card.SAFETY_NET: CardInfo("buff", "Common",
        "+3 coins if you miss all your flags.",
        "Even the best captains fall overboard."),
    Card.FOURTH_FLAG: CardInfo("buff", "Common",
        "Plant 4 flags instead of 3.",
        "Claim it first. Argue about it later."),
    Card.ARMOURED_SHIP: CardInfo("buff", "Rare",
        "Your opponent can't play a nerf this turn.",
        "Let them fire. We'll keep the cannonballs."),
    Card.RUM: CardInfo("buff", "Rare",
        "Flagged barrels move up one multiplier level, up to x3.5.",
        "Everything looks bigger after a barrel of rum."),
    Card.DOUBLE_COIN: CardInfo("buff", "Legendary",
        "Drop two coins and collect both.",
        "One for the captain, and one more for the captain."),
    Card.SECOND_CHANCE: CardInfo("buff", "Legendary",
        "Drop twice and keep the drop worth more coins.",
        "The sea rarely gives twice. Take it."),

    #Nerfs
    Card.BARNACLES: CardInfo("nerf", "Common",
        "Your opponent loses 3 coins if they land on a flag.",
        "Small, stubborn, and terribly expensive."),
    Card.CHOP_CHOP: CardInfo("nerf", "Common",
        "Remove one of your opponent's flags.",
        "Nice flag. Shame about the pole."),
    Card.CURRENT: CardInfo("nerf", "Rare",
        "Push all your opponent's flags one barrel left or right.",
        "The ocean does not forgive pirates."),
    Card.LIGHTNING_STRIKE: CardInfo("nerf", "Rare",
        "Pick a barrel. Landing there halves your opponent's winnings.",
        "The sky has picked a side."),
    Card.HIJACK: CardInfo("nerf", "Legendary",
        "Steal half of your opponent's winnings.",
        "What's yours is mine. Well, half of it."),
    Card.WHIRLPOOL: CardInfo("nerf", "Legendary",
        "Your opponent's drop spot becomes random.",
        "Round and round, and nobody's steering."),
}
