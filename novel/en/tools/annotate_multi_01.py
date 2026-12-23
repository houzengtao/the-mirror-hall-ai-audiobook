from pathlib import Path

SRC = Path("source/01_chapter_one.annotated.txt")
OUT = Path("scripts/multi_01.txt")

REPL = {
    3: [
        "n|A nurse stopped him.",
        "N|Sir, you can’t come in here in work boots.",
    ],
    4: [
        "n|The man looked down at his boots.",
        "F|They’re not work boots. They’re my feet.",
    ],
    7: [
        "n|He walked to the bed, looked at his wife, then at the red, squalling baby. He looked for a long time.",
        "F|The boy has big hands.",
    ],
    8: [
        "n|Mary Trask lay in the bed, her hair damp with sweat. She smiled.",
        "M|You only see the hands.",
    ],
    9: ["F|Big hands can hold on to things."],
    13: [
        "n|They lived in Jamaica Estates, in a brick house on Wareham Street. It had twenty-three rooms, and the family of five could not fill them. Old Man Trask had built the house himself. Halfway through, Mary asked him:",
        "M|What do we need so many rooms for?",
    ],
    14: ["F|It’s not many."],
    19: ["F|Waste of electricity."],
    20: ["M|The children are afraid of the dark."],
    21: ["F|Children who are afraid of the dark don’t amount to anything."],
    22: [
        "n|She turned the light up a little.",
        "M|Children who amount to something were afraid of the dark too.",
    ],
    27: [
        "n|He bought a stretch of sandy land in Bay Harbor and used government loans to put up row houses, one after another, like tiles in a mahjong game. People asked him:",
        "P|How do you build so fast?",
    ],
    28: ["F|Because I don’t have to think."],
    29: [
        "n|How thick the bricks should be, how large the windows, how many steps in the stairs—he already knew. His houses were not handsome, but they were solid. They were not spacious, but they were cheap. He sold them to policemen, mailmen, returning soldiers, cooks just back from Europe. He often said:",
        "F|I don’t build for rich people. Rich people build for themselves.",
    ],
    36: [
        "n|At dinner, he sometimes talked about the Klondike. When he got going, he would tap the table with his knuckle.",
        "F|Nine out of ten men looking for gold come back with nothing. The ones who get rich are selling shovels.",
    ],
    37: [
        "n|Freddy was fourteen that year. He laughed.",
        "C|So are we shovel salesmen?",
    ],
    39: [
        "n|Marianne was fifteen and quick to speak.",
        "A|We sell bricks.",
    ],
    40: ["F|Bricks are more solid than gold."],
    41: ["A|But gold is beautiful."],
    43: ["F|Beautiful isn’t something you can live in."],
    47: [
        "n|Donald was five that year. He sat in the back seat, his feet not reaching the floor. Row after row of new brick houses slid past the window, each row identical, as if poured from the same mold.",
        "d|Dad, are all these ours?",
    ],
    48: ["F|Yes."],
    49: ["d|All of them?"],
    50: ["F|All of them."],
    51: [
        "n|The boy pressed his face to the glass and looked for a long time.",
        "d|Then why isn’t our name on them?",
    ],
    54: [
        "n|The boy stood on a mound of earth and took a deep breath.",
        "d|What’s that smell?",
    ],
    55: ["F|Cement."],
    56: ["d|What’s cement?"],
    57: ["F|Cement is what holds loose things together."],
    59: [
        "n|A worker named Mike came over, his face gray with dust.",
        "K|Boss, this kid going to work for you someday?",
    ],
    60: ["F|Depends whether he’s cut out for it."],
    61: [
        "n|Mike crouched down to the boy.",
        "K|Little boss, your father is the toughest man on this street. He’ll stand in the snow all day just to see if a truckload of bricks is three short.",
    ],
    63: [
        "n|Old Man Trask called.",
        "F|Mike, get back to work.",
    ],
    64: [
        "n|The boy pointed at the foundation.",
        "d|Why does it have to be so thick?",
    ],
    65: ["F|Thick walls keep a family from drifting."],
    66: ["d|What does that mean?"],
    67: [
        "n|Old Man Trask did not explain. He rarely explained anything. He crouched and tapped the wooden form with his knuckle.",
        "F|Remember this. The thing a builder should fear isn’t lack of money. It’s cheating. Skimping on labor, skimping on materials, cutting corners for the sake of an easy hour. Cheat once, and the building remembers. A building can’t talk, but it remembers.",
    ],
    70: ["F|Hold out your hand."],
    72: [
        "F|This one is yours.",
        "n|He closed the boy’s fingers around it.",
        "F|This one, I’m putting here.",
    ],
    74: ["d|Why?"],
    75: ["F|This building will stand for fifty years. Fifty years from now, the building will still be here, and so will this. It’s your first brick."],
    77: ["F|Leave it inside."],
    78: ["d|But—"],
    79: ["F|What stays inside is yours."],
    80: [
        "n|The boy stared at the round edge for a long time.",
        "d|What about my name? Does that go inside too?",
    ],
    82: ["F|A name goes on the outside, where people can see it."],
    83: ["d|Which one matters more?"],
    84: [
        "n|Old Man Trask stood and brushed the dust from his hands.",
        "F|Both. Without a name, no one knows who built it. Without bricks, the name just hangs in the air.",
    ],
    91: [
        "n|Old Man Trask took off his hat, went inside, sat for half an hour, drank two cups of tea, and asked about her son’s injured foot. On his way out he said:",
        "F|No rush.",
    ],
    93: ["d|Dad, didn’t you say there was no rush?"],
    94: [
        "F|I said there was no rush.",
        "n|Old Man Trask said, putting the notebook away.",
        "F|I didn’t say she didn’t have to pay.",
    ],
    97: [
        "n|Once Donald asked him:",
        "d|Dad, why don’t you get angry?",
    ],
    98: ["F|Anger doesn’t collect rent."],
    99: ["d|Do the red lines work?"],
    100: [
        "F|They work.",
        "n|Old Man Trask said, closing the notebook.",
        "F|Everyone keeps a ledger in his head. If you don’t push, he’ll push himself.",
    ],
    107: ["C|Dad, when I grow up I’m going to fly airplanes."],
    108: ["F|Airplanes?"],
    109: ["C|Yeah. To faraway places."],
    110: ["F|You can’t even ride a bicycle straight."],
    112: [
        "n|The little boy looked at his brother, then at his father, and put a piece of meat in his mouth. He said nothing. Then, after a while, he asked:",
        "d|Dad, are we rich?",
    ],
    116: ["F|Why do you ask?"],
    117: ["d|A boy at school says we build houses. He says people who build houses work for rich people."],
    122: [
        "n|He sat back down, picked up his knife and fork, and said:",
        "F|Eat.",
    ],
    129: [
        "F|Can’t sleep?",
        "n|Old Man Trask did not turn around.",
    ],
    130: ["d|No."],
    131: ["F|If you can’t sleep, go read a book."],
    132: ["d|I can’t see you in a book."],
    134: ["F|What do you want to look at me for?"],
    136: ["F|Go to bed."],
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
