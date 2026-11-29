class TennisGame:
    POINTS = {0: "Love", 1:"Fifteen", 2: "Thirty", 3:"Forty"}
    TIED_SCORES = ["Love-All", "Fifteen-All", "Thirty-All"]

    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.score_player1 = 0
        self.score_player2 = 0

    def won_point(self, player_name):
        if player_name == "player1":
            self.score_player1 = self.score_player1 + 1
        else:
            self.score_player2 = self.score_player2 + 1

    def get_score(self):
        result = ""

        if self.score_player1 == self.score_player2:
            if self.score_player1 > 2:
                result = "Deuce"
            else:
                result = self.TIED_SCORES[self.score_player1]

        elif self.score_player1 >= 4 or self.score_player2 >= 4:
            score_difference = self.score_player1 - self. score_player2

            if score_difference == 1:
                result = "Advantage player1"
            elif score_difference == -1:
                result = "Advantage player2"
            elif score_difference >= 2:
                result = "Win for player1"
            else:
                result = "Win for player2"
        else:
            result = f"{self.POINTS[self.score_player1]}-{self.POINTS[self.score_player2]}"

        return result

