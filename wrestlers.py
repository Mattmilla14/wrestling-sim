class Wrestler:
    def __init__(self,
                 name: str,
                 style: str,
                 signature_move: str,
                 finishing_move: str,
                 alignment: str = "Face",
                 momentum: int = 0,
                 body_position: str = "",
                 wins: int = 0,
                 losses: int = 0,
                 health: int = 100,
                 stamina: int = 100,
                 agility: int = 10,
                 strength: int = 10,
                 technique: int = 10,
                 charisma: int = 10):
        self.name = name
        self.style = style
        self.signature_move = signature_move
        self.finishing_move = finishing_move
        self.momentum = momentum
        self.body_position = body_position
        self.wins = wins
        self.losses = losses
        self.alignment = alignment
        self.health = health
        self.stamina = stamina
        self.agility = agility
        self.strength = strength
        self.technique = technique
        self.charisma = charisma