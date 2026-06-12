class Game:
    def __init__ (self, length=5, repetition=True):
        self.length = length
        self.repetition = repetition
        self.rounds = 0
        self.score = [0, 0]
        self.scores = []
        self.guesses = []
        import random
        self.id = int(random.random())


    def set_number (self, number):
        while 10**(self.length-1) > number or number >= 10**(self.length):
            print ("ERR: Number must be at least " + str(10**(self.length-1)) + " and less than " + str(10**(self.length)))

        self.number = str(number)   

    def generate (self):
        import random
        if self.repetition:
            self.number = str(random.randint(10**(self.length-1), 10**(self.length)))
        else:
            digits = list(range(10))
            random.shuffle(digits)
            self.number = ''.join(map(str, digits[:self.length]))

    def guess (self, guess):
        self.rounds += 1
        score = self.getscore(guess)
        self.scores.append(score)
        self.guesses.append(guess)

        for i in range (self.rounds):
            print (f"Round {i+1}: Guess: {self.guesses[i]}, Score: {self.scores[i][0]} present, {self.scores[i][1]} correct")

        return score
    
    def getscore (self, guess):
        guess_number = int(guess)
        if 10**(self.length-1) > guess_number or guess_number >= 10**(self.length):
            print ("ERR: Number must be at least " + str(10**(self.length-1)) + " and less than " + str(10**(self.length)))

        guess = str(guess)
        self.score = [0, 0]
        number_str = self.number
        for i in range (self.length):
            if guess[i] in number_str:
                self.score[0] += 1
                number_str = number_str.replace(guess[i], '', 1)
                
        for i in range (self.length):
            if guess[i] == self.number[i]:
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
                "number": self.number,
                "rounds": self.rounds,
                "scores": self.scores,
                "guesses": self.guesses
            }, f)


def main ():
    pass


if __name__ == "__main__":    main()
