from pathlib import Path

# (file, current 1-based line number, replacement lines)
FIXES = [
    ("11_chapter_eleven.annotated.txt", 27, ["X|Who are you?", "n|An old woman asked him."]),
    ("29_chapter_twenty_nine.annotated.txt", 10, ["X|Two point one million.", "n|His wife said it in the kitchen.", "X|That\u2019s all the money we have."]),
    ("31_chapter_thirty_one.annotated.txt", 16, ["Q|Your name is retained."]),
    ("31_chapter_thirty_one.annotated.txt", 83, ["C|Hold it tight. When a fish bites, it pulls."]),
    ("34_chapter_thirty_four.annotated.txt", 64, ["e|Were you afraid?"]),
    ("35_chapter_thirty_five.annotated.txt", 59, ["D|Why did you come here?", "n|He asked a young man."]),
    ("35_chapter_thirty_five.annotated.txt", 102, ["P|What?"]),
    ("39_chapter_thirty_nine.annotated.txt", 33, ["P|Mr. Trask!", "n|The young man stood up.", "P|Can you take a picture of us?"]),
    ("46_chapter_forty_six.annotated.txt", 55, ["P|What\u2019s wrong?", "n|Someone asked."]),
    ("46_chapter_forty_six.annotated.txt", 87, ["z|Mr. Trask?", "n|White said behind him, not daring to come closer."]),
    ("47_chapter_forty_seven.annotated.txt", 7, ["g|How many?", "n|He asked the colleague beside him."]),
    ("47_chapter_forty_seven.annotated.txt", 64, ["n|A female reporter asked:", "X|Howard, do you feel you\u2019re lying?"]),
    ("50_chapter_fifty.annotated.txt", 99, ["D|What\u2019s wrong?", "n|Donald asked.", "D|Why is it so quiet tonight?"]),
    ("50_chapter_fifty.annotated.txt", 200, ["z|He said\u2014", "n|White looked at the notebook.", "z|These papers, they print them very fast."]),
    ("51_chapter_fifty_one.annotated.txt", 114, ["z|He said\u2014", "n|White paused.", "z|He said, Mr. President, this place is older than you think."]),
    ("51_chapter_fifty_one.annotated.txt", 169, ["P|My wife said\u2014", "n|The servant paused.", "P|She said it isn\u2019t right."]),
    ("53_chapter_fifty_three.annotated.txt", 36, ["u|Why are they shouting stop?", "n|He asked a colleague."]),
    ("54_chapter_fifty_four.annotated.txt", 79, ["P|Lock the doors!", "n|Someone shouted."]),
    ("54_chapter_fifty_four.annotated.txt", 90, ["y|There are people inside!", "n|He shouted it."]),
    ("54_chapter_fifty_four.annotated.txt", 96, ["P|Fall back!", "n|The lieutenant shouted.", "P|Fall back to the second door!"]),
    ("54_chapter_fifty_four.annotated.txt", 98, ["y|Get up!", "n|Arthur said.", "y|Look at me!"]),
    ("54_chapter_fifty_four.annotated.txt", 125, ["y|Where\u2019s our daughter?", "n|Arthur asked."]),
    ("54_chapter_fifty_four.annotated.txt", 131, ["X|Your face. Wash it."]),
    ("54_chapter_fifty_four.annotated.txt", 148, ["y|Saturday.", "n|He said.", "y|Daddy will take you to buy paint."]),
    ("54_chapter_fifty_four.annotated.txt", 156, ["X|What did you see today?", "n|She said it again.", "X|Really?"]),
    ("54_chapter_fifty_four.annotated.txt", 215, ["D|Then what am I?"]),
    ("55_chapter_fifty_five.annotated.txt", 82, ["P|Mr. President.", "n|The lawyer whispered.", "P|Are you asleep?"]),
    ("55_chapter_fifty_five.annotated.txt", 104, ["P|What is that?", "n|The prosecutor asked."]),
    ("57_epilogue.annotated.txt", 59, ["D|Do you remember?", "n|He said it softly."]),
    ("57_epilogue.annotated.txt", 112, ["D|Who are they?", "n|He asked."]),
]

by_file = {}
for name, n, repl in FIXES:
    by_file.setdefault(name, []).append((n, repl))

for name, items in by_file.items():
    p = Path("source", name)
    lines = p.read_text(encoding="utf-8").splitlines()
    for n, repl in sorted(items, reverse=True):
        lines[n - 1:n] = repl
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("fixed", name, len(items))
