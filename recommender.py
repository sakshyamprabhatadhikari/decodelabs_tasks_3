"""
AI Recommendation Logic - Movie Recommender
===========================================
A simple content-based recommendation system. It:
    1. Takes user input (favourite genres, moods and a preferred era)
    2. Matches those preferences against a movie catalog using
       logic (if-else filters) and similarity (cosine similarity)
    3. Displays the best recommendations with the reason for each one

It also has a "find movies similar to one I like" mode.

Usage:
    python recommender.py

Requires Python 3.6 or newer. No external libraries are needed.
"""

import math
import re

from movies_data import MOVIES

TOP_N = 5  # how many recommendations to show

# (label, first year, last year). None means "no limit".
ERAS = [
    ("Any year", None, None),
    ("Before 2000", None, 1999),
    ("2000 to 2009", 2000, 2009),
    ("2010 and later", 2010, None),
]


# ----------------------------------------------------------------------
# Core recommendation logic
# ----------------------------------------------------------------------
def movie_features(movie):
    """Return all labels (genres + moods) of a movie as a set."""
    return set(movie["genres"]) | set(movie["moods"])


def cosine_similarity(set_a, set_b):
    """Cosine similarity between two sets of labels (0.0 to 1.0).

    Each set is treated as a binary vector, so the formula becomes:
        similarity = |A and B| / sqrt(|A| * |B|)
    1.0 means identical labels, 0.0 means nothing in common.
    """
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / math.sqrt(len(set_a) * len(set_b))


def in_era(movie, era):
    """Logic filter: is the movie inside the chosen era?"""
    _, first_year, last_year = era
    if first_year is not None and movie["year"] < first_year:
        return False
    if last_year is not None and movie["year"] > last_year:
        return False
    return True


def recommend_by_preferences(movies, preferences, era, top_n=TOP_N):
    """Filter movies by era, then rank them by similarity to the preferences.

    Returns a list of (score, movie) tuples, best match first.
    """
    results = []
    for movie in movies:
        if not in_era(movie, era):
            continue
        score = cosine_similarity(preferences, movie_features(movie))
        if score > 0:
            results.append((score, movie))
    results.sort(key=lambda item: (-item[0], item[1]["title"]))
    return results[:top_n]


def recommend_similar(movies, liked_movie, top_n=TOP_N):
    """Find the movies most similar to one the user already likes."""
    liked_features = movie_features(liked_movie)
    results = []
    for movie in movies:
        if movie["title"] == liked_movie["title"]:
            continue
        score = cosine_similarity(liked_features, movie_features(movie))
        if score > 0:
            results.append((score, movie))
    results.sort(key=lambda item: (-item[0], item[1]["title"]))
    return results[:top_n]


# ----------------------------------------------------------------------
# Input helpers
# ----------------------------------------------------------------------
def get_all_values(movies, key):
    """Collect every unique genre or mood from the catalog, sorted."""
    values = set()
    for movie in movies:
        values.update(movie[key])
    return sorted(values)


def ask_number(prompt, low, high):
    """Keep asking until the user types a whole number from low to high."""
    while True:
        text = input(prompt).strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print("  Please enter a number from {} to {}.".format(low, high))


def ask_multiple(prompt, options):
    """Ask the user to pick several options by number or name.

    Returns a list of chosen options (empty if the user just presses Enter).
    """
    while True:
        text = input(prompt).strip().lower()
        if not text:
            return []

        tokens = [token for token in re.split(r"[,\s]+", text) if token]
        selected = []
        invalid = []
        for token in tokens:
            if token.isdecimal() and 1 <= int(token) <= len(options):
                choice = options[int(token) - 1]
            elif token in options:
                choice = token
            else:
                invalid.append(token)
                continue
            if choice not in selected:
                selected.append(choice)

        if invalid:
            print("  Invalid choice: {}. Use numbers from 1 to {} "
                  "(for example: 1, 3, 5).".format(", ".join(invalid), len(options)))
            continue
        return selected


def choose_movie(movies):
    """Let the user pick a movie by number or by typing (part of) its title.

    Returns the movie, or None if the user presses Enter to go back.
    """
    sorted_movies = sorted(movies, key=lambda movie: movie["title"])
    print_catalog(sorted_movies)

    while True:
        text = input("\nEnter a number or part of the title (Enter to go back): ").strip()
        if not text:
            return None

        if text.isdecimal():
            number = int(text)
            if 1 <= number <= len(sorted_movies):
                return sorted_movies[number - 1]
            print("  Please enter a number from 1 to {}.".format(len(sorted_movies)))
            continue

        exact = [m for m in sorted_movies if m["title"].lower() == text.lower()]
        if exact:
            return exact[0]

        matches = [m for m in sorted_movies if text.lower() in m["title"].lower()]
        if len(matches) == 1:
            return matches[0]
        if not matches:
            print("  No movie found with that name. Try again.")
        else:
            print("  Several movies match: {}.".format(", ".join(m["title"] for m in matches)))
            print("  Please be more specific or use the number.")


