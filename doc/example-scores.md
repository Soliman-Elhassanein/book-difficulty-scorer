# Example scores

Scores for public-domain books, to show what the tool produces: 100 classics from Project Gutenberg (English v6) and *Kalila wa Dimna* from Arabic Wikisource (Arabic v8). Scores are 0–100, higher = harder; see [how-it-works.md](how-it-works.md) for the dimensions and [calibration.md](calibration.md) for the weights. Every dimension counts toward the score.

These have no reader level or verdicts. Run `books report` for tables against *your* level; it writes them to `results/`, which stays out of git. Translations are scored as the English text; the Bhagavad Gita is Edwin Arnold's translation, *The Song Celestial*.

## English (100 books)

| # | Book | Score | Vocabulary | Word load | Syntax | Variety | Cohesion | Predictability | Readability | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | The Wonderful Wizard of Oz - L. Frank Baum | 38.4 | 16 | 29 | 34 | 39 | 63 | 45 | 50 | 39,741 | Chapter XIII (39) |
| 2 | Grimms’ Fairy Tales - Brothers Grimm | 41.0 | 18 | 29 | 36 | 36 | 56 | 48 | 55 | 101,625 | Part 1 (49) |
| 3 | The Yellow Wallpaper - Charlotte Perkins Gilman | 41.7 | 24 | 45 | 26 | 35 | 61 | 62 | 45 | 6,146 | Part 1 (48) |
| 4 | Metamorphosis - Franz Kafka | 43.2 | 22 | 38 | 46 | 52 | 63 | 39 | 55 | 21,996 | Part 6 (45) |
| 5 | A Little Princess - Frances Hodgson Burnett | 43.6 | 25 | 40 | 28 | 37 | 70 | 59 | 46 | 66,821 | Part 6 (46) |
| 6 | Black Beauty - Anna Sewell | 44.2 | 17 | 36 | 42 | 42 | 65 | 52 | 54 | 60,134 | Part III (43) |
| 7 | The Secret Garden - Frances Hodgson Burnett | 44.3 | 28 | 34 | 24 | 33 | 68 | 75 | 45 | 80,787 | CHAPTER XIX. (47) |
| 8 | Alice’s Adventures in Wonderland - Lewis Carroll | 44.4 | 19 | 37 | 33 | 38 | 61 | 69 | 52 | 26,661 | CHAPTER III. (47) |
| 9 | The Trial - Franz Kafka | 44.6 | 22 | 47 | 39 | 41 | 59 | 39 | 54 | 82,750 | Chapter Two (47) |
| 10 | The Jungle Book - Rudyard Kipling | 46.1 | 25 | 28 | 32 | 44 | 74 | 80 | 52 | 51,612 | Part 15 (54) |
| 11 | Through the Looking-Glass - Lewis Carroll | 46.6 | 22 | 34 | 26 | 41 | 64 | 90 | 50 | 29,971 | Opening (53) |
| 12 | Peter Pan - J. M. Barrie | 47.2 | 29 | 42 | 28 | 43 | 64 | 72 | 52 | 47,336 | Chapter XII. (62) |
| 13 | The Importance of Being Earnest - Oscar Wilde | 47.2 | 49 | 57 | 13 | 40 | 75 | 84 | 23 | 20,572 | Part 7 (54) |
| 14 | Dubliners - James Joyce | 47.6 | 31 | 44 | 27 | 41 | 74 | 68 | 50 | 67,784 | Part 16 (56) |
| 15 | Anne of Green Gables - L. M. Montgomery | 47.9 | 29 | 47 | 29 | 46 | 66 | 68 | 46 | 102,589 | CHAPTER IX. Mrs. Rachel Lynde Is Properl (56) |
| 16 | The Picture of Dorian Gray - Oscar Wilde | 47.9 | 32 | 52 | 24 | 39 | 78 | 63 | 46 | 79,562 | CHAPTER XI. (64) |
| 17 | Pygmalion - George Bernard Shaw | 48.1 | 39 | 52 | 16 | 38 | 73 | 100 | 23 | 33,675 | Opening (72) |
| 18 | The Great Gatsby - F. Scott Fitzgerald | 49.6 | 30 | 44 | 29 | 58 | 74 | 75 | 50 | 48,428 | Part 1 (58) |
| 19 | Dracula - Bram Stoker | 49.7 | 28 | 46 | 33 | 41 | 67 | 66 | 54 | 160,642 | CHAPTER XX (55) |
| 20 | The Sign of the Four - Arthur Conan Doyle | 49.7 | 31 | 49 | 29 | 53 | 74 | 69 | 51 | 43,225 | Chapter I (58) |
| 21 | Crime and Punishment - Fyodor Dostoevsky | 49.9 | 31 | 52 | 24 | 37 | 69 | 73 | 47 | 204,732 | CHAPTER II (58) |
| 22 | White Fang - Jack London | 49.9 | 39 | 50 | 27 | 36 | 73 | 67 | 53 | 72,923 | CHAPTER III (55) |
| 23 | Siddhartha - Hermann Hesse | 50.1 | 25 | 48 | 37 | 18 | 65 | 58 | 75 | 39,311 | Part 7 (55) |
| 24 | The Adventures of Sherlock Holmes - Arthur Conan Doyle | 50.1 | 30 | 49 | 33 | 50 | 73 | 62 | 53 | 104,698 | Part 1 (54) |
| 25 | The Jungle - Upton Sinclair | 50.1 | 30 | 45 | 41 | 35 | 71 | 58 | 58 | 150,946 | CHAPTER XXXI (55) |
| 26 | The Prophet - Kahlil Gibran | 50.2 | 33 | 49 | 26 | 17 | 60 | 66 | 78 | 12,524 | Part 2 (52) |
| 27 | The Analects - Confucius | 50.3 | 33 | 64 | 22 | 17 | 57 | 63 | 61 | 28,698 | CHAPTER I. 1. The Master said, 'Is it no (59) |
| 28 | The Awakening - Kate Chopin | 50.5 | 34 | 50 | 28 | 50 | 78 | 70 | 51 | 64,178 | Part 2 (59) |
| 29 | The Hound of the Baskervilles - Arthur Conan Doyle | 50.6 | 31 | 54 | 33 | 49 | 73 | 60 | 54 | 59,342 | Chapter 2. (58) |
| 30 | Adventures of Huckleberry Finn - Mark Twain | 50.7 | 34 | 33 | 32 | 27 | 60 | 100 | 51 | 111,704 | CHAPTER XXI. (54) |
| 31 | The Idiot - Fyodor Dostoevsky | 50.7 | 28 | 54 | 28 | 43 | 68 | 65 | 51 | 243,580 | PART IV (49) |
| 32 | The Brothers Karamazov - Fyodor Dostoevsky | 50.9 | 30 | 55 | 26 | 32 | 65 | 71 | 49 | 351,909 | Chapter VI. (62) |
| 33 | The Invisible Man - H. G. Wells | 50.9 | 38 | 45 | 25 | 45 | 73 | 86 | 48 | 48,669 | CHAPTER XXI. (58) |
| 34 | Notes from the Underground - Fyodor Dostoevsky | 51.1 | 37 | 63 | 30 | 33 | 63 | 60 | 52 | 44,351 | Part 3 (62) |
| 35 | The Mysterious Affair at Styles - Agatha Christie | 51.5 | 33 | 54 | 23 | 47 | 74 | 80 | 48 | 56,510 | CHAPTER XI. (54) |
| 36 | The Call of the Wild - Jack London | 51.7 | 37 | 46 | 34 | 48 | 78 | 70 | 59 | 32,028 | Chapter III. The Dominant Primordial Bea (56) |
| 37 | Anna Karenina - Leo Tolstoy | 52.0 | 28 | 52 | 32 | 37 | 69 | 70 | 54 | 351,442 | Chapter 14 (62) |
| 38 | A Study in Scarlet - Arthur Conan Doyle | 52.4 | 35 | 52 | 32 | 53 | 78 | 70 | 55 | 43,597 | CHAPTER II. (58) |
| 39 | The Adventures of Tom Sawyer - Mark Twain | 52.5 | 35 | 47 | 28 | 42 | 69 | 88 | 51 | 71,653 | CHAPTER XXI (67) |
| 40 | Narrative of the Life of Frederick Douglass - Frederick Douglass | 52.6 | 35 | 61 | 40 | 36 | 73 | 51 | 62 | 40,635 | Opening (69) |
| 41 | Treasure Island - Robert Louis Stevenson | 52.6 | 33 | 43 | 32 | 49 | 73 | 84 | 56 | 68,633 | PART FIVE--My Sea Adventure (55) |
| 42 | A Room with a View - E. M. Forster | 52.9 | 32 | 54 | 21 | 52 | 72 | 88 | 49 | 66,781 | Chapter V (56) |
| 43 | The Time Machine - H. G. Wells | 52.9 | 38 | 54 | 32 | 51 | 76 | 65 | 61 | 32,749 | Part 3 (57) |
| 44 | Herland - Charlotte Perkins Gilman | 54.0 | 30 | 57 | 33 | 55 | 70 | 79 | 53 | 53,161 | CHAPTER 11. (60) |
| 45 | A Christmas Carol - Charles Dickens | 54.1 | 32 | 46 | 32 | 45 | 72 | 79 | 72 | 28,752 | Part 5 (60) |
| 46 | War and Peace - Leo Tolstoy | 54.8 | 35 | 54 | 35 | 39 | 72 | 71 | 58 | 565,775 | CHAPTER III (64) |
| 47 | Heart of Darkness - Joseph Conrad | 55.0 | 38 | 54 | 31 | 52 | 76 | 77 | 61 | 38,654 | Part 6 (59) |
| 48 | Little Women - Louisa May Alcott | 55.2 | 29 | 48 | 38 | 69 | 71 | 77 | 57 | 186,013 | CHAPTER THIRTY-SEVEN (64) |
| 49 | The War of the Worlds - H. G. Wells | 55.2 | 40 | 48 | 35 | 50 | 78 | 76 | 63 | 60,505 | Part 14 (62) |
| 50 | The Odyssey - Homer | 55.5 | 29 | 43 | 50 | 49 | 65 | 59 | 82 | 129,496 | Opening (66) |
| 51 | Jude the Obscure - Thomas Hardy | 55.8 | 35 | 55 | 33 | 54 | 75 | 80 | 54 | 146,273 | Part Second AT CHRISTMINSTER (64) |
| 52 | The Red Badge of Courage - Stephen Crane | 56.4 | 48 | 54 | 24 | 55 | 83 | 89 | 53 | 46,146 | Chapter XXII. (63) |
| 53 | Great Expectations - Charles Dickens | 56.8 | 32 | 51 | 38 | 37 | 68 | 71 | 76 | 184,084 | Chapter VI. (63) |
| 54 | The Wind in the Willows - Kenneth Grahame | 56.8 | 34 | 45 | 36 | 54 | 76 | 84 | 71 | 59,449 | Part 14 (62) |
| 55 | The Sorrows of Young Werther - Johann Wolfgang von Goethe | 57.7 | 38 | 62 | 33 | 54 | 76 | 64 | 76 | 42,572 | Part 11 (64) |
| 56 | Robinson Crusoe - Daniel Defoe | 57.8 | 27 | 50 | 68 | 34 | 57 | 47 | 88 | 121,212 | CHAPTER XI. FINDS PRINT OF MAN’S FOOT ON (62) |
| 57 | David Copperfield - Charles Dickens | 57.9 | 33 | 52 | 38 | 43 | 70 | 74 | 73 | 353,507 | CHAPTER 49. I AM INVOLVED IN MYSTERY (64) |
| 58 | Strange Case of Dr Jekyll and Mr Hyde - Robert Louis Stevenson | 58.0 | 37 | 56 | 42 | 48 | 74 | 70 | 76 | 25,685 | Part 7 (61) |
| 59 | A Tale of Two Cities - Charles Dickens | 58.8 | 36 | 52 | 38 | 39 | 72 | 80 | 75 | 136,461 | CHAPTER IV. (61) |
| 60 | Madame Bovary - Gustave Flaubert | 59.0 | 40 | 48 | 32 | 63 | 78 | 84 | 72 | 116,281 | Chapter Two (64) |
| 61 | Candide - Voltaire | 59.5 | 39 | 58 | 39 | 40 | 76 | 76 | 76 | 35,708 | Part 1 (63) |
| 62 | The Three Musketeers - Alexandre Dumas | 59.5 | 35 | 58 | 34 | 40 | 71 | 78 | 73 | 227,897 | Chapter XV. (65) |
| 63 | The Turn of the Screw - Henry James | 59.5 | 30 | 59 | 36 | 43 | 69 | 86 | 75 | 42,564 | Part 9 (65) |
| 64 | The Iliad - Homer | 59.7 | 35 | 44 | 52 | 44 | 65 | 72 | 86 | 154,094 | BOOK XVII. (63) |
| 65 | Oliver Twist - Charles Dickens | 59.9 | 37 | 52 | 39 | 57 | 75 | 80 | 74 | 157,793 | Opening (73) |
| 66 | Fathers and Sons - Ivan Turgenev | 60.1 | 42 | 60 | 31 | 57 | 68 | 84 | 69 | 80,287 | Part 12 (70) |
| 67 | The Republic - Plato | 60.3 | 35 | 70 | 47 | 28 | 65 | 57 | 79 | 124,813 | Opening (67) |
| 68 | Northanger Abbey - Jane Austen | 60.6 | 36 | 63 | 45 | 54 | 70 | 68 | 75 | 77,395 | CHAPTER 23 (70) |
| 69 | Les Misérables - Victor Hugo | 61.0 | 44 | 59 | 33 | 35 | 81 | 78 | 74 | 567,201 | CHAPTER II—ANCIENT HISTORY OF THE SEWER (68) |
| 70 | The Age of Innocence - Edith Wharton | 61.2 | 37 | 55 | 42 | 63 | 74 | 79 | 76 | 101,879 | Part 1 (70) |
| 71 | Persuasion - Jane Austen | 61.3 | 33 | 64 | 47 | 48 | 74 | 69 | 77 | 83,604 | CHAPTER IV. (70) |
| 72 | The Count of Monte Cristo - Alexandre Dumas | 61.6 | 36 | 58 | 41 | 49 | 71 | 77 | 77 | 460,913 | Chapter 48. Ideology (73) |
| 73 | Wuthering Heights - Emily Brontë | 61.7 | 42 | 58 | 31 | 66 | 76 | 86 | 72 | 116,230 | CHAPTER I (70) |
| 74 | Frankenstein - Mary Shelley | 61.8 | 44 | 69 | 42 | 52 | 74 | 57 | 82 | 75,117 | Chapter 4 (66) |
| 75 | Emma - Jane Austen | 61.9 | 33 | 64 | 43 | 45 | 71 | 77 | 75 | 156,058 | CHAPTER XIV (66) |
| 76 | Pride and Prejudice - Jane Austen | 62.0 | 37 | 67 | 42 | 54 | 71 | 66 | 77 | 125,958 | CHAPTER XXXVI. (73) |
| 77 | Walden - Henry David Thoreau | 62.1 | 40 | 54 | 52 | 52 | 70 | 70 | 83 | 116,124 | Part 33 (68) |
| 78 | The Art of War - Sun Tzu | 62.4 | 44 | 70 | 42 | 49 | 70 | 79 | 66 | 53,523 | Chapter VIII. VARIATION OF TACTICS (67) |
| 79 | Sense and Sensibility - Jane Austen | 62.5 | 36 | 67 | 48 | 52 | 72 | 67 | 77 | 118,389 | CHAPTER XXXIV. (69) |
| 80 | The Complete Works of William Shakespeare - William Shakespeare | 62.7 | 56 | 58 | 16 | 49 | 70 | 100 | 70 | 957,313 | ACT V (69) |
| 81 | Ulysses - James Joyce | 62.7 | 68 | 52 | 20 | 58 | 81 | 100 | 62 | 263,582 | Part 78 (85) |
| 82 | The Mayor of Casterbridge - Thomas Hardy | 62.8 | 40 | 55 | 36 | 62 | 75 | 91 | 76 | 117,101 | Part 36 (68) |
| 83 | Jane Eyre - Charlotte Brontë | 63.2 | 40 | 58 | 38 | 51 | 75 | 85 | 77 | 186,572 | CHAPTER VII (71) |
| 84 | Tess of the d’Urbervilles - Thomas Hardy | 63.2 | 43 | 56 | 38 | 58 | 74 | 87 | 76 | 151,998 | Chapter LIX (62) |
| 85 | The Souls of Black Folk - W. E. B. Du Bois | 63.7 | 40 | 60 | 49 | 42 | 74 | 76 | 85 | 68,909 | Part 18 (70) |
| 86 | Middlemarch - George Eliot | 64.4 | 36 | 63 | 45 | 58 | 73 | 77 | 79 | 316,707 | CHAPTER XLIV. (72) |
| 87 | The Prince - Niccolò Machiavelli | 65.3 | 39 | 70 | 64 | 35 | 64 | 59 | 91 | 49,725 | CHAPTER XV. (75) |
| 88 | Gulliver’s Travels - Jonathan Swift | 65.7 | 42 | 61 | 61 | 63 | 74 | 64 | 87 | 105,217 | Opening (73) |
| 89 | Thus Spake Zarathustra - Friedrich Nietzsche | 66.0 | 61 | 61 | 28 | 34 | 60 | 100 | 82 | 111,847 | Chapter XXXIV. Self-Surpassing. (70) |
| 90 | Leaves of Grass - Walt Whitman | 67.0 | 47 | 54 | 48 | 21 | 79 | 100 | 88 | 122,210 | BOOK XXXI (76) |
| 91 | The Last of the Mohicans - James Fenimore Cooper | 67.2 | 43 | 62 | 52 | 64 | 77 | 76 | 88 | 148,771 | CHAPTER XII. (72) |
| 92 | Bhagavad Gita - Vyasa | 67.4 | 55 | 66 | 30 | 49 | 78 | 100 | 87 | 20,157 | Opening (71) |
| 93 | Meditations - Marcus Aurelius | 67.9 | 54 | 73 | 44 | 35 | 59 | 78 | 90 | 71,671 | Part 3 (75) |
| 94 | Don Quixote - Miguel de Cervantes | 68.5 | 39 | 60 | 68 | 42 | 68 | 75 | 91 | 428,790 | CHAPTER XLVI. (73) |
| 95 | Moby Dick - Herman Melville | 69.4 | 54 | 56 | 46 | 66 | 67 | 100 | 82 | 214,644 | CHAPTER XLI. (82) |
| 96 | The Scarlet Letter - Nathaniel Hawthorne | 69.8 | 51 | 67 | 49 | 80 | 73 | 81 | 87 | 84,099 | Part 2 (76) |
| 97 | The Divine Comedy - Dante Alighieri | 73.2 | 57 | 61 | 38 | 100 | 67 | 100 | 97 | 103,947 | CANTO XXIII (77) |
| 98 | The Canterbury Tales - Geoffrey Chaucer | 73.7 | 74 | 64 | 39 | 47 | 70 | 100 | 92 | 275,781 | Part 62 (79) |
| 99 | Leviathan - Thomas Hobbes | 76.9 | 76 | 70 | 64 | 18 | 57 | 91 | 100 | 212,399 | CHAPTER XII. OF RELIGION (82) |
| 100 | Beyond Good and Evil - Friedrich Nietzsche | 77.0 | 59 | 83 | 62 | 44 | 73 | 89 | 94 | 63,217 | CHAPTER III. THE RELIGIOUS MOOD (80) |

## Arabic (1 book)

| # | Book | Score | Vocabulary | Syntax | Variety | Cohesion | Predictability | Morphology | Tashkeel | Register | Readability | Voweled | Dialect | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | كليلة ودمنة - ابن المقفع | 56.7 | 54 | 40 | 14 | 49 | 53 | 48 | 94 | 88 | 70 | 5% | 3% | 45,777 | الباب باب مقدمة الكتاب (62) |
