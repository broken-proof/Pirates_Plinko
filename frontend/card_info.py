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
        "If your coin lands in a barrel you didn't flag, you still haul in 3 extra coins.",
        "Even the best captains fall overboard. The clever ones string a net below the rail first, and come up dripping, cursing, and three coins richer."),
    Card.FOURTH_FLAG: CardInfo("buff", "Common",
        "Plant 4 flags this turn instead of 3. All 4 on one barrel multiplies its gold by 3.5.",
        "Three flags make a claim. Four make an empire. Plant it deep, salute it proudly, and be long gone before anyone asks to see the deed."),
    Card.ARMOURED_SHIP: CardInfo("buff", "Rare",
        "Your opponent can't play a nerf this turn, so your aim and your winnings are safe.",
        "Let them fire till their powder runs dry. Every cannonball that bounces off this hull is one more for our own guns come morning."),
    Card.RUM: CardInfo("buff", "Rare",
        "Your flags pay more this turn: 1 flag on a barrel gives x2.5, 2 give x3, and 3 give x3.5.",
        "One sip and the coins look bigger. Two sips and they are bigger. By the bottom of the bottle, every barrel on deck is singing your name."),
    Card.DOUBLE_COIN: CardInfo("buff", "Legendary",
        "Drop two coins and collect both. Barnacles, Lightning Strike and Hijack only touch the first one.",
        "One for the captain, and one more for the captain. The crew asked about their share, and the crew is now swimming home."),
    Card.SECOND_CHANCE: CardInfo("buff", "Legendary",
        "Drop two coins from the same spot and keep the one that's worth more.",
        "The sea takes a thousand times and gives back once. So when the tide lays your coin at your boots, don't ask why. Throw it again."),

    #Nerfs
    Card.BARNACLES: CardInfo("nerf", "Common",
        "If your opponent lands in a barrel they flagged, they lose 3 coins from that drop.",
        "They come in the night, small and silent, and they never let go. By dawn the hull is crusted, the ship is slow, and the gold is lighter."),
    Card.CHOP_CHOP: CardInfo("nerf", "Common",
        "Choose one of your opponent's flags and cut it down before they drop.",
        "A fine flag, that. Tall, proud, snapping in the wind. Shame about the axe. Shame about the pole. Timber, captain."),
    Card.CURRENT: CardInfo("nerf", "Rare",
        "Push all your opponent's flags one barrel left or right. Flags at the edge stay on the board.",
        "The ocean does not forgive pirates, nor does it read their maps. It drags every claim where it pleases, and it laughs in the dark while it pulls."),
    Card.LIGHTNING_STRIKE: CardInfo("nerf", "Rare",
        "Pick a barrel. If your opponent lands there, they lose half their coins and cards. A single card is lost.",
        "The clouds went black, the crew went quiet, and the sky picked a side. When the smoke cleared, half the treasure was ash upon the water."),
    Card.HIJACK: CardInfo("nerf", "Legendary",
        "Steal half the coins and cards from your opponent's drop. If they won a single card, it's lost at sea.",
        "Black sails at midnight, and not a lantern lit. We'll be aboard before the bell rings. What's yours is ours, friend. Well, half of it."),
    Card.WHIRLPOOL: CardInfo("nerf", "Legendary",
        "Your opponent's drop spot becomes random, but their flags stay where they planted them.",
        "Round and round she goes, with nobody at the wheel. Maps can't help you here, nor prayers. Hold tight and see where the deep spits you out."),
}
