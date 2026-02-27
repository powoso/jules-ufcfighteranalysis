from models import Fighter

class FightAnalyzer:
    def compare_fighters(self, f1, f2):
        """
        Compares two fighters and returns a score and analysis.
        A positive score favors f1, negative favors f2.
        """
        score = 0
        analysis = []

        # 1. Striking Volume and Efficiency
        # SLpM (Significant Strikes Landed per Minute)
        slpm_diff = f1.slpm - f2.slpm
        score += slpm_diff * 1.5
        analysis.append(f"Striking Volume: {f1.name} lands {f1.slpm} vs {f2.name} lands {f2.slpm} (Diff: {slpm_diff:.2f})")

        # Str. Acc.
        acc_diff = (f1.str_acc - f2.str_acc) * 100
        score += acc_diff * 0.5
        analysis.append(f"Striking Accuracy: {f1.name} {f1.str_acc*100:.1f}% vs {f2.name} {f2.str_acc*100:.1f}% (Diff: {acc_diff:.1f}%)")

        # SApM (Significant Strikes Absorbed per Minute) - Lower is better
        sapm_diff = f2.sapm - f1.sapm  # Inverted because lower is better for f1
        score += sapm_diff * 1.5
        analysis.append(f"Defense (Absorbed): {f1.name} absorbs {f1.sapm} vs {f2.name} absorbs {f2.sapm} (Diff: {sapm_diff:.2f})")

        # Str. Def
        def_diff = (f1.str_def - f2.str_def) * 100
        score += def_diff * 0.5
        analysis.append(f"Defense (Evasion): {f1.name} {f1.str_def*100:.1f}% vs {f2.name} {f2.str_def*100:.1f}% (Diff: {def_diff:.1f}%)")

        # 2. Grappling
        # TD Avg.
        td_diff = f1.td_avg - f2.td_avg
        score += td_diff * 2.0
        analysis.append(f"Takedown Offense: {f1.name} avg {f1.td_avg} vs {f2.name} avg {f2.td_avg} (Diff: {td_diff:.2f})")

        # TD Def vs TD Offense Interaction
        # If f1 has high TD offense and f2 has low TD defense, big advantage f1
        f1_grappling_advantage = f1.td_avg * (1 - f2.td_def)
        f2_grappling_advantage = f2.td_avg * (1 - f1.td_def)
        grappling_net = f1_grappling_advantage - f2_grappling_advantage
        score += grappling_net * 5.0
        analysis.append(f"Grappling Threat: {f1.name} threat {f1_grappling_advantage:.2f} vs {f2.name} threat {f2_grappling_advantage:.2f} (Net: {grappling_net:.2f})")

        # Sub. Avg.
        sub_diff = f1.sub_avg - f2.sub_avg
        score += sub_diff * 1.0
        analysis.append(f"Submission Threat: {f1.name} avg {f1.sub_avg} vs {f2.name} avg {f2.sub_avg} (Diff: {sub_diff:.2f})")

        # 3. Physical Attributes (Reach)
        def parse_reach(r):
            if not r or r == '--': return 0
            return float(r.replace('"', ''))

        r1 = parse_reach(f1.reach)
        r2 = parse_reach(f2.reach)
        if r1 and r2:
            reach_diff = r1 - r2
            score += reach_diff * 0.5
            analysis.append(f"Reach: {f1.name} {r1}\" vs {f2.name} {r2}\" (Diff: {reach_diff}\")")

        # 4. Age (implied from DOB if available, otherwise ignore)
        # Assuming simple heuristic: older fighters might be at disadvantage if gap is large
        # Skipping complicated date parsing for now unless critical

        return score, analysis

    def predict_winner(self, f1, f2):
        score, analysis = self.compare_fighters(f1, f2)

        # Sigmoid-like probability mapping (very rough)
        # Score of 0 -> 50%
        # Score of +10 -> High confidence f1
        # Score of -10 -> High confidence f2

        import math
        try:
            probability = 1 / (1 + math.exp(-score / 5.0))
        except OverflowError:
            probability = 1.0 if score > 0 else 0.0

        winner = f1 if score > 0 else f2
        win_prob = probability if score > 0 else 1 - probability

        return {
            'winner': winner,
            'probability': win_prob,
            'score': score,
            'analysis': analysis
        }
