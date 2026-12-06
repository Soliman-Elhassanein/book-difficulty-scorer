# Example scores

Scores for public-domain books, to show what the tool produces: 100 classics from Project Gutenberg and *Kalila wa Dimna* from Arabic Wikisource. Scores are 0–100, higher = harder; see [how-it-works.md](how-it-works.md) for the dimensions and [calibration.md](calibration.md) for the weights. Every dimension counts toward the score.

These have no reader level or verdicts. Run `books report` for tables against *your* level; it writes them to `results/`, which stays out of git. Translations are scored as the English text; the Bhagavad Gita is Edwin Arnold's translation, *The Song Celestial*.

## English (100 books)

| # | Book | Score | Vocabulary | Syntax | Variety | Cohesion | Predictability | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|
| 1 | The Analects - Confucius | 36.8 | 53 | 11 | 14 | 58 | 60 | 28,698 | CHAPTER I. 1. The Master said, 'Is it no (44) |
| 2 | The Wonderful Wizard of Oz - L. Frank Baum | 37.1 | 23 | 35 | 38 | 54 | 42 | 39,742 | Chapter XX (43) |
| 3 | The Trial - Franz Kafka | 37.2 | 20 | 40 | 43 | 48 | 35 | 80,444 | Chapter Two (41) |
| 4 | The Yellow Wallpaper - Charlotte Perkins Gilman | 40.0 | 40 | 23 | 36 | 54 | 66 | 6,146 | Part 1 (48) |
| 5 | The Picture of Dorian Gray - Oscar Wilde | 41.6 | 51 | 15 | 40 | 77 | 63 | 76,712 | CHAPTER XI. (65) |
| 6 | Metamorphosis - Franz Kafka | 41.7 | 18 | 50 | 55 | 48 | 41 | 20,103 | Part 5 (46) |
| 7 | The Importance of Being Earnest - Oscar Wilde | 42.4 | 65 | 0 | 40 | 76 | 83 | 20,572 | Part 4 (49) |
| 8 | Grimms’ Fairy Tales - Brothers Grimm | 42.6 | 32 | 40 | 38 | 43 | 48 | 99,484 | Part 1 (55) |
| 9 | A Little Princess - Frances Hodgson Burnett | 43.0 | 48 | 21 | 38 | 66 | 64 | 66,004 | Part 17 (50) |
| 10 | Alice’s Adventures in Wonderland - Lewis Carroll | 43.4 | 27 | 28 | 39 | 54 | 74 | 24,966 | CHAPTER IV. (47) |
| 11 | Siddhartha - Hermann Hesse | 43.4 | 40 | 38 | 18 | 55 | 53 | 37,365 | Part 2 (49) |
| 12 | The Brothers Karamazov - Fyodor Dostoevsky | 45.0 | 48 | 20 | 33 | 61 | 70 | 347,520 | Chapter VI. (61) |
| 13 | Black Beauty - Anna Sewell | 45.1 | 30 | 42 | 44 | 52 | 55 | 56,892 | Part II (46) |
| 14 | The Secret Garden - Frances Hodgson Burnett | 45.2 | 43 | 19 | 35 | 63 | 78 | 80,239 | CHAPTER XXI. (54) |
| 15 | Notes from the Underground - Fyodor Dostoevsky | 45.3 | 58 | 24 | 35 | 57 | 64 | 41,881 | Part 7 (51) |
| 16 | Crime and Punishment - Fyodor Dostoevsky | 45.6 | 48 | 17 | 39 | 65 | 74 | 202,383 | CHAPTER V (58) |
| 17 | The Adventures of Sherlock Holmes - Arthur Conan Doyle | 46.2 | 42 | 31 | 52 | 67 | 60 | 104,054 | Part 26 (59) |
| 18 | The Idiot - Fyodor Dostoevsky | 46.3 | 38 | 24 | 46 | 61 | 73 | 240,539 | PART IV (46) |
| 19 | Through the Looking-Glass - Lewis Carroll | 46.8 | 34 | 21 | 42 | 57 | 91 | 29,478 | Opening (51) |
| 20 | Dracula - Bram Stoker | 46.9 | 38 | 32 | 42 | 59 | 66 | 159,320 | CHAPTER VII (55) |
| 21 | Anne of Green Gables - L. M. Montgomery | 47.5 | 54 | 24 | 48 | 60 | 68 | 101,638 | CHAPTER XXXIV. A Queen’s Girl (56) |
| 22 | The Mysterious Affair at Styles - Agatha Christie | 47.5 | 49 | 15 | 50 | 70 | 86 | 56,427 | CHAPTER XI. (50) |
| 23 | The Hound of the Baskervilles - Arthur Conan Doyle | 47.6 | 48 | 32 | 52 | 68 | 62 | 59,342 | Chapter 2. (56) |
| 24 | Narrative of the Life of Frederick Douglass - Frederick Douglass | 47.6 | 54 | 39 | 37 | 65 | 53 | 39,096 | Opening (67) |
| 25 | Anna Karenina - Leo Tolstoy | 47.7 | 48 | 28 | 38 | 62 | 67 | 342,915 | Chapter 29 (62) |
| 26 | The Republic - Plato | 47.7 | 42 | 36 | 27 | 56 | 64 | 105,526 | Opening (61) |
| 27 | Pygmalion - George Bernard Shaw | 47.9 | 60 | 3 | 39 | 74 | 100 | 33,316 | Opening (51) |
| 28 | The Sign of the Four - Arthur Conan Doyle | 48.3 | 51 | 26 | 57 | 70 | 72 | 43,225 | Chapter VII (54) |
| 29 | Dubliners - James Joyce | 48.4 | 59 | 24 | 42 | 69 | 71 | 67,428 | Part 11 (54) |
| 30 | The Prophet - Kahlil Gibran | 48.5 | 59 | 32 | 16 | 54 | 73 | 12,420 | Part 2 (53) |
| 31 | Peter Pan - J. M. Barrie | 48.6 | 54 | 24 | 46 | 59 | 77 | 47,040 | Chapter XII. (62) |
| 32 | A Room with a View - E. M. Forster | 49.8 | 54 | 15 | 55 | 70 | 90 | 66,605 | Chapter III (54) |
| 33 | The Sorrows of Young Werther - Johann Wolfgang von Goethe | 50.1 | 60 | 28 | 56 | 70 | 69 | 41,242 | Part 11 (54) |
| 34 | Emma - Jane Austen | 50.4 | 39 | 34 | 49 | 65 | 73 | 139,439 | CHAPTER XIX (69) |
| 35 | Persuasion - Jane Austen | 50.5 | 39 | 39 | 51 | 67 | 68 | 74,699 | CHAPTER XI. (67) |
| 36 | The Awakening - Kate Chopin | 50.6 | 65 | 25 | 53 | 74 | 70 | 64,178 | Part 2 (62) |
| 37 | The Jungle Book - Rudyard Kipling | 50.6 | 52 | 27 | 45 | 67 | 80 | 50,285 | Part 15 (57) |
| 38 | The Time Machine - H. G. Wells | 51.3 | 65 | 29 | 53 | 70 | 70 | 32,664 | Part 3 (56) |
| 39 | A Study in Scarlet - Arthur Conan Doyle | 51.3 | 58 | 30 | 56 | 72 | 71 | 43,431 | CHAPTER I. (57) |
| 40 | The Great Gatsby - F. Scott Fitzgerald | 51.4 | 57 | 24 | 61 | 70 | 80 | 48,346 | Part 1 (58) |
| 41 | Herland - Charlotte Perkins Gilman | 51.4 | 46 | 26 | 59 | 64 | 86 | 52,646 | CHAPTER 2. (58) |
| 42 | Great Expectations - Charles Dickens | 51.7 | 50 | 36 | 38 | 60 | 69 | 177,721 | Chapter XXIII. (67) |
| 43 | White Fang - Jack London | 51.9 | 76 | 24 | 37 | 68 | 72 | 72,828 | CHAPTER II (60) |
| 44 | War and Peace - Leo Tolstoy | 52.2 | 56 | 30 | 42 | 65 | 73 | 546,353 | CHAPTER IX (63) |
| 45 | A Christmas Carol - Charles Dickens | 52.4 | 64 | 25 | 47 | 68 | 82 | 27,595 | Part 5 (62) |
| 46 | Sense and Sensibility - Jane Austen | 53.2 | 43 | 43 | 56 | 64 | 67 | 108,906 | CHAPTER XLII. (71) |
| 47 | Northanger Abbey - Jane Austen | 53.2 | 48 | 38 | 56 | 63 | 72 | 71,049 | CHAPTER 20 (73) |
| 48 | The Jungle - Upton Sinclair | 53.2 | 50 | 42 | 37 | 61 | 67 | 146,522 | CHAPTER XXI (63) |
| 49 | Pride and Prejudice - Jane Austen | 53.5 | 46 | 38 | 58 | 64 | 73 | 121,486 | Opening (70) |
| 50 | David Copperfield - Charles Dickens | 54.0 | 49 | 34 | 45 | 63 | 79 | 340,337 | CHAPTER 55. TEMPEST (60) |
| 51 | The Turn of the Screw - Henry James | 54.3 | 44 | 31 | 47 | 63 | 94 | 41,734 | Part 6 (63) |
| 52 | The Three Musketeers - Alexandre Dumas | 54.3 | 55 | 31 | 42 | 64 | 81 | 220,726 | Opening (63) |
| 53 | Treasure Island - Robert Louis Stevenson | 55.0 | 56 | 31 | 51 | 67 | 84 | 67,346 | PART FIVE--My Sea Adventure (60) |
| 54 | Candide - Voltaire | 55.0 | 62 | 37 | 42 | 69 | 76 | 34,640 | Part 2 (60) |
| 55 | Adventures of Huckleberry Finn - Mark Twain | 55.0 | 47 | 29 | 28 | 51 | 100 | 102,742 | CHAPTER XXI. (59) |
| 56 | The Invisible Man - H. G. Wells | 55.3 | 72 | 18 | 47 | 69 | 96 | 48,582 | CHAPTER XII. (60) |
| 57 | The Odyssey - Homer | 55.4 | 47 | 57 | 52 | 51 | 54 | 120,477 | BOOK IX (60) |
| 58 | The Call of the Wild - Jack London | 55.4 | 78 | 33 | 50 | 71 | 71 | 31,657 | Chapter VII. The Sounding of the Call (60) |
| 59 | Fathers and Sons - Ivan Turgenev | 55.5 | 69 | 26 | 62 | 63 | 84 | 76,261 | Part 1 (65) |
| 60 | Middlemarch - George Eliot | 55.6 | 58 | 43 | 63 | 64 | 62 | 300,682 | CHAPTER XV. (74) |
| 61 | Jude the Obscure - Thomas Hardy | 55.6 | 57 | 27 | 57 | 69 | 88 | 143,835 | Part Second AT CHRISTMINSTER (62) |
| 62 | A Tale of Two Cities - Charles Dickens | 55.6 | 60 | 33 | 40 | 66 | 81 | 131,136 | CHAPTER XXIII. (70) |
| 63 | The Complete Works of William Shakespeare - William Shakespeare | 55.7 | 86 | 5 | 52 | 67 | 100 | 935,780 | ACT V (69) |
| 64 | Heart of Darkness - Joseph Conrad | 55.9 | 74 | 24 | 55 | 72 | 87 | 38,217 | Part 3 (61) |
| 65 | The Adventures of Tom Sawyer - Mark Twain | 55.9 | 64 | 22 | 44 | 64 | 97 | 68,922 | CHAPTER XXI (68) |
| 66 | Strange Case of Dr Jekyll and Mr Hyde - Robert Louis Stevenson | 56.1 | 60 | 41 | 51 | 66 | 76 | 24,869 | Part 7 (64) |
| 67 | Frankenstein - Mary Shelley | 56.9 | 72 | 44 | 56 | 66 | 60 | 73,981 | Chapter 4 (65) |
| 68 | Les Misérables - Victor Hugo | 56.9 | 74 | 25 | 36 | 76 | 84 | 526,525 | CHAPTER XXIII—ORESTES FASTING AND PYLADE (62) |
| 69 | The Art of War - Sun Tzu | 57.0 | 62 | 42 | 52 | 61 | 75 | 52,961 | Chapter IX. THE ARMY ON THE MARCH (62) |
| 70 | Robinson Crusoe - Daniel Defoe | 57.3 | 33 | 76 | 35 | 38 | 51 | 75,426 | CHAPTER VIII. SURVEYS HIS POSITION (64) |
| 71 | Little Women - Louisa May Alcott | 57.6 | 56 | 38 | 73 | 62 | 77 | 183,285 | CHAPTER FORTY (68) |
| 72 | The War of the Worlds - H. G. Wells | 57.6 | 74 | 32 | 52 | 71 | 80 | 59,997 | Part 10 (66) |
| 73 | Meditations - Marcus Aurelius | 58.5 | 76 | 38 | 36 | 48 | 80 | 65,696 | Part 4 (65) |
| 74 | The Count of Monte Cristo - Alexandre Dumas | 59.4 | 60 | 39 | 51 | 63 | 82 | 435,915 | Chapter 47. The Dappled Grays (71) |
| 75 | The Red Badge of Courage - Stephen Crane | 59.5 | 85 | 19 | 61 | 80 | 97 | 46,147 | Chapter XXII. (69) |
| 76 | Madame Bovary - Gustave Flaubert | 59.6 | 71 | 29 | 68 | 75 | 89 | 114,465 | Chapter Five (78) |
| 77 | The Wind in the Willows - Kenneth Grahame | 59.6 | 67 | 32 | 57 | 69 | 92 | 56,263 | Part 13 (71) |
| 78 | Oliver Twist - Charles Dickens | 59.7 | 69 | 32 | 60 | 67 | 87 | 146,821 | Opening (70) |
| 79 | Ulysses - James Joyce | 59.7 | 100 | 6 | 66 | 81 | 100 | 227,350 | Part 47 (80) |
| 80 | The Prince - Niccolò Machiavelli | 60.0 | 46 | 72 | 36 | 49 | 58 | 42,623 | Opening (66) |
| 81 | The Age of Innocence - Edith Wharton | 60.2 | 64 | 39 | 68 | 67 | 82 | 97,963 | Part 1 (75) |
| 82 | The Mayor of Casterbridge - Thomas Hardy | 60.5 | 66 | 34 | 66 | 69 | 89 | 115,125 | Part 4 (70) |
| 83 | Walden - Henry David Thoreau | 61.5 | 66 | 49 | 54 | 58 | 75 | 101,515 | Part 12 (73) |
| 84 | The Iliad - Homer | 61.6 | 62 | 61 | 46 | 50 | 63 | 141,292 | BOOK XIX. (66) |
| 85 | Bhagavad Gita - Vyasa | 61.8 | 94 | 24 | 47 | 72 | 100 | 19,118 | Opening (70) |
| 86 | Thus Spake Zarathustra - Friedrich Nietzsche | 62.0 | 93 | 24 | 35 | 53 | 100 | 108,704 | Chapter XXXIV. Self-Surpassing. (64) |
| 87 | Tess of the d’Urbervilles - Thomas Hardy | 62.1 | 71 | 35 | 62 | 68 | 90 | 148,646 | Chapter LIX (61) |
| 88 | Wuthering Heights - Emily Brontë | 62.4 | 74 | 28 | 70 | 72 | 98 | 113,550 | CHAPTER I (73) |
| 89 | Jane Eyre - Charlotte Brontë | 63.0 | 71 | 35 | 54 | 69 | 95 | 176,040 | CHAPTER VII (70) |
| 90 | The Souls of Black Folk - W. E. B. Du Bois | 64.5 | 71 | 50 | 44 | 62 | 84 | 65,978 | Part 7 (75) |
| 91 | Leaves of Grass - Walt Whitman | 65.2 | 84 | 36 | 23 | 72 | 100 | 80,094 | BOOK XXXIV. SANDS AT SEVENTY (74) |
| 92 | Gulliver’s Travels - Jonathan Swift | 65.7 | 59 | 68 | 68 | 60 | 66 | 87,452 | CHAPTER VI. (86) |
| 93 | The Last of the Mohicans - James Fenimore Cooper | 67.8 | 75 | 56 | 70 | 70 | 76 | 143,900 | CHAPTER XIII. (80) |
| 94 | Moby Dick - Herman Melville | 69.8 | 91 | 38 | 71 | 57 | 100 | 195,547 | CHAPTER XXXV. (84) |
| 95 | The Canterbury Tales - Geoffrey Chaucer | 70.5 | 100 | 37 | 49 | 60 | 100 | 259,175 | Part 60 (80) |
| 96 | The Divine Comedy - Dante Alighieri | 70.9 | 93 | 38 | 100 | 60 | 100 | 99,942 | CANTO XI (76) |
| 97 | The Scarlet Letter - Nathaniel Hawthorne | 71.0 | 87 | 50 | 84 | 66 | 89 | 82,161 | Part 2 (81) |
| 98 | Don Quixote - Miguel de Cervantes | 72.1 | 66 | 76 | 45 | 51 | 73 | 252,442 | CHAPTER XLII. (86) |
| 99 | Beyond Good and Evil - Friedrich Nietzsche | 73.6 | 82 | 60 | 47 | 59 | 97 | 45,193 | CHAPTER III. THE RELIGIOUS MOOD (81) |
| 100 | Leviathan - Thomas Hobbes | 74.2 | 90 | 63 | 12 | 44 | 92 | 168,898 | CHAPTER XII. OF RELIGION (87) |

## Arabic (1 book)

| # | Book | Score | Vocabulary | Syntax | Variety | Cohesion | Predictability | Morphology | Tashkeel | Register | Voweled | Dialect | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | كليلة ودمنة - ابن المقفع | 45.3 | 50 | 40 | 23 | 53 | 58 | 54 | 84 | 0 | 5% | 0% | 45,783 | الباب باب الأسد والشغبر الناسك وهو ابن آ (49) |
