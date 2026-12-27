"""
SmashRL - Pannes de Ryujinx
===========================
Nuit du 2026-12-22 : l'écran s'est déconnecté, les deux Ryujinx ont planté,
et l'entraînement a perdu 10 min avant de s'arrêter sur « mod introuvable ».
"""


class JeuPerdu(RuntimeError):
    """Le Ryujinx d'un env a planté ou a été fermé pendant l'entraînement."""

    def __init__(self, instance_id: int):
        self.instance_id = instance_id
        super().__init__(
            f"Ryujinx (instance {instance_id}) a planté ou a été fermé. "
            "Le jeu n'est pas relancé automatiquement : il resterait au menu."
        )
