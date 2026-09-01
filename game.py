class Game:
    id_itr = 0

    def __init__ (self, length=5, repetition=True):
        self.length = length
        self.repetition = repetition
        self.rounds = 0
        self.score = [0, 0]
        self.scores = []
        self.guesses = []
        Game.id_itr += 1
        self.id = Game.id_itr
        # assumed number is generated in generate() method, so we don't need to set it here
        #  it is the number the other player has to guess, and it is generated randomly based on the length and repetition settings

    def set_number (self, assumed_number):
        while 10**(self.length-1) > assumed_number or assumed_number >= 10**(self.length):
            print ("ERR: Number must be at least " + str(10**(self.length-1)) + " and less than " + str(10**(self.length)))

        self.assumed_number = str(assumed_number)   

    def generate (self):
        import random
        if self.repetition:
            self.assumed_number = str(random.randint(10**(self.length-1), 10**(self.length)))
        else:
            digits = list(range(10))
            random.shuffle(digits)
            self.assumed_number = ''.join(map(str, digits[:self.length]))

    def guess (self, guess):
        self.rounds += 1
        score = self.get_score(guess)
        self.scores.append(score)
        self.guesses.append(guess)

        # print (f"Round {self.rounds}: Guess: {self.guesses[-1]}, Score: {self.scores[-1][0]} present, {self.scores[-1][1]} correct", end="\r")

        return score
    
    def get_score (self, guess):
        guess_number = int(guess)
        # if 10**(self.length-1) > guess_number or guess_number >= 10**(self.length):
            # print ("ERR: Number must be at least " + str(10**(self.length-1)) + " and less than " + str(10**(self.length)))

        guess = str(guess)
        self.score = [0, 0]
        number_str = self.assumed_number
        for i in range (self.length):
            if guess[i] in number_str:
                self.score[0] += 1
                number_str = number_str.replace(guess[i], '', 1)

        for i in range (self.length):
            if guess[i] == self.assumed_number[i]:
                self.score[1] += 1
            
            
        return self.score

    def game_over (self):
        return self.score[0] + self.score[1] == self.length*2
    
    def save_game (self, filename):
        import json
        with open(filename, 'w') as f:
            json.dump({
                "id": self.id,
                "length": self.length,
                "assumed_number": self.assumed_number,
                "rounds": self.rounds,
                "scores": self.scores,
                "guesses": self.guesses
            }, f)


def main ():
    pass


if __name__ == "__main__":    main()
