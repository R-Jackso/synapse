import random


die = ["dog", "dog", "hole", "hole", "hole", "belly", "belly", "vulture", "vulture", "vulture"]
certainty = 20000000
wins = 0

for i in range(1, certainty):
    result = []

    for j in range(4):
        roll = random.choice(die)

        if roll not in result:
            result.append(roll)

        else:
            break

    if len(result) == 4:
        wins += 1

    print(f"Working | Run: {i}/{certainty} | Success Rate: {(wins/i)*100}%", end="\r")

print(f"Working | Run: {i+1}/{certainty} | Success Rate: {(wins/i)*100}%", end="\r")
print(f"\nprobability ≈ {round(wins/i, 4)}")
