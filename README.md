# AI Recommendation Logic: Movie Recommender

A simple command-line recommendation system written in Python. It asks for your favourite genres, moods and a release period, then matches those preferences against a movie catalog using **logic (if-else filters)** and **similarity (cosine similarity)** and displays the best recommendations, with the reason for each one.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Sample Session](#sample-session)
- [How the Recommendation Works](#how-the-recommendation-works)
- [Project Structure](#project-structure)
- [Customizing the Project](#customizing-the-project)
- [Key Skills Demonstrated](#key-skills-demonstrated)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [License](#license)

## Overview

Recommendation systems suggest items a person is likely to enjoy, like the "you may also like" lists on streaming and shopping sites. This project builds a small **content-based** recommender: it recommends movies whose attributes (genres and moods) are most similar to what the user says they like.

The project covers three steps:

1. **Take user input:** choices of genres, moods and a release period
2. **Match preferences:** filter with logic, then rank by similarity
3. **Display recommendations:** a ranked list with similarity scores and reasons

## Features

- **Preference-based recommendations:** pick genres, moods and a release period
- **"Find similar movies" mode:** choose a movie you like and get movies similar to it
- **Explanations:** each recommendation shows which of your preferences it matched
- **Logic filtering:** if-else rules filter movies by release period
- **Similarity ranking:** movies are scored with cosine similarity
- **Flexible input:** choose options by number or by name, in any order
- **Input validation:** invalid input is handled with a friendly message, never a crash
- **Catalog browser:** view all movies in the catalog
- **Continuous menu loop:** keeps running until you choose to exit
- **No external libraries:** uses only the Python standard library

## Requirements

- Python 3.6 or newer
- No packages to install

Check your Python version:

```bash
python --version
```

## Installation

1. Clone this repository:

   ```bash
   git clone https://github.com/<your-username>/recommendation-logic.git
   ```

2. Move into the project folder:

   ```bash
   cd recommendation-logic
   ```

## Usage

Run the program:

```bash
python recommender.py
```

On some systems you may need to use `python3` instead:

```bash
python3 recommender.py
```

### Menu options

| Option | What it does |
|--------|--------------|
| 1 | Recommend movies based on your genres, moods and release period |
| 2 | Find movies similar to one you already like (pick by number or type part of the title) |
| 3 | Browse the full catalog |
| 4 | Exit |

When choosing several genres or moods, separate them with commas or spaces, for example `1, 5` or `sci-fi thriller`. Press Enter to skip a step.

## Sample Session

The output below is shortened.

```text
============================================================
  AI Recommendation Logic - Movie Recommender
============================================================

Main menu
  1. Recommend movies based on my preferences
  2. Find movies similar to one I like
  3. Browse the full catalog
  4. Exit
Choose an option (1-4): 1

Step 1: Choose your favourite genres
   1. action      2. adventure   3. animation
   4. comedy      5. crime       6. drama
   7. family      8. fantasy     9. horror
  10. musical    11. mystery    12. romance
  13. sci-fi     14. thriller
Your genres (e.g. 1, 5 - or press Enter to skip): 13, 14

Step 2: Choose the mood you are looking for
   1. classic        2. dark           3. emotional
   4. epic           5. fast-paced     6. feel-good
   7. funny          8. inspiring      9. intense
  10. mind-bending
Your moods (e.g. 2, 4 - or press Enter to skip): 10

Step 3: Choose a release period
  1. Any year
  2. Before 2000
  3. 2000 to 2009
  4. 2010 and later
Your choice (1-4): 1

Top recommendations for: mind-bending, sci-fi, thriller (Any year)
------------------------------------------------------------
1. Inception (2010)  -  similarity 71%
   Genres : sci-fi, action, thriller
   Mood   : mind-bending, intense, fast-paced
   Why    : matches mind-bending, sci-fi, thriller
2. A Quiet Place (2018)  -  similarity 52%
   Genres : horror, sci-fi, thriller
   Mood   : intense, dark
   Why    : matches sci-fi, thriller
3. The Matrix (1999)  -  similarity 52%
   Genres : sci-fi, action
   Mood   : mind-bending, fast-paced, intense
   Why    : matches mind-bending, sci-fi
------------------------------------------------------------
```

"Find similar movies" mode (option 2) works the same way:

```text
Because you liked Inception, you may enjoy:
------------------------------------------------------------
1. The Matrix (1999)  -  similarity 91%
   Genres : sci-fi, action
   Mood   : mind-bending, fast-paced, intense
   Why    : matches action, fast-paced, intense, mind-bending, sci-fi
------------------------------------------------------------
```

## How the Recommendation Works

This project uses **content-based filtering**: items are recommended based on their own attributes, not on what other users did.

### Step 1: Represent every movie as a set of labels

Each movie has genres and moods. Together they form the movie's **feature set**:

```text
Inception -> {sci-fi, action, thriller, mind-bending, intense, fast-paced}
```

The user's choices form a **preference set**:

```text
User -> {sci-fi, thriller, mind-bending}
```

### Step 2: Filter with logic

If-else rules remove movies outside the chosen release period before any scoring happens.

```python
def in_era(movie, era):
    _, first_year, last_year = era
    if first_year is not None and movie["year"] < first_year:
        return False
    if last_year is not None and movie["year"] > last_year:
        return False
    return True
```

### Step 3: Score with cosine similarity

Each remaining movie is compared with the preference set. For two sets of labels, cosine similarity is:

```text
similarity = (number of shared labels) / sqrt(size of set A x size of set B)
```

Worked example for the preferences above and *Inception*:

```text
shared labels = 3 (sci-fi, thriller, mind-bending)
similarity    = 3 / sqrt(3 x 6) = 3 / 4.24 = 0.71  ->  71%
```

A score of 100% means identical labels; 0% means nothing in common (those movies are never shown).

### Step 4: Rank and display

Movies are sorted by score (ties are broken alphabetically by title), the top 5 are shown, and the shared labels are listed as the reason for each recommendation.

```text
User input -> Filter by era -> Score by similarity -> Rank -> Display top 5
```

## Project Structure

```text
recommendation-logic/
├── recommender.py    # Main program: input, logic, similarity, display
├── movies_data.py    # Movie catalog (34 movies)
└── README.md         # Project documentation
```

## Customizing the Project

**Add a movie.** Add a new entry to the `MOVIES` list in `movies_data.py`. Use lowercase labels without spaces:

```python
{"title": "Your Movie", "year": 2020,
 "genres": ["comedy", "romance"],
 "moods": ["feel-good", "funny"]},
```

New genres and moods appear in the menus automatically.

**Show more or fewer results.** Change `TOP_N` at the top of `recommender.py`.

**Change the release periods.** Edit the `ERAS` list at the top of `recommender.py`.

**Recommend something else.** Replace the catalog with books, music or courses. Only the data file needs to change.

## Key Skills Demonstrated

- **Logic building:** if-else filtering and validation rules
- **Pattern matching:** matching user preferences against item attributes, including text patterns with `re`
- **Recommendation concepts:** content-based filtering, feature sets, similarity scores and explainable results
- **Core Python:** functions, sets, lists, dictionaries, sorting with a custom key and loops
- **Robust input handling:** validation, retries and safe exit on Ctrl+C or Ctrl+D

## Limitations

- The catalog is small (34 movies), and the genre and mood labels were assigned by hand, so they are subjective.
- The system does not learn from feedback or remember users between sessions.
- Content-based filtering only recommends items similar to your stated tastes, so it will never surprise you with something different.
- Movies with fewer labels can score higher on a single match than richly labelled movies.

## Future Improvements

- Let users rate movies and weight preferences accordingly
- Add **collaborative filtering** ("people with similar taste also liked...")
- Save user profiles to a file
- Load a larger catalog from a CSV file or an API
- Use TF-IDF weighting so rare labels count more than common ones
- Build a graphical or web interface

## License

This project is licensed under the MIT License. Feel free to use and modify it.

## Author

**Sakshyam Prabhat Adhikari**
GitHub: [@sakshyamprabhatadhikari](https://github.com/sakshyamprabhatadhikari)
