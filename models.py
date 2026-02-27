class Fighter:
    def __init__(self, name, nickname=None, height=None, weight=None, reach=None, stance=None, dob=None):
        self.name = name
        self.nickname = nickname
        self.height = height
        self.weight = weight
        self.reach = reach
        self.stance = stance
        self.dob = dob
        self.record = None

        # Career stats
        self.slpm = 0.0  # Significant Strikes Landed per Minute
        self.str_acc = 0.0  # Significant Striking Accuracy
        self.sapm = 0.0  # Significant Strikes Absorbed per Minute
        self.str_def = 0.0  # Significant Strike Defense
        self.td_avg = 0.0  # Average Takedowns Landed per 15 minutes
        self.td_acc = 0.0  # Takedown Accuracy
        self.td_def = 0.0  # Takedown Defense
        self.sub_avg = 0.0  # Average Submissions Attempted per 15 minutes

    def __str__(self):
        return f"{self.name} '{self.nickname}' ({self.record})" if self.nickname else f"{self.name} ({self.record})"
