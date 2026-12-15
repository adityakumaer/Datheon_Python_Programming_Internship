import random
import os

MAX_ATTEMPTS = 6
MIN_WORD_LENGTH = 4
MAX_WORD_LENGTH = 12

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WORD_FILE = os.path.join(
    BASE_DIR,
    "google-10000-english-no-swears.txt"
)

HANGMAN_STAGES = [
    """ 
       +---+
           |
           |
           |
          ===
    """,
    """
       +---+
       O   |
           |
           |
          ===
    """,
    """
       +---+
       O   |
       |   |
           |
          ===
    """,
    """
       +---+
       O   |
      /|   |
           |
          ===
    """,
    """
       +---+
       O   |
      /|\\  |
           |
          ===
    """,
    """
       +---+
       O   |
      /|\\  |
      /    |
          ===
    """,
    """
       +---+
       O   |
      /|\\  |
      / \\  |
          ===
    """
]

def load_words():
    try:
        with open(WORD_FILE, "r", encoding="utf-8") as file:
            words = [
                word.strip().lower()
                for word in file
                if word.strip().isalpha()
                and MIN_WORD_LENGTH <= len(word.strip()) <= MAX_WORD_LENGTH
            ]

        if not words:
            print("Error: No valid words found in the file.")
            return []

        return words

    except FileNotFoundError:
        print("\nError: Word list file not found!")
        print(f"Expected location: {WORD_FILE}")
        return []

    except OSError as error:
        print(f"\nError reading word file: {error}")
        return []

def display_game(secret_word, guessed_letters, mistakes):
    print("\n" + HANGMAN_STAGES[mistakes])
    print("Word: ", end="")

    for letter in secret_word:
        if letter in guessed_letters:
            print(letter.upper(), end=" ")
        else:
            print("_", end=" ")
    print("\n")

    if guessed_letters:
        print(
            "Guessed letters:",
            " ".join(sorted(guessed_letters)).upper()
        )
    else:
        print("Guessed letters: None")
    print(f"Incorrect guesses: {mistakes}/{MAX_ATTEMPTS}")
    print(f"Remaining attempts: {MAX_ATTEMPTS - mistakes}")

def play_hangman(words):
    secret_word = random.choice(words)
    guessed_letters = set()
    mistakes = 0

    print("\n" + "=" * 45)
    print("              HANGMAN GAME")
    print("=" * 45)
    print("\nGuess the hidden word one letter at a time.")
    print(f"You have {MAX_ATTEMPTS} incorrect attempts.")

    while mistakes < MAX_ATTEMPTS:
        display_game(
            secret_word,
            guessed_letters,
            mistakes
        )

        guess = input("\nEnter a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isalpha():
            print("Please enter exactly one valid letter.")
            continue

        if guess in guessed_letters:
            print(f"You already guessed '{guess.upper()}'. Try another letter.")
            continue

        guessed_letters.add(guess)

        if guess in secret_word:
            print(f"\nCorrect! '{guess.upper()}' is in the word.")

        else:
            mistakes += 1
            print(f"\nWrong! '{guess.upper()}' is not in the word.")

        if all(letter in guessed_letters for letter in secret_word):
            print("\n" + "=" * 45)
            print("               YOU WIN!")
            print("=" * 45)
            print(f"\nThe hidden word was: {secret_word.upper()}")
            print("Congratulations! You guessed the word!")
            return

    print("\n" + HANGMAN_STAGES[MAX_ATTEMPTS])
    print("\n" + "=" * 45)
    print("              GAME OVER!")
    print("=" * 45)
    print(f"\nThe correct word was: {secret_word.upper()}")
    print("Better luck next time!")

def main():
    print("\n" + "=" * 45)
    print("          WELCOME TO HANGMAN")
    print("=" * 45)

    words = load_words()

    if not words:
        print("\nUnable to start the game.")
        return
    print(f"\nSuccessfully loaded {len(words)} words!")

    while True:
        play_hangman(words)
        print("\n" + "-" * 45)

        play_again = input(
            "Would you like to play again? (yes/no): "
        ).strip().lower()

        if play_again not in ("yes", "y"):
            print("\nThanks for playing Hangman!")
            print("See you next time!")
            break

if __name__ == "__main__":
    main()
