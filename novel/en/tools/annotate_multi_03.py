from pathlib import Path

SRC = Path("source/03_chapter_three.annotated.txt")
OUT = Path("scripts/multi_03.txt")

REPL = {
    6: ["d|Dad, what are we doing?"],
    7: ["F|Business."],
    8: ["d|You dress like this for business?"],
    9: ["F|Business is making the other man think you don’t need it."],
    10: ["d|Do we?"],
    14: ["T|Mr. Trask?"],
    15: ["F|Yes."],
    17: ["T|I’m sorry. You’re not on the list."],
    18: ["F|Mr. Webb invited us."],
    19: ["T|Mr. Webb is playing. I’ll ask."],
    23: ["T|Mr. Webb says another time."],
    24: [
        "F|Another time.",
        "n|Old Man Trask repeated the words, as if checking their meaning.",
    ],
    25: ["T|Yes. Another time."],
    27: [
        "F|All right. Another time!",
        "n|He clapped the boy on the shoulder.",
        "F|Come on. I’ll buy you an ice cream.",
    ],
    34: [
        "n|The boy asked quietly.",
        "d|Dad, why wouldn’t they let us in?",
    ],
    35: ["F|Because we weren’t on the list."],
    36: ["d|Why weren’t we on the list?"],
    38: ["F|Because we don’t write the list."],
    40: ["F|This kind of thing will happen to you many times in your life."],
    41: ["d|What kind of thing?"],
    42: ["F|Standing at the door."],
    44: ["F|You can stand at the door and beg them, or you can build your own place. A door you beg your way through—you’ll still be standing once you’re in."],
    45: ["d|What does that mean?"],
    46: [
        "n|Old Man Trask said, turning to look at him.",
        "F|It means even after you’re inside, they’ll still think you’re outside.",
    ],
    51: ["F|Look. This block, we start next month."],
    53: [
        "n|The pencil moved down.",
        "F|This block, next year.",
    ],
    57: ["F|This side, we sell to our own people."],
    58: ["d|And that side?"],
    60: ["F|That side, we’ll see."],
    66: ["Y|Have you been?"],
    67: ["d|Yes."],
    68: ["Y|When?"],
    69: ["d|Next month."],
    71: ["d|Next month the whole family’s going. Mr. Webb invited us."],
    78: ["M|What are you practicing that for?"],
    79: ["d|A signature has to make people remember."],
    80: ["M|So what if they remember?"],
    81: [
        "n|The boy said it without looking up.",
        "d|If they remember, they won’t say I’m not on the list.",
    ],
    83: ["M|Your father has spent his whole life hating to ask anyone for anything."],
    84: ["d|I know."],
    85: ["M|You don’t know anything."],
    89: [
        "n|She leaned against the doorframe.",
        "A|You can make that signature as pretty as you want. They still won’t let you in.",
    ],
    90: ["d|Then I’ll build my own."],
    91: ["A|Build what?"],
    92: [
        "n|The boy said, looking up, perfectly serious.",
        "d|A place they can’t get into.",
    ],
    94: [
        "n|She studied him for a moment.",
        "A|You’re just like him.",
    ],
    95: ["d|Like who?"],
    96: ["A|You know who."],
    99: ["F|Took him out to see a little of the world today."],
    101: [
        "F|He learns fast.",
        "n|Old Man Trask said, carving the meat. His tone was flat.",
        "F|He knows what to say and what not to say.",
    ],
    103: [
        "n|Old Man Trask said suddenly.",
        "F|If you want in, you have to build your own.",
    ],
    106: ["F|Build one bigger than theirs. So big that if they want in, they have to send their names first."],
}


def main():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    out = []
    for i, line in enumerate(lines, 1):
        if i in REPL:
            out.extend(REPL[i])
        else:
            out.append(line)
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(out)} lines)")


if __name__ == "__main__":
    main()
