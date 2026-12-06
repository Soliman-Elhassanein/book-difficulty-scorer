# Example scores

Scores for public-domain books, to show what the tool produces: 100 classics from Project Gutenberg and *Kalila wa Dimna* from Arabic Wikisource. Scores are 0–100, higher = harder; see [how-it-works.md](how-it-works.md) for the dimensions and [calibration.md](calibration.md) for the weights. Columns marked * are shown but not counted.

These have no reader level or verdicts. Run `books report` for tables against *your* level; it writes them to `results/`, which stays out of git. Translations are scored as the English text; the Bhagavad Gita is Edwin Arnold's translation, *The Song Celestial*.

## English (100 books)

| # | Book | Score | Vocabulary | Syntax | Cohesion | Predictability | Variety* | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|
| 1 | The Trial - Franz Kafka | 36.6 | 20 | 40 | 38 | 35 | 43 | 80,444 | Chapter Two (40) |
| 2 | The Wonderful Wizard of Oz - L. Frank Baum | 36.9 | 23 | 35 | 40 | 42 | 38 | 39,742 | Chapter XX (42) |
| 3 | The Analects - Confucius | 39.7 | 53 | 11 | 59 | 60 | 14 | 28,698 | BOOK XII. YEN YUAN. (47) |
| 4 | The Yellow Wallpaper - Charlotte Perkins Gilman | 39.9 | 40 | 23 | 32 | 66 | 36 | 6,146 | Part 1 (47) |
| 5 | Metamorphosis - Franz Kafka | 40.5 | 18 | 50 | 36 | 41 | 55 | 20,103 | Part 5 (44) |
| 6 | Grimms’ Fairy Tales - Brothers Grimm | 42.4 | 32 | 40 | 35 | 48 | 38 | 99,484 | Part 1 (57) |
| 7 | The Picture of Dorian Gray - Oscar Wilde | 43.1 | 51 | 15 | 65 | 63 | 40 | 76,712 | CHAPTER XI. (67) |
| 8 | A Little Princess - Frances Hodgson Burnett | 43.9 | 48 | 21 | 52 | 64 | 38 | 66,004 | Part 17 (52) |
| 9 | The Importance of Being Earnest - Oscar Wilde | 44.5 | 65 | 0 | 64 | 83 | 40 | 20,572 | Part 4 (52) |
| 10 | Alice’s Adventures in Wonderland - Lewis Carroll | 45.1 | 27 | 28 | 49 | 74 | 39 | 24,966 | CHAPTER IV. (49) |
| 11 | Siddhartha - Hermann Hesse | 45.3 | 40 | 38 | 53 | 53 | 18 | 37,365 | Part 2 (52) |
| 12 | Black Beauty - Anna Sewell | 45.4 | 30 | 42 | 44 | 55 | 44 | 56,892 | Part II (45) |
| 13 | Notes from the Underground - Fyodor Dostoevsky | 45.4 | 58 | 24 | 40 | 64 | 35 | 41,881 | Part 7 (51) |
| 14 | The Brothers Karamazov - Fyodor Dostoevsky | 46.0 | 48 | 20 | 46 | 70 | 33 | 347,520 | Chapter VI. (62) |
| 15 | The Adventures of Sherlock Holmes - Arthur Conan Doyle | 46.2 | 42 | 31 | 53 | 60 | 52 | 104,054 | Part 26 (61) |
| 16 | Crime and Punishment - Fyodor Dostoevsky | 46.6 | 48 | 17 | 50 | 74 | 39 | 202,383 | CHAPTER V (58) |
| 17 | The Secret Garden - Frances Hodgson Burnett | 46.8 | 43 | 19 | 50 | 78 | 35 | 80,239 | CHAPTER XXI. (56) |
| 18 | The Idiot - Fyodor Dostoevsky | 46.8 | 38 | 24 | 45 | 73 | 46 | 240,539 | PART IV (46) |
| 19 | Dracula - Bram Stoker | 47.2 | 38 | 32 | 44 | 66 | 42 | 159,320 | CHAPTER VII (56) |
| 20 | Anne of Green Gables - L. M. Montgomery | 47.4 | 54 | 24 | 44 | 68 | 48 | 101,638 | CHAPTER XXXIV. A Queen’s Girl (57) |
| 21 | The Hound of the Baskervilles - Arthur Conan Doyle | 47.5 | 48 | 32 | 51 | 62 | 52 | 59,342 | Chapter 2. (55) |
| 22 | Through the Looking-Glass - Lewis Carroll | 48.3 | 34 | 21 | 44 | 91 | 42 | 29,478 | Opening (53) |
| 23 | The Sign of the Four - Arthur Conan Doyle | 48.4 | 51 | 26 | 54 | 72 | 57 | 43,225 | Chapter VII (54) |
| 24 | The Mysterious Affair at Styles - Agatha Christie | 48.5 | 49 | 15 | 53 | 86 | 50 | 56,427 | CHAPTER XI. (51) |
| 25 | Narrative of the Life of Frederick Douglass - Frederick Douglass | 48.6 | 54 | 39 | 60 | 53 | 37 | 39,096 | Opening (68) |
| 26 | Peter Pan - J. M. Barrie | 48.8 | 54 | 24 | 41 | 77 | 46 | 47,040 | Chapter XII. (61) |
| 27 | Anna Karenina - Leo Tolstoy | 48.9 | 48 | 28 | 53 | 67 | 38 | 342,915 | Chapter 29 (63) |
| 28 | The Republic - Plato | 49.0 | 42 | 36 | 46 | 64 | 27 | 105,526 | Opening (64) |
| 29 | Dubliners - James Joyce | 49.9 | 59 | 24 | 62 | 71 | 42 | 67,428 | Part 19 (55) |
| 30 | The Prophet - Kahlil Gibran | 49.9 | 59 | 32 | 40 | 73 | 16 | 12,420 | Part 2 (54) |
| 31 | The Sorrows of Young Werther - Johann Wolfgang von Goethe | 50.2 | 60 | 28 | 56 | 69 | 56 | 41,242 | Part 11 (53) |
| 32 | A Room with a View - E. M. Forster | 50.6 | 54 | 15 | 52 | 90 | 55 | 66,605 | Chapter IX (55) |
| 33 | Pygmalion - George Bernard Shaw | 50.6 | 60 | 3 | 62 | 100 | 39 | 33,316 | Opening (54) |
| 34 | Emma - Jane Austen | 50.9 | 39 | 34 | 49 | 73 | 49 | 139,439 | CHAPTER XIX (68) |
| 35 | Persuasion - Jane Austen | 50.9 | 39 | 39 | 54 | 68 | 51 | 74,699 | CHAPTER XI. (67) |
| 36 | The Awakening - Kate Chopin | 51.4 | 65 | 25 | 64 | 70 | 53 | 64,178 | Part 2 (62) |
| 37 | The Time Machine - H. G. Wells | 51.5 | 65 | 29 | 57 | 70 | 53 | 32,664 | Part 3 (56) |
| 38 | A Study in Scarlet - Arthur Conan Doyle | 51.7 | 58 | 30 | 59 | 71 | 56 | 43,431 | CHAPTER I. (57) |
| 39 | The Great Gatsby - F. Scott Fitzgerald | 51.8 | 57 | 24 | 57 | 80 | 61 | 48,346 | Part 1 (58) |
| 40 | Herland - Charlotte Perkins Gilman | 51.9 | 46 | 26 | 49 | 86 | 59 | 52,646 | CHAPTER 2. (56) |
| 41 | The Jungle Book - Rudyard Kipling | 52.2 | 52 | 27 | 60 | 80 | 45 | 50,285 | Part 15 (60) |
| 42 | Great Expectations - Charles Dickens | 52.7 | 50 | 36 | 51 | 69 | 38 | 177,721 | Chapter XXIII. (68) |
| 43 | Sense and Sensibility - Jane Austen | 52.9 | 43 | 43 | 48 | 67 | 56 | 108,906 | CHAPTER XLII. (72) |
| 44 | Northanger Abbey - Jane Austen | 52.9 | 48 | 38 | 47 | 72 | 56 | 71,049 | CHAPTER 20 (72) |
| 45 | White Fang - Jack London | 53.0 | 76 | 24 | 57 | 72 | 37 | 72,828 | CHAPTER II (62) |
| 46 | Pride and Prejudice - Jane Austen | 53.2 | 46 | 38 | 47 | 73 | 58 | 121,486 | Opening (72) |
| 47 | A Christmas Carol - Charles Dickens | 53.5 | 64 | 25 | 56 | 82 | 47 | 27,595 | Part 5 (63) |
| 48 | War and Peace - Leo Tolstoy | 53.6 | 56 | 30 | 58 | 73 | 42 | 546,353 | CHAPTER IX (68) |
| 49 | The Jungle - Upton Sinclair | 54.2 | 50 | 42 | 52 | 67 | 37 | 146,522 | CHAPTER XXI (65) |
| 50 | The Odyssey - Homer | 54.5 | 47 | 57 | 41 | 54 | 52 | 120,477 | BOOK VIII (59) |
| 51 | Fathers and Sons - Ivan Turgenev | 54.6 | 69 | 26 | 41 | 84 | 62 | 76,261 | Part 1 (64) |
| 52 | The Turn of the Screw - Henry James | 54.9 | 44 | 31 | 42 | 94 | 47 | 41,734 | Part 6 (64) |
| 53 | Middlemarch - George Eliot | 55.0 | 58 | 43 | 54 | 62 | 63 | 300,682 | CHAPTER XV. (74) |
| 54 | David Copperfield - Charles Dickens | 55.0 | 49 | 34 | 52 | 79 | 45 | 340,337 | CHAPTER 23. I CORROBORATE Mr. DICK, AND  (61) |
| 55 | The Three Musketeers - Alexandre Dumas | 55.5 | 55 | 31 | 53 | 81 | 42 | 220,726 | Opening (65) |
| 56 | Frankenstein - Mary Shelley | 55.7 | 72 | 44 | 49 | 60 | 56 | 73,981 | Chapter 19 (64) |
| 57 | Treasure Island - Robert Louis Stevenson | 55.8 | 56 | 31 | 54 | 84 | 51 | 67,346 | PART FIVE--My Sea Adventure (60) |
| 58 | The Call of the Wild - Jack London | 56.1 | 78 | 33 | 63 | 71 | 50 | 31,657 | Chapter VII. The Sounding of the Call (61) |
| 59 | Jude the Obscure - Thomas Hardy | 56.2 | 57 | 27 | 54 | 88 | 57 | 143,835 | Part Second AT CHRISTMINSTER (62) |
| 60 | The Complete Works of William Shakespeare - William Shakespeare | 56.3 | 86 | 5 | 48 | 100 | 52 | 935,780 | ACT V (67) |
| 61 | Candide - Voltaire | 56.5 | 62 | 37 | 63 | 76 | 42 | 34,640 | Part 2 (61) |
| 62 | Strange Case of Dr Jekyll and Mr Hyde - Robert Louis Stevenson | 56.5 | 60 | 41 | 54 | 76 | 51 | 24,869 | Part 7 (63) |
| 63 | Little Women - Louisa May Alcott | 56.6 | 56 | 38 | 46 | 77 | 73 | 183,285 | CHAPTER FORTY (68) |
| 64 | Heart of Darkness - Joseph Conrad | 56.6 | 74 | 24 | 59 | 87 | 55 | 38,217 | Part 3 (62) |
| 65 | Adventures of Huckleberry Finn - Mark Twain | 56.7 | 47 | 29 | 36 | 100 | 28 | 102,742 | CHAPTER XXI. (60) |
| 66 | The Invisible Man - H. G. Wells | 56.9 | 72 | 18 | 58 | 96 | 47 | 48,582 | CHAPTER XII. (62) |
| 67 | The Adventures of Tom Sawyer - Mark Twain | 56.9 | 64 | 22 | 46 | 97 | 44 | 68,922 | CHAPTER XXI (68) |
| 68 | A Tale of Two Cities - Charles Dickens | 57.1 | 60 | 33 | 58 | 81 | 40 | 131,136 | CHAPTER XXIII. (72) |
| 69 | The Art of War - Sun Tzu | 57.2 | 62 | 42 | 50 | 75 | 52 | 52,961 | Chapter IX. THE ARMY ON THE MARCH (62) |
| 70 | Robinson Crusoe - Daniel Defoe | 57.3 | 33 | 76 | 37 | 51 | 35 | 75,426 | CHAPTER VIII. SURVEYS HIS POSITION (64) |
| 71 | Meditations - Marcus Aurelius | 58.4 | 76 | 38 | 33 | 80 | 36 | 65,696 | Part 4 (66) |
| 72 | The War of the Worlds - H. G. Wells | 58.6 | 74 | 32 | 64 | 80 | 52 | 59,997 | Part 10 (67) |
| 73 | Les Misérables - Victor Hugo | 59.2 | 74 | 25 | 70 | 84 | 36 | 526,525 | CHAPTER V—ORIGINALITY OF PARIS (65) |
| 74 | Madame Bovary - Gustave Flaubert | 59.8 | 71 | 29 | 60 | 89 | 68 | 114,465 | Chapter Five (79) |
| 75 | The Age of Innocence - Edith Wharton | 59.8 | 64 | 39 | 53 | 82 | 68 | 97,963 | Part 1 (75) |
| 76 | The Count of Monte Cristo - Alexandre Dumas | 59.9 | 60 | 39 | 52 | 82 | 51 | 435,915 | Chapter 47. The Dappled Grays (72) |
| 77 | Oliver Twist - Charles Dickens | 60.4 | 69 | 32 | 60 | 87 | 60 | 146,821 | Opening (72) |
| 78 | The Mayor of Casterbridge - Thomas Hardy | 60.5 | 66 | 34 | 54 | 89 | 66 | 115,125 | Part 4 (69) |
| 79 | The Prince - Niccolò Machiavelli | 60.5 | 46 | 72 | 47 | 58 | 36 | 42,623 | Opening (68) |
| 80 | The Wind in the Willows - Kenneth Grahame | 60.6 | 67 | 32 | 60 | 92 | 57 | 56,263 | Part 13 (73) |
| 81 | The Red Badge of Courage - Stephen Crane | 60.7 | 85 | 19 | 70 | 97 | 61 | 46,147 | Chapter XXII. (69) |
| 82 | The Iliad - Homer | 61.0 | 62 | 61 | 41 | 63 | 46 | 141,292 | BOOK XIX. (64) |
| 83 | Ulysses - James Joyce | 61.0 | 100 | 6 | 72 | 100 | 66 | 227,350 | Part 68 (80) |
| 84 | Walden - Henry David Thoreau | 61.3 | 66 | 49 | 48 | 75 | 54 | 101,515 | Part 12 (74) |
| 85 | Tess of the d’Urbervilles - Thomas Hardy | 62.2 | 71 | 35 | 54 | 90 | 62 | 148,646 | Chapter LIX (61) |
| 86 | Wuthering Heights - Emily Brontë | 62.2 | 74 | 28 | 53 | 98 | 70 | 113,550 | CHAPTER I (71) |
| 87 | Thus Spake Zarathustra - Friedrich Nietzsche | 63.0 | 93 | 24 | 41 | 100 | 35 | 108,704 | Chapter XLVI. The Vision and the Enigma. (65) |
| 88 | Bhagavad Gita - Vyasa | 63.4 | 94 | 24 | 62 | 100 | 47 | 19,118 | Opening (70) |
| 89 | Jane Eyre - Charlotte Brontë | 63.7 | 71 | 35 | 54 | 95 | 54 | 176,040 | Opening (70) |
| 90 | Gulliver’s Travels - Jonathan Swift | 64.9 | 59 | 68 | 55 | 66 | 68 | 87,452 | CHAPTER VI. (86) |
| 91 | The Souls of Black Folk - W. E. B. Du Bois | 65.7 | 71 | 50 | 58 | 84 | 44 | 65,978 | Part 7 (78) |
| 92 | The Last of the Mohicans - James Fenimore Cooper | 66.8 | 75 | 56 | 56 | 76 | 70 | 143,900 | CHAPTER XIII. (79) |
| 93 | The Divine Comedy - Dante Alighieri | 67.5 | 93 | 38 | 32 | 100 | 100 | 99,942 | CANTO XIX (76) |
| 94 | Leaves of Grass - Walt Whitman | 68.6 | 84 | 36 | 70 | 100 | 23 | 80,094 | BOOK XXVII (76) |
| 95 | Moby Dick - Herman Melville | 69.0 | 91 | 38 | 44 | 100 | 71 | 195,547 | CHAPTER XXXV. (82) |
| 96 | The Scarlet Letter - Nathaniel Hawthorne | 69.3 | 87 | 50 | 50 | 89 | 84 | 82,161 | Part 7 (79) |
| 97 | The Canterbury Tales - Geoffrey Chaucer | 70.8 | 100 | 37 | 47 | 100 | 49 | 259,175 | Part 60 (82) |
| 98 | Don Quixote - Miguel de Cervantes | 72.7 | 66 | 76 | 54 | 73 | 45 | 252,442 | CHAPTER XLII. (87) |
| 99 | Beyond Good and Evil - Friedrich Nietzsche | 75.1 | 82 | 60 | 59 | 97 | 47 | 45,193 | CHAPTER III. THE RELIGIOUS MOOD (82) |
| 100 | Leviathan - Thomas Hobbes | 75.3 | 90 | 63 | 33 | 92 | 12 | 168,898 | CHAPTER XII. OF RELIGION (89) |

## Arabic (1 book)

| # | Book | Score | Vocabulary | Syntax | Cohesion | Register | Predictability* | Morphology* | Tashkeel* | Voweled | Dialect | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | كليلة ودمنة - ابن المقفع | 40.9 | 46 | 40 | 70 | 0 | 58 | 54 | 84 | 5% | 0% | 45,783 | الباب باب ابن الملك وأصحابه (48) |
