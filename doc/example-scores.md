# Example scores

Scores for public-domain books, to show what the tool produces: 100 classics from Project Gutenberg (English, calibration v8) and *Kalila wa Dimna* from Arabic Wikisource (Arabic v8). Scores are 0–100, higher = harder. See [how-it-works.md](how-it-works.md) for the measures and [training.md](training.md) for how the English weights were fitted.

**English** books are scored on 17 components plus length (see [training.md](training.md)). The table shows the three components that add the most to each book's score (weight × component score), the estimated Lexile and ATOS (our estimates in those systems' units, not official measures; see [external-benchmark.md](external-benchmark.md)), and the hardest chapter. Every book in the library database stores all 18 component scores (`dim_*`) and their raw measures (`raw_*`).

These have no reader level or verdicts; run `books check FILE` or `books next` to see books against *your* level.

## English (100 books)

| # | Book | Score | Est. Lexile | Est. ATOS | Words | Biggest factors (component score) | Hardest part |
|---|---|---|---|---|---|---|---|
| 1 | The Wonderful Wizard of Oz - L. Frank Baum | 48.3 | 1041 | 6.3 | 39,741 | long book (62), the hardest sentences (neural model) (66), abstract words (41) | Chapter XIII (46) |
| 2 | The Yellow Wallpaper - Charlotte Perkins Gilman | 48.5 | 934 | 5.6 | 6,146 | unpredictable phrasing (58), the hardest sentences (neural model) (66), a layer of very late-learned words (48) | Part 1 (63) |
| 3 | Alice’s Adventures in Wonderland - Lewis Carroll | 53.5 | 1030 | 6.3 | 26,661 | long book (54), the hardest sentences (neural model) (67), unpredictable phrasing (50) | CHAPTER III. (59) |
| 4 | Grimms’ Fairy Tales - Brothers Grimm | 54.9 | 1133 | 7.2 | 101,625 | long book (81), the hardest sentences (neural model) (67), unpredictable phrasing (41) | Part 1 (58) |
| 5 | The Importance of Being Earnest - Oscar Wilde | 55.3 | 610 | 6.4 | 20,572 | abstract words (73), a layer of very late-learned words (55), unpredictable phrasing (58) | Part 7 (66) |
| 6 | Through the Looking-Glass - Lewis Carroll | 56.1 | 933 | 5.8 | 29,971 | unpredictable phrasing (70), long book (56), the hardest sentences (neural model) (67) | Opening (68) |
| 7 | Metamorphosis - Franz Kafka | 57.2 | 1220 | 7.6 | 21,996 | long book (50), the hardest sentences (neural model) (67), unpredictable phrasing (45) | Part 6 (59) |
| 8 | The Secret Garden - Frances Hodgson Burnett | 57.6 | 890 | 6.2 | 80,787 | long book (77), unpredictable phrasing (62), the hardest sentences (neural model) (66) | CHAPTER I. (58) |
| 9 | Pygmalion - George Bernard Shaw | 58.5 | 700 | 6.5 | 33,675 | unpredictable phrasing (79), long book (58), a layer of very late-learned words (57) | Opening (98) |
| 10 | A Little Princess - Frances Hodgson Burnett | 58.8 | 924 | 6.7 | 66,821 | long book (73), unpredictable phrasing (53), the hardest sentences (neural model) (66) | Part 7 (58) |
| 11 | Black Beauty - Anna Sewell | 59.4 | 1158 | 7.3 | 60,134 | long book (70), the hardest sentences (neural model) (67), unpredictable phrasing (48) | Part II (54) |
| 12 | The Prophet - Kahlil Gibran | 59.4 | 1053 | 6.6 | 12,524 | the hardest sentences (neural model) (100), a layer of very late-learned words (58), unpredictable phrasing (60) | Part 3 (64) |
| 13 | The Jungle Book - Rudyard Kipling | 59.8 | 1014 | 6.3 | 51,612 | long book (67), unpredictable phrasing (79), the hardest sentences (neural model) (67) | Part 15 (66) |
| 14 | Peter Pan - J. M. Barrie | 62.4 | 982 | 6.7 | 47,336 | long book (66), unpredictable phrasing (66), the hardest sentences (neural model) (67) | Chapter XII. (84) |
| 15 | Dubliners - James Joyce | 63.3 | 944 | 7.1 | 67,784 | long book (73), unpredictable phrasing (60), a layer of very late-learned words (54) | Part 16 (70) |
| 16 | The Trial - Franz Kafka | 64.1 | 1096 | 8.1 | 82,750 | long book (77), the hardest sentences (neural model) (67), abstract words (59) | Chapter Seven (62) |
| 17 | Adventures of Huckleberry Finn - Mark Twain | 64.7 | 1069 | 7.0 | 111,704 | long book (83), unpredictable phrasing (85), the hardest sentences (neural model) (67) | CHAPTER XXI. (66) |
| 18 | The Picture of Dorian Gray - Oscar Wilde | 65.1 | 866 | 7.3 | 79,562 | long book (76), a layer of very late-learned words (58), the hardest sentences (neural model) (67) | CHAPTER XI. (85) |
| 19 | The Sign of the Four - Arthur Conan Doyle | 65.2 | 966 | 7.3 | 43,225 | long book (64), a layer of very late-learned words (57), unpredictable phrasing (58) | Chapter I (76) |
| 20 | The Invisible Man - H. G. Wells | 66.4 | 910 | 7.1 | 48,669 | long book (66), unpredictable phrasing (78), a layer of very late-learned words (56) | CHAPTER XXVI. (75) |
| 21 | White Fang - Jack London | 66.7 | 980 | 7.6 | 72,923 | long book (74), a layer of very late-learned words (60), unpredictable phrasing (62) | CHAPTER III (72) |
| 22 | The Great Gatsby - F. Scott Fitzgerald | 66.8 | 953 | 7.1 | 48,428 | long book (66), unpredictable phrasing (68), a layer of very late-learned words (52) | Part 1 (80) |
| 23 | The Analects - Confucius | 66.8 | 798 | 7.2 | 28,698 | a layer of very late-learned words (70), unpredictable phrasing (70), long book (55) | CHAPTER I. 1. The Master said, 'Is it no (82) |
| 24 | Anne of Green Gables - L. M. Montgomery | 67.1 | 952 | 7.4 | 102,589 | long book (82), unpredictable phrasing (60), a layer of very late-learned words (51) | CHAPTER IX. Mrs. Rachel Lynde Is Properl (74) |
| 25 | Siddhartha - Hermann Hesse | 67.1 | 1113 | 7.6 | 39,311 | the hardest sentences (neural model) (100), long book (62), unpredictable phrasing (64) | Part 7 (73) |
| 26 | The Call of the Wild - Jack London | 67.1 | 1084 | 7.4 | 32,028 | unpredictable phrasing (70), long book (57), a layer of very late-learned words (57) | Chapter III. The Dominant Primordial Bea (75) |
| 27 | The Mysterious Affair at Styles - Agatha Christie | 67.4 | 842 | 7.3 | 56,510 | long book (69), a layer of very late-learned words (58), unpredictable phrasing (61) | CHAPTER VII. (68) |
| 28 | A Study in Scarlet - Arthur Conan Doyle | 67.9 | 1023 | 7.8 | 43,597 | long book (64), a layer of very late-learned words (60), unpredictable phrasing (55) | CHAPTER II. (72) |
| 29 | The Adventures of Sherlock Holmes - Arthur Conan Doyle | 68.2 | 1019 | 8.0 | 104,698 | long book (82), a layer of very late-learned words (56), the hardest sentences (neural model) (67) | Part 26 (70) |
| 30 | The Awakening - Kate Chopin | 68.2 | 958 | 7.5 | 64,178 | long book (72), a layer of very late-learned words (59), unpredictable phrasing (62) | Part 2 (78) |
| 31 | The Hound of the Baskervilles - Arthur Conan Doyle | 68.4 | 1023 | 7.9 | 59,342 | long book (70), a layer of very late-learned words (61), the hardest sentences (neural model) (67) | Chapter 2. (79) |
| 32 | The Adventures of Tom Sawyer - Mark Twain | 68.9 | 989 | 7.4 | 71,653 | long book (74), unpredictable phrasing (74), a layer of very late-learned words (55) | CHAPTER XXI (89) |
| 33 | The Jungle - Upton Sinclair | 69.4 | 1160 | 8.7 | 150,946 | long book (90), a layer of very late-learned words (54), the hardest sentences (neural model) (71) | CHAPTER XXXI (70) |
| 34 | Dracula - Bram Stoker | 69.5 | 1043 | 7.9 | 160,642 | long book (91), unpredictable phrasing (58), the hardest sentences (neural model) (67) | CHAPTER XVIII (70) |
| 35 | Notes from the Underground - Fyodor Dostoevsky | 69.5 | 1030 | 8.2 | 44,351 | long book (64), a layer of very late-learned words (65), abstract words (75) | Part 3 (86) |
| 36 | Treasure Island - Robert Louis Stevenson | 69.5 | 1067 | 7.5 | 68,633 | long book (73), unpredictable phrasing (75), a layer of very late-learned words (54) | PART FIVE--My Sea Adventure (70) |
| 37 | Narrative of the Life of Frederick Douglass - Frederick Douglass | 69.6 | 1107 | 8.6 | 40,635 | long book (62), a layer of very late-learned words (66), the hardest sentences (neural model) (76) | Opening (92) |
| 38 | A Christmas Carol - Charles Dickens | 69.8 | 1013 | 6.9 | 28,752 | the hardest sentences (neural model) (100), unpredictable phrasing (69), long book (55) | Part 5 (78) |
| 39 | The Time Machine - H. G. Wells | 71.0 | 1020 | 7.8 | 32,749 | long book (58), a layer of very late-learned words (63), unpredictable phrasing (66) | Part 6 (79) |
| 40 | Crime and Punishment - Fyodor Dostoevsky | 72.3 | 907 | 8.0 | 204,732 | long book (96), unpredictable phrasing (68), a layer of very late-learned words (55) | CHAPTER V (79) |
| 41 | A Room with a View - E. M. Forster | 73.0 | 853 | 7.2 | 66,781 | long book (73), unpredictable phrasing (82), a layer of very late-learned words (58) | Chapter VI (76) |
| 42 | The War of the Worlds - H. G. Wells | 73.7 | 1063 | 8.1 | 60,505 | long book (71), unpredictable phrasing (73), a layer of very late-learned words (62) | Part 14 (85) |
| 43 | The Red Badge of Courage - Stephen Crane | 74.0 | 901 | 7.6 | 46,146 | unpredictable phrasing (81), long book (65), a layer of very late-learned words (64) | Chapter XXII. (88) |
| 44 | The Brothers Karamazov - Fyodor Dostoevsky | 74.2 | 936 | 8.6 | 351,909 | long book (100), unpredictable phrasing (67), a layer of very late-learned words (60) | Chapter VI. (82) |
| 45 | Heart of Darkness - Joseph Conrad | 74.3 | 989 | 7.7 | 38,654 | unpredictable phrasing (77), long book (61), a layer of very late-learned words (62) | Part 6 (83) |
| 46 | Herland - Charlotte Perkins Gilman | 74.4 | 984 | 7.9 | 53,161 | long book (68), unpredictable phrasing (76), a layer of very late-learned words (58) | CHAPTER 7. (85) |
| 47 | The Idiot - Fyodor Dostoevsky | 74.7 | 973 | 8.5 | 243,580 | long book (100), unpredictable phrasing (60), abstract words (68) | PART II (65) |
| 48 | Anna Karenina - Leo Tolstoy | 74.7 | 1011 | 8.7 | 351,442 | long book (100), unpredictable phrasing (62), a layer of very late-learned words (56) | Chapter 29 (79) |
| 49 | The Wind in the Willows - Kenneth Grahame | 75.3 | 1099 | 7.7 | 59,449 | long book (70), the hardest sentences (neural model) (97), unpredictable phrasing (69) | Part 14 (82) |
| 50 | Strange Case of Dr Jekyll and Mr Hyde - Robert Louis Stevenson | 75.3 | 1169 | 8.2 | 25,685 | the hardest sentences (neural model) (100), a layer of very late-learned words (63), long book (53) | Part 7 (81) |
| 51 | Candide - Voltaire | 77.8 | 1108 | 8.2 | 35,708 | the hardest sentences (neural model) (99), a layer of very late-learned words (69), long book (60) | Part 2 (82) |
| 52 | The Odyssey - Homer | 77.9 | 1276 | 8.9 | 129,496 | long book (86), the hardest sentences (neural model) (100), a layer of very late-learned words (53) | Opening (80) |
| 53 | War and Peace - Leo Tolstoy | 78.7 | 1049 | 9.5 | 565,775 | long book (100), unpredictable phrasing (65), a layer of very late-learned words (61) | CHAPTER XXVII (85) |
| 54 | The Sorrows of Young Werther - Johann Wolfgang von Goethe | 78.8 | 1049 | 8.3 | 42,572 | the hardest sentences (neural model) (100), long book (63), a layer of very late-learned words (67) | Part 11 (88) |
| 55 | Jude the Obscure - Thomas Hardy | 79.0 | 1012 | 8.4 | 146,273 | long book (89), unpredictable phrasing (72), a layer of very late-learned words (62) | Part Second AT CHRISTMINSTER (87) |
| 56 | Robinson Crusoe - Daniel Defoe | 79.4 | 1532 | 11.5 | 121,212 | long book (85), the hardest sentences (neural model) (100), a layer of very late-learned words (57) | CHAPTER XII. A CAVE RETREAT (81) |
| 57 | Great Expectations - Charles Dickens | 79.6 | 1112 | 8.6 | 184,084 | long book (94), the hardest sentences (neural model) (100), a layer of very late-learned words (58) | Chapter XXXIV. (86) |
| 58 | The Turn of the Screw - Henry James | 80.3 | 1057 | 8.0 | 42,564 | unpredictable phrasing (80), the hardest sentences (neural model) (100), long book (63) | Part 6 (88) |
| 59 | Little Women - Louisa May Alcott | 81.0 | 1115 | 8.4 | 186,013 | long book (94), unpredictable phrasing (71), the hardest sentences (neural model) (73) | CHAPTER FORTY-FIVE (91) |
| 60 | A Tale of Two Cities - Charles Dickens | 81.4 | 1096 | 8.6 | 136,461 | long book (88), the hardest sentences (neural model) (100), unpredictable phrasing (72) | CHAPTER IV. (81) |
| 61 | The Iliad - Homer | 81.7 | 1326 | 9.3 | 154,094 | long book (90), the hardest sentences (neural model) (100), unpredictable phrasing (66) | BOOK XVII. (79) |
| 62 | Fathers and Sons - Ivan Turgenev | 82.1 | 1039 | 8.5 | 80,287 | long book (76), the hardest sentences (neural model) (96), a layer of very late-learned words (67) | Part 12 (98) |
| 63 | Madame Bovary - Gustave Flaubert | 82.8 | 1043 | 8.2 | 116,281 | long book (84), the hardest sentences (neural model) (100), unpredictable phrasing (77) | Chapter Fourteen (87) |
| 64 | Oliver Twist - Charles Dickens | 83.3 | 1112 | 8.7 | 157,793 | long book (90), the hardest sentences (neural model) (100), a layer of very late-learned words (62) | Opening (99) |
| 65 | David Copperfield - Charles Dickens | 83.4 | 1095 | 8.9 | 353,507 | long book (100), the hardest sentences (neural model) (99), unpredictable phrasing (64) | CHAPTER 49. I AM INVOLVED IN MYSTERY (88) |
| 66 | The Art of War - Sun Tzu | 83.4 | 1121 | 9.8 | 53,523 | long book (68), a layer of very late-learned words (73), unpredictable phrasing (75) | Chapter VIII. VARIATION OF TACTICS (93) |
| 67 | The Three Musketeers - Alexandre Dumas | 83.9 | 1051 | 9.0 | 227,897 | long book (98), the hardest sentences (neural model) (96), a layer of very late-learned words (66) | Chapter III. (86) |
| 68 | Northanger Abbey - Jane Austen | 84.5 | 1167 | 9.2 | 77,395 | long book (76), the hardest sentences (neural model) (100), a layer of very late-learned words (64) | CHAPTER 23 (95) |
| 69 | The Republic - Plato | 85.1 | 1164 | 9.8 | 124,813 | long book (86), the hardest sentences (neural model) (100), abstract words (84) | Opening (89) |
| 70 | The Age of Innocence - Edith Wharton | 85.4 | 1137 | 8.8 | 101,879 | long book (81), the hardest sentences (neural model) (100), unpredictable phrasing (68) | Part 5 (94) |
| 71 | Frankenstein - Mary Shelley | 85.4 | 1186 | 9.8 | 75,117 | long book (75), the hardest sentences (neural model) (100), a layer of very late-learned words (72) | Chapter 2 (92) |
| 72 | Les Misérables - Victor Hugo | 86.3 | 1035 | 9.7 | 567,201 | long book (100), the hardest sentences (neural model) (100), a layer of very late-learned words (72) | CHAPTER I—THE SURFACE OF THE QUESTION (90) |
| 73 | The Souls of Black Folk - W. E. B. Du Bois | 86.3 | 1228 | 9.7 | 68,909 | long book (73), the hardest sentences (neural model) (100), unpredictable phrasing (77) | Part 18 (94) |
| 74 | Persuasion - Jane Austen | 86.6 | 1160 | 9.2 | 83,604 | long book (77), the hardest sentences (neural model) (100), abstract words (81) | CHAPTER IV. (98) |
| 75 | The Count of Monte Cristo - Alexandre Dumas | 87.3 | 1146 | 9.9 | 460,913 | long book (100), the hardest sentences (neural model) (100), a layer of very late-learned words (66) | Chapter 6. The Deputy Procureur du Roi (100) |
| 76 | Walden - Henry David Thoreau | 87.3 | 1278 | 9.8 | 116,124 | long book (84), the hardest sentences (neural model) (100), unpredictable phrasing (73) | Part 34 (89) |
| 77 | The Prince - Niccolò Machiavelli | 87.5 | 1404 | 11.1 | 49,725 | long book (67), the hardest sentences (neural model) (100), a layer of very late-learned words (72) | CHAPTER XV. (100) |
| 78 | Bhagavad Gita - Vyasa | 87.5 | 1038 | 7.7 | 20,157 | unpredictable phrasing (100), the hardest sentences (neural model) (100), a layer of very late-learned words (70) | CHAPTER V (97) |
| 79 | Emma - Jane Austen | 87.7 | 1126 | 9.2 | 156,058 | long book (90), the hardest sentences (neural model) (100), abstract words (83) | CHAPTER XIV (93) |
| 80 | Wuthering Heights - Emily Brontë | 87.9 | 1071 | 8.5 | 116,230 | long book (84), unpredictable phrasing (78), the hardest sentences (neural model) (99) | CHAPTER I (100) |
| 81 | The Mayor of Casterbridge - Thomas Hardy | 87.9 | 1080 | 8.6 | 117,101 | long book (84), unpredictable phrasing (82), the hardest sentences (neural model) (100) | Part 36 (96) |
| 82 | Pride and Prejudice - Jane Austen | 88.1 | 1134 | 9.5 | 125,958 | long book (86), the hardest sentences (neural model) (100), abstract words (83) | CHAPTER XXXVI. (100) |
| 83 | Sense and Sensibility - Jane Austen | 88.4 | 1199 | 9.8 | 118,389 | long book (84), the hardest sentences (neural model) (100), abstract words (83) | CHAPTER XXXIX. (94) |
| 84 | Jane Eyre - Charlotte Brontë | 89.1 | 1147 | 9.3 | 186,572 | long book (94), the hardest sentences (neural model) (100), unpredictable phrasing (74) | CHAPTER VII (94) |
| 85 | Tess of the d’Urbervilles - Thomas Hardy | 89.2 | 1112 | 8.9 | 151,998 | long book (90), unpredictable phrasing (79), the hardest sentences (neural model) (100) | Chapter LIX (83) |
| 86 | Leaves of Grass - Walt Whitman | 89.2 | 1319 | 10.0 | 122,210 | long book (85), unpredictable phrasing (100), the hardest sentences (neural model) (100) | BOOK XXXIV. SANDS AT SEVENTY (100) |
| 87 | Thus Spake Zarathustra - Friedrich Nietzsche | 90.3 | 1041 | 8.5 | 111,847 | unpredictable phrasing (100), long book (83), the hardest sentences (neural model) (100) | Chapter XXXIV. Self-Surpassing. (100) |
| 88 | Ulysses - James Joyce | 90.6 | 854 | 8.3 | 263,582 | long book (100), unpredictable phrasing (100), the hardest sentences (neural model) (95) | Part 50 (100) |
| 89 | The Complete Works of William Shakespeare - William Shakespeare | 91.3 | 794 | 8.7 | 957,313 | long book (100), unpredictable phrasing (100), the hardest sentences (neural model) (100) | ACT V (96) |
| 90 | Gulliver’s Travels - Jonathan Swift | 91.9 | 1401 | 11.1 | 105,217 | long book (82), the hardest sentences (neural model) (100), a layer of very late-learned words (70) | Opening (100) |
| 91 | Meditations - Marcus Aurelius | 92.4 | 1195 | 9.7 | 71,671 | long book (74), unpredictable phrasing (79), the hardest sentences (neural model) (100) | Part 3 (100) |
| 92 | Middlemarch - George Eliot | 93.2 | 1157 | 9.9 | 316,707 | long book (100), the hardest sentences (neural model) (100), a layer of very late-learned words (66) | CHAPTER XX. (100) |
| 93 | The Last of the Mohicans - James Fenimore Cooper | 93.7 | 1280 | 10.4 | 148,771 | long book (89), the hardest sentences (neural model) (100), a layer of very late-learned words (69) | CHAPTER XII. (97) |
| 94 | Don Quixote - Miguel de Cervantes | 95.8 | 1551 | 12.7 | 428,790 | long book (100), the hardest sentences (neural model) (100), a layer of very late-learned words (68) | CHAPTER XLVI. (99) |
| 95 | The Scarlet Letter - Nathaniel Hawthorne | 96.9 | 1257 | 10.2 | 84,099 | long book (77), a layer of very late-learned words (77), the hardest sentences (neural model) (100) | Part 2 (100) |
| 96 | Moby Dick - Herman Melville | 98.9 | 1218 | 9.8 | 214,644 | long book (97), unpredictable phrasing (100), the hardest sentences (neural model) (100) | CHAPTER XXVI. (100) |
| 97 | The Divine Comedy - Dante Alighieri | 100.0 | 1199 | 9.0 | 103,947 | unpredictable phrasing (100), long book (82), many different words (100) | CANTO I (100) |
| 98 | The Canterbury Tales - Geoffrey Chaucer | 100.0 | 1273 | 9.9 | 275,781 | long book (100), unpredictable phrasing (100), a layer of very late-learned words (77) | Part 19 (100) |
| 99 | Leviathan - Thomas Hobbes | 100.0 | 1473 | 11.8 | 212,399 | long book (97), unpredictable phrasing (83), the hardest sentences (neural model) (100) | CHAPTER XI. OF THE DIFFERENCE OF MANNERS (100) |
| 100 | Beyond Good and Evil - Friedrich Nietzsche | 100.0 | 1444 | 12.3 | 63,217 | unpredictable phrasing (96), a layer of very late-learned words (82), long book (72) | Opening (100) |

## Arabic (1 book)

| # | Book | Score | Vocabulary | Syntax | Variety | Cohesion | Predictability | Morphology | Tashkeel | Register | Readability | Voweled | Dialect | Words | Hardest part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | كليلة ودمنة - ابن المقفع | 56.7 | 54 | 40 | 14 | 49 | 53 | 48 | 94 | 88 | 70 | 5% | 3% | 45,777 | الباب باب مقدمة الكتاب (62) |
