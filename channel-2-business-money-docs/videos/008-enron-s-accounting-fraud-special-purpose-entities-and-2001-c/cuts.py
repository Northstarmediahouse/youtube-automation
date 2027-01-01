CLIPS = dict(gas1=12043107, gas2=12043091, tower=4979265, sun=9790239, calc=6780089, shred=11798288, gavel=6699964, scales=5636977, empty=5483080, packing=7581335, houston1=5925214, houston2=10901571,
             cap1=29188237, cap2=29188235, sign=7841671, hand=8426052, cards=14925749, type1=6037663, type2=6980918, paper=7054942, archive=8869990, docs=8257210, tread=9777592, keys=8888432)
PHOTOS = dict(code="December_2017__Enron_Code_of_Ethics", night="Enron_Complex", street="Enron_Downtown_Houston_TX___panoramio", doj="doj2")
DRAWN = dict(dia_spe_v="Debt moved off Enron's books", dia_raptors_v="Insured with its own shares", dia_spe="Debt moved off Enron's books", dia_raptors="Insured with its own shares", dia_mtm="Mark-to-market, a simple example")
OWN = dict(oldpc=("003", "65752655898c.mp4"), rental=("003", "005fdd3b5090.mp4"), dvd=("003", "55823a992cc9.mp4"), boardroom=("001", "0edbf3e1c506.mp4"), notebook=("001", "9e1ff8c121d7.mp4"), coffee=("003", "d17de6c62199.mp4"),
           thinking=("003", "c5a1beee6bd1.mp4"), clock=("003", "e091aa739f98.mp4"), citylights=("004", "34997fecccef.mp4"), ticker=("004", "e8899f16d7ae.mp4"), fall=("002", "58bd403501b7.mp4"))
LONG = [
 (0, "night", "Enron's headquarters, Houston"), (4.6, "paper"), (7, ("Up almost 90 percent", "Enron shares in 2000")), (11.7, "street", "Enron's headquarters, Houston"), (15, "houston2"),
 (19.5, "fall"), (24.5, ("December 2001", "The largest US bankruptcy until then")), (29.4, "night"), (32.5, "packing"), (38.5, "code", "Enron's Code of Ethics, 2000"),
 (45.7, "gas1"), (52.4, ("Kenneth Lay", "Enron's chief executive")), (56.3, "cap1"), (59, "gas2"),
 (67.1, "sun"), (69.5, "cap2"), (75.7, ("Prices start to move",)), (79.6, "ticker"),
 (85.7, ("Jeffrey Skilling", "Hired by Enron in 1990")), (90.2, "boardroom"), (95.4, "sign"), (101.9, "gas1"),
 (108.8, "calc"), (115.4, ("Mark-to-market", "Count future profits today")), (121.9, "dia_mtm"),
 (130.4, "ticker"), (138.4, "clock"), (144.1, "docs"), (147.2, "dia_mtm"),
 (154.4, "tread"), (162.3, "paper"), (167.6, ("Profit on paper, cash later",)),
 (173.6, "tower"), (177, ("Electricity, water, weather, bandwidth",)), (181.3, "oldpc"), (188.9, "keys"), (192.7, ("August 2000", "About $90 a share")),
 (197.6, "archive"), (201.7, "rental"), (207.3, "dvd"), (213, ("Over $100 million booked", "From a service that barely started")),
 (222, "calc"), (224.5, ("Hiding the debt",)), (227, "gas2"), (233, "docs"), (239, "boardroom"),
 (243.9, ("Special purpose entity",)), (247.9, "sign"), (252.9, "hand"), (256.5, ("3 percent from outside", "And real risk")), (262, "archive"),
 (267.9, "dia_spe"), (275.9, "paper"), (280.4, "cards"),
 (286.3, ("Andrew Fastow", "Enron's chief financial officer")), (292.3, "hand"), (299.6, ("Both sides of the table",)), (303.8, "boardroom"), (307.5, "docs"),
 (312.6, "fall"), (317.8, "dia_raptors"), (326.5, "cards"), (334, ("Built to fail at the worst moment",)),
 (339.5, ("Subscribe to Quiet Wealth",)), (343.2, "coffee"),
 (347.6, "type1"), (354, ("Is Enron overpriced?", "Bethany McLean, Fortune, March 2001")), (359.4, "type2"),
 (366.2, "street"), (370.2, ("August 2001", "Skilling resigns after six months")), (376.2, "night"), (378.5, "keys"), (383, ("A warning to Kenneth Lay", "From Enron executive Sherron Watkins")),
 (389.2, ("October 16, 2001", "A loss of more than $600 million")), (396, "fall"), (404.7, "scales"), (409, "boardroom"),
 (413.3, "paper"), (420, "archive"), (425.3, "hand"), (428.5, "fall"), (434.2, ("Below $1 a share",)),
 (437, "night"), (441.5, ("$63 billion in assets", "Bankrupt on December 2, 2001")), (447, "houston1"), (451.3, "packing"), (455, "empty"),
 (461.5, "shred"), (470.3, "gavel"), (474.6, "scales"), (479, "empty"),
 (485, "gavel"), (487.5, ("Andrew Fastow", "Guilty plea, six years in prison")), (493, "archive"), (496, "doj", "James Comey announces the charges, 2004"), (505.7, ("Jeffrey Skilling", "14 years, after appeals")),
 (510.1, ("Kenneth Lay", "Convicted in 2006, later wiped from the record")), (515, "citylights"), (518.9, "scales"),
 (526.7, "cap2"), (530, ("2002", "The Sarbanes-Oxley Act")), (535, "sign"), (541, "shred"),
 (546.1, "archive"), (551.5, "docs"), (555, "calc"), (558.5, "ticker"),
 (566.1, "notebook"), (570.5, ("Can you explain how it makes money?",)), (575, "thinking"), (577.5, ("Watch the cash",)), (581, "paper"),
 (584.7, "empty"), (590.8, "packing"), (595, "houston1"), (599.1, ("Not financial advice",)), (602, "thinking"),
 (605.9, "night"), (610.1, "code"), (613.5, ("Quiet Wealth",)),
]
SHORTS = [
 [(0, "night", "Enron's headquarters"), (3.5, ("Most innovative, six years running", "Fortune, 1996 to 2001")), (7.3, "ticker"), (11.3, "boardroom"), (14.1, "fall"), (18, "empty"), (21.7, "dia_spe_v"), (28.5, "calc"), (34, "fall"), (38, "packing"), (41.9, "gavel"), (44.9, "code")],
 [(0, "street", "Enron's headquarters"), (2, "fall"), (7, "dia_raptors_v"), (14.1, "cards"), (19.3, "dia_raptors_v"), (23.1, "ticker"), (26.4, "fall"), (32.1, "docs"), (38.4, "night")],
 [(0, "type1"), (4.5, ("Is Enron overpriced?", "Fortune, March 2001")), (9.4, "night", "Enron's headquarters"), (12.5, "ticker"), (15.5, "type2"), (18.5, "calc"), (21.5, "boardroom"), (24.6, "street"), (27.6, ("December 2001", "Bankruptcy")), (32, "packing"), (35.1, "notebook"), (40, "docs"), (43.6, "code")],
]
