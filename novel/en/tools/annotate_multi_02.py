from pathlib import Path

SRC = Path("source/02_chapter_two.annotated.txt")
OUT = Path("scripts/multi_02.txt")

REPL = {
    4: ["F|Get in."],
    7: [
        "F|Hold on to it. This is our map.",
    ],
    8: ["d|Maps don’t look like this."],
    9: [
        "F|Maps are for outsiders.",
        "n|Old Man Trask said, starting the engine.",
        "F|Ledgers are for us.",
    ],
    13: ["d|Why did you turn it off?"],
    14: ["F|When you’re talking business, you can’t have another voice in the room. If there’s another voice, they won’t hear you."],
    18: [
        "n|A Black woman opened it. Soapy water stained her apron, and she was still holding a rag. She blinked at the sight of Old Man Trask, then smiled.",
        "R|Mr. Trask.",
    ],
    19: [
        "F|Ruth.",
        "n|Old Man Trask said, taking off his hat.",
        "F|Is Elijah home?",
    ],
    20: ["R|He’s here. Sleeping. He works nights."],
    21: [
        "F|Then I won’t wake him.",
        "n|Old Man Trask stayed in the doorway, his voice low.",
        "F|Where’s Grace?",
    ],
    22: ["R|Inside, doing her homework."],
    23: ["F|She’s eight now?"],
    24: ["R|Eight."],
    25: [
        "F|Same age as mine.",
        "n|Old Man Trask glanced back at his son.",
        "F|Come in.",
    ],
    29: [
        "R|Mr. Trask, this month’s rent—we can have it next week—",
    ],
    30: ["F|I know."],
    31: ["R|Elijah’s leg is acting up again. The post office cut two of his night shifts. But next week, I promise—"],
    32: [
        "F|I know.",
        "n|Old Man Trask said again. He set his hat on the table.",
        "F|Ruth, I didn’t come about the rent.",
    ],
    34: [
        "F|I’m going to renovate this building.",
        "n|he said.",
        "F|When it’s done, the rents will be different. You won’t be able to stay.",
    ],
    36: [
        "F|Before the end of the month, I need you to move.",
    ],
    37: ["R|Mr. Trask—"],
    38: [
        "F|I know.",
        "n|he said, for the third time.",
        "F|I don’t want to either.",
    ],
    44: [
        "d|Dad, didn’t they pay?",
    ],
    47: ["F|They paid."],
    48: ["d|Then why—"],
    49: ["F|Because this building is going to house other people."],
    50: ["d|What people?"],
    51: ["F|People who pay more."],
    54: [
        "n|On the way down, Old Man Trask paused on the second floor and spoke to Ruth, who had followed them.",
        "F|I’ll have someone replace the radiators next month. The pipes in this building are old.",
    ],
    55: ["R|Mr. Trask, can’t we really stay?"],
    56: [
        "F|Ruth, it’s not what I want. It’s what the street wants.",
    ],
    57: ["R|The street?"],
    58: ["F|The street needs to be cleaner."],
    67: [
        "d|Dad, they did pay.",
    ],
    68: ["F|You remember it wrong."],
    69: ["d|I don’t. In the ledger—"],
    70: [
        "F|Donald.",
        "n|Old Man Trask did not raise his voice, but the car suddenly felt cold.",
        "F|You remember it wrong.",
    ],
    75: ["d|Dad, what if one day they do pay?"],
    77: ["F|Then they won’t be them anymore."],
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
