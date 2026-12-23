from pathlib import Path

SRC = Path("source/00_prologue.annotated.txt")
OUT = Path("scripts/multi_00.txt")

REPL = {
    11: [
        "B|He said three o’clock.",
        "n|The Iron Abacus had finally spoken.",
    ],
    12: [
        "n|The secretary answered.",
        "S|Yes.",
        "S|Mr. Trask is on his way.",
    ],
    18: [
        "n|The man who entered wore a navy suit, a gold tie, gold cuff links. His hair was combed back without a strand out of place, as if he had stepped off a magazine cover. He came in with an apologetic smile.",
        "D|Sorry to keep the six of you waiting. Traffic was terrible.",
    ],
    20: [
        "n|The first time, Old Zhou asked how short he wanted it.",
        "D|The usual.",
        "n|He said. Halfway through, he shook his head at the mirror.",
        "D|Shorter.",
        "n|After the second cut, he shook his head again.",
        "D|Shorter.",
        "n|The third time, Old Zhou’s scissors stopped in midair.",
        "Z|Sir, it’s already very short.",
    ],
    21: ["D|I know. But today is different."],
    23: [
        "n|Old Zhou asked, putting away his scissors:",
        "Z|Sir, what day is today?",
    ],
    24: ["D|Today is the day I pay my debts."],
    25: ["Z|Can you pay it back?"],
    26: [
        "D|No.",
        "n|He adjusted his sideburns in the mirror.",
        "D|Which is why I need to look good.",
    ],
    28: [
        "D|Old Zhou.",
        "n|He said it suddenly.",
        "D|What is a man’s name worth?",
    ],
    29: [
        "n|Old Zhou kept working.",
        "Z|A name isn’t worth anything, sir. A name is for people to call you.",
    ],
    30: ["D|If enough people call it, it’s worth something."],
    31: [
        "n|Old Zhou said.",
        "Z|If enough people call it, they might be cursing you.",
    ],
    33: [
        "n|He said it, laughing.",
        "D|You will cut hair your whole life.",
    ],
    34: [
        "n|Old Zhou said.",
        "Z|Yes. I’ll cut hair my whole life. But sir, I sleep at night.",
    ],
    36: [
        "n|At the elevator, he thought of something else and turned back.",
        "D|When I woke up this morning, I was already a million dollars in debt. A haircut costs twenty-five. Which is the better bargain?",
    ],
    38: [
        "n|Upstairs, in the boardroom, Donald J. Trask sat down at the head of the long table. He did not look at the papers.",
        "D|Is there coffee?",
    ],
    39: [
        "n|The secretary brought coffee. He took a sip and frowned.",
        "D|Cold.",
    ],
    40: ["S|I’ll get you another."],
    41: [
        "D|Don’t bother.",
        "n|He set the cup down and, without looking, took the top sheet from the stack and slid it under the cup as a coaster.",
    ],
    44: ["B|Mr. Trask, we are not here to talk about friendship."],
    45: [
        "D|Good.",
        "n|Donald said.",
        "D|What are we here to talk about?",
    ],
    46: ["B|Principal and interest."],
    47: [
        "n|Donald repeated the words, as if tasting a dish.",
        "D|Mr. Moore, how long have you been in banking?",
    ],
    48: ["B|Forty years."],
    49: [
        "D|Forty years.",
        "n|He nodded.",
        "D|Then you must have seen a great many people who owed money.",
    ],
    50: ["B|I have."],
    51: ["D|Did they get down on their knees?"],
    53: [
        "D|I didn’t.",
        "n|Donald said.",
        "D|That’s why the six of you are sitting here today, and I am not sitting on your side of the table.",
    ],
    56: [
        "D|This paper says three point four billion.",
        "n|He turned it around and pushed it back to the center of the table.",
        "D|But what the six of you lent me was never money.",
    ],
    57: ["B|What was it?"],
    58: [
        "n|He raised a hand and touched his chest.",
        "D|These three words.",
    ],
    59: ["B|A name won’t feed you."],
    60: [
        "D|No.",
        "n|Donald said, smiling.",
        "D|But a name can borrow the money to buy dinner. What you lent me was never bricks or cement. It was a belief—that these three words would keep growing.",
    ],
    61: ["B|Buildings fall."],
    62: [
        "D|Buildings fall. Names don’t.",
        "n|He paused.",
        "D|Three buildings collapse in Manhattan every year. When have you ever seen a name collapse? Names only get old. They don’t fall. And when they get old, you polish them, and they’re gold again.",
    ],
    64: ["D|Besides, if I go under, what is this three point four billion?"],
    66: [
        "D|It’s a piece of paper.",
        "n|he said.",
        "D|Your books will have to carry four words: written off as uncollectible. The shareholders will ask why you lent the money to some kid from Queens. Your names will go into the same annual report as mine, inside the same parentheses.",
    ],
    67: [
        "n|He paused, his voice dropping.",
        "D|The one thing I have never been afraid of is an ugly name. Are the six of you?",
    ],
    68: ["B|Your father never dared talk to us like this."],
    71: [
        "n|Then he restarted the smile.",
        "D|My father built houses for poor people. I build for myself. It’s not the same.",
    ],
    72: ["B|How is it different?"],
    73: [
        "D|He borrowed money to put up buildings.",
        "n|Donald said.",
        "D|I borrow money to make sure you remember my name.",
    ],
    76: [
        "n|The Iron Abacus studied him for a long time—so long that Mr. Ho thought he was about to pound the table. At last he said only:",
        "B|How much time do you want?",
    ],
    77: ["D|One year."],
    78: ["B|And after one year?"],
    79: [
        "D|After one year.",
        "n|Donald said, standing and straightening his tie.",
        "D|If you still want to collect, I will deliver it to the door myself.",
    ],
    87: ["D|Miss Lin."],
    88: ["S|Yes."],
    89: ["D|Turn off the air conditioning."],
    91: ["D|And call a carpenter tomorrow. Have the corners of this table repaired."],
    96: ["D|I did nothing wrong."],
    98: ["D|I did nothing wrong."],
    100: ["D|I—did—nothing—wrong."],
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
