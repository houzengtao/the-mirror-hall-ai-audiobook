from PIL import Image, ImageDraw

import covers_motifs_a as A
import covers_motifs_b as B


MOTIFS = {
    "boardroom": A.boardroom,
    "brick_cradle": A.brick_cradle,
    "skyline": A.skyline,
    "gate": A.gate,
    "broken_column": A.broken_column,
    "academy": A.academy,
    "mirror": A.mirror,
    "ledger": A.ledger,
    "house": A.house,
    "trucks": A.trucks,
    "tower": A.tower,
    "chess": A.chess,
    "hotel": A.hotel,
    "mirror_hall": A.mirror_hall,
    "newspaper": A.newspaper,
    "throne": A.throne,
    "ring": A.ring,
    "chips": A.chips,
    "tape": A.tape,
    "helicopter": A.helicopter,
    "knife_table": B.knife_table,
    "clock": B.clock,
    "contract": B.contract,
    "bricks": B.bricks,
    "stage": B.stage,
    "bed": B.bed,
    "camera": B.camera,
    "film_edit": B.film_edit,
    "desk_lamp": B.desk_lamp,
    "wall": B.wall,
    "escalator": B.escalator,
    "podium": B.podium,
    "map": B.map,
    "ballot": B.ballot,
    "net": B.net,
    "gavel": B.gavel,
    "window": B.window,
    "single_light": B.single_light,
    "mugshot": B.mugshot,
    "fist": B.fist,
    "golden_image": B.golden_image,
    "yacht": B.yacht,
    "lobby": B.lobby,
}


def render_motif(name, accent, seed):
    art = Image.new("RGBA", (1600, 2400), (0, 0, 0, 0))
    draw = ImageDraw.Draw(art)
    MOTIFS[name](draw, 800, 1320, accent, seed)
    return art