# ----------------------------------------------------------------------
# Display helpers
# ----------------------------------------------------------------------
def print_options(options, columns=3):
    """Print a numbered list of options in columns."""
    width = max(len(option) for option in options) + 6
    for start in range(0, len(options), columns):
        line = ""
        for number, option in enumerate(options[start:start + columns], start=start + 1):
            line += "{:>2}. {}".format(number, option).ljust(width)
        print("  " + line.rstrip())


def print_catalog(movies):
    """Print every movie with its number, year and genres."""
    print("\nMovie catalog ({} movies):".format(len(movies)))
    print("-" * 60)
    for number, movie in enumerate(movies, start=1):
        print("{:>3}. {} ({}) - {}".format(
            number, movie["title"], movie["year"], ", ".join(movie["genres"])))
    print("-" * 60)


def show_recommendations(results, reference_labels, heading):
    """Display the recommended movies and explain why each was chosen."""
    if not results:
        print("\nSorry, no movies matched. Try different options.")
        return

    print("\n" + heading)
    print("-" * 60)
    for rank, (score, movie) in enumerate(results, start=1):
        shared = sorted(reference_labels & movie_features(movie))
        print("{}. {} ({})  -  similarity {:.0f}%".format(
            rank, movie["title"], movie["year"], score * 100))
        print("   Genres : {}".format(", ".join(movie["genres"])))
        print("   Mood   : {}".format(", ".join(movie["moods"])))
        print("   Why    : matches {}".format(", ".join(shared)))
    print("-" * 60)


# ----------------------------------------------------------------------
# Menu actions
# ----------------------------------------------------------------------
def recommend_from_preferences(movies):
    """Option 1: ask for preferences, then recommend movies."""
    genres = get_all_values(movies, "genres")
    moods = get_all_values(movies, "moods")

    print("\nStep 1: Choose your favourite genres")
    print_options(genres)
    chosen_genres = ask_multiple("Your genres (e.g. 1, 5 - or press Enter to skip): ", genres)

    print("\nStep 2: Choose the mood you are looking for")
    print_options(moods)
    chosen_moods = ask_multiple("Your moods (e.g. 2, 4 - or press Enter to skip): ", moods)

    preferences = set(chosen_genres) | set(chosen_moods)
    if not preferences:
        print("\nYou did not choose any genre or mood, so I have nothing to match.")
        return

    print("\nStep 3: Choose a release period")
    for number, era in enumerate(ERAS, start=1):
        print("  {}. {}".format(number, era[0]))
    era = ERAS[ask_number("Your choice (1-{}): ".format(len(ERAS)), 1, len(ERAS)) - 1]

    results = recommend_by_preferences(movies, preferences, era)
    show_recommendations(
        results,
        preferences,
        "Top recommendations for: {} ({})".format(", ".join(sorted(preferences)), era[0]),
    )


def recommend_from_liked_movie(movies):
    """Option 2: recommend movies similar to one the user likes."""
    liked_movie = choose_movie(movies)
    if liked_movie is None:
        return

    results = recommend_similar(movies, liked_movie)
    show_recommendations(
        results,
        movie_features(liked_movie),
        "Because you liked {}, you may enjoy:".format(liked_movie["title"]),
    )


def run():
    """Show the menu in a loop until the user chooses to exit."""
    print("=" * 60)
    print("  AI Recommendation Logic - Movie Recommender")
    print("=" * 60)

    while True:
        print("\nMain menu")
        print("  1. Recommend movies based on my preferences")
        print("  2. Find movies similar to one I like")
        print("  3. Browse the full catalog")
        print("  4. Exit")
        choice = ask_number("Choose an option (1-4): ", 1, 4)

        if choice == 1:
            recommend_from_preferences(MOVIES)
        elif choice == 2:
            recommend_from_liked_movie(MOVIES)
        elif choice == 3:
            print_catalog(sorted(MOVIES, key=lambda movie: movie["title"]))
        else:
            print("\nThanks for using the recommender. Goodbye!")
            break


def main():
    try:
        run()
    except (EOFError, KeyboardInterrupt):
        # Handles Ctrl+D / Ctrl+C so the program never crashes
        print("\n\nGoodbye!")


if __name__ == "__main__":
    main()
