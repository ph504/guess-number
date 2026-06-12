def main():
    from game import Game
    game = Game()
    game.generate()
    print(game.number)
    
    game_number = 1
    while True:
        while not game.game_over():
            guess = input("Enter your guess: ")
            if guess == "exit":
                break
            score = game.guess(guess)

            # if score[0] + score[1] == game.length:
        print("Congratulations! YOU WON!")
        print("Guess a new number to play again, or type 'exit' to quit: ")
        game.save_game(f"save_{game_number}.json")  # Save the game state to a file
        game_number += 1
        game.__init__()  # Reset the game
        game.generate()  # Generate a new number


if __name__ == "__main__":    main()