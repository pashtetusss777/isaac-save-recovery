"""Steam secret IDs and EventCounter indices. Zero means no unique reward."""

CHARACTERS = (
    "Isaac", "Magdalene", "Cain", "Judas", "???", "Eve", "Samson", "Azazel",
    "Lazarus", "Eden", "The Lost", "Lilith", "Keeper", "Apollyon",
    "The Forgotten", "Bethany", "Jacob & Esau",
)
MARKS = (
    "Heart", "Isaac", "Satan", "Boss Rush", "???", "The Lamb",
    "Mega Satan", "Greed", "Hush", "Delirium", "Mother", "The Beast",
)

# First ten columns of MARKS, in character order. Mother and Beast alternate
# from 440. The Left Hand (77) also drops from Ultra Pride: skip Judas's ???.
REGULAR = (
    (167,106, 43, 70, 49,149,205,192,179,282),
    (168, 20, 45,109, 50, 71,206,193,180,283),
    (171, 21, 46,110, 75, 51,207,194,181,284),
    (170,107, 72,108,  0, 52,208,195,182,285),
    (174, 29, 48,114,113, 73,209,196,183,286),
    (169, 76, 44,112, 53,111,210,197,184,288),
    (177, 54, 56,115, 55, 74,211,198,185,287),
    (173,126,127,  9,128, 47,212,199,186,290),
    (172,116,117,105,118,119,213,200,187,291),
    (176,121,122,125,123,124,214,201,188,289),
    (175,129,130,133,131,132,215,202,189,293),
    (223,218,220,222,219,221,216,203,190,292),
    (241,236,237,240,238,239,217,204,191,294),
    (318,310,311,314,312,313,317,316,315,295),
    (392,393,394,397,395,396,403,399,398,401),
    (416,417,418,421,419,420,427,422,423,425),
    (428,429,430,433,431,432,439,434,435,437),
)
GREEDIER = (
    296,297,298,299,300,302,301,304,305,303,307,306,308,309,400,424,436,
    541,530,534,525,528,527,535,539,543,544,524,526,536,540,537,529,542,
)
CHALLENGES = (
    89,90,91,92,93,94,120,96,97,98,99,100,60,63,101,102,103,104,62,95,
    *range(224,234), *range(331,336), *range(517,523), 531,532,533,538,
)
TITLES = (
    "Pitch Black", "High Brow", "Head Trauma", "Darkness Falls", "The Tank",
    "Solar System", "Suicide King", "Cat Got Your Tongue", "Demo Man", "Cursed!",
    "Glass Cannon", "When Life Gives You Lemons", "Beans!", "It's in the Cards",
    "Slow Roll", "Computer Savvy", "Waka Waka", "The Host", "The Family Man",
    "Purist", "XXXXXXXXL", "SPEED!", "Blue Bomber", "PAY TO PLAY", "Have a Heart",
    "I RULE!", "BRAINS!", "PRIDE DAY!", "Onan's Streak", "The Guardian",
    "Backasswards", "Aprils Fool", "Pokey Mans", "Ultra Hard", "Pong", "Scat Man",
    "Bloody Mary", "Baptism by Fire", "Isaac's Awakening", "Seeing Double",
    "Pica Run", "Hot Potato", "Cantripped!", "Red Redemption", "DELETE THIS",
)


def mark_table():
    for i, name in enumerate(CHARACTERS * 2):
        if i < 14:
            events = [base+i for base in (27,41,55,69,83,97,116,130,144,173)]
        elif i == 14:
            events = [*range(203,212), 213]  # 212 is a donation counter
        else:
            events = [base+i-15 for base in (214,233,252,271,290,309,328,347,366,404)]
        events.extend((423+i, 457+i))
        if i < 17:
            rewards = (*REGULAR[i], 440+2*i, 441+2*i)
        else:
            name = "Tainted " + name
            t = i-17
            path, timed = 548+2*t, 618+t
            rewards = (0, path, path, timed, path, path, 601+t, 0, timed,
                       584+t, 549+2*t, 491+t)
        for event, boss, reward in zip(events, MARKS, rewards, strict=True):
            yield event, name, boss, reward, GREEDIER[i] if boss == "Greed" else 0


EVENTS = tuple(mark_table())
