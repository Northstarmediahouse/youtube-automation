CLIPS = dict(aisle=29376327, blocks=7270077, crib=854376, parcels=10472351, paper=8478946, signing=8439245, cash=4275306, bill=32383787, houses=31481664, court=28122932, towers=5941931, towers2=38863598, cart=29068393, packing=7581335, key=7577972)
PHOTOS = {k: k for k in """bright1 bright1_w hager_w hialeah hialeah_w mar18_w modesto modesto_w night night_w oldbury_w oregon_w shelf1 shelf1_w shelf3 shelf3_w shelf4 shelf4_w shelf5 shelf5_w shelf6_w shelf7_w
 store1966_w vintage_w tupelo_w vienna_w express_w denver26_w walmart_w walmart80_w target_w walalley_w bain2 bain2_w carts carts_w""".split()}
DRAWN = dict(dia_lbo="The 2005 buyout", dia_house="A house that pays its own mortgage", dia_cash="Where the cash went first", dia_lbo_v="The 2005 buyout", dia_house_v="A house that pays its own mortgage", dia_cash_v="Where the cash went first")
FOCUS = dict(hialeah=.55, modesto=.5, shelf4=.4, night=.5, shelf1=.55, shelf3=.6)
LONG = [
 (0, "bright1_w"), (3.6, "modesto_w", "Closing sale, Modesto, California"), (7.9, "shelf5_w", "A Toys R Us store, emptied"), (11.5, "shelf1_w"), (14.5, "parcels"), (19, "hialeah_w", "Closing sale, Hialeah, Florida"), (23.3, ("The bigger problem", "A loan")), (26.7, "signing"), (30.3, "shelf3_w"),
 (33.6, "crib"), (37, ("Charles Lazarus", "Washington, D.C., 1948")), (42.7, "blocks"), (47.5, "crib"), (50.5, "blocks"), (53.8, "store1966_w", "An early Toys R Us, Maryland, 1966"), (64, "night_w"),
 (69.8, "vintage_w", "A 1980s Toys R Us, Boardman, Ohio"), (76.4, "bright1_w"), (81.8, ("Category killer", "Too big and too cheap to compete with")), (87, "carts_w", "Toys R Us carts, 2009"), (91.5, "night_w"),
 (95, "oregon_w"), (101.2, "crib"), (105, "oldbury_w", "Oldbury, England"), (108.5, "tupelo_w", "Tupelo, Mississippi"),
 (112.6, "walmart80_w", "A Walmart in the mid-1980s"), (116.5, "walmart_w"), (121.5, "target_w", "Target, 2004"), (127.7, ("Around 1998", "Walmart passes Toys R Us")), (132, "walalley_w"), (136, "cart"), (141.3, "aisle"), (145, "hager_w", "Hagerstown, Maryland"),
 (149.6, "parcels"), (152.5, ("Christmas 1999", "Online orders run late")), (157, "signing"), (163.4, "shelf4_w"), (168, ("About $50 million a year", "Reportedly, plus a share of sales")), (172.5, "cash"),
 (177.5, "shelf4_w"), (182, "parcels"), (189.9, "court"), (195, ("2006", "The court sides with Toys R Us")), (200, "night_w"), (203.5, "bill"), (207, "hager_w"), (211, "tupelo_w"),
 (214.4, "vienna_w", "Vienna, West Virginia"), (220.2, "bright1_w"), (225, "towers"), (230, "bain2_w", "Bain Capital's Boston tower today"), (234.7, "towers2"), (239, ("About $6.6 billion", "Agreed in March 2005")), (244, "paper"),
 (247, "dia_lbo"), (261.7, "houses"), (265, "dia_house"), (270, "towers"), (274, "cash"), (282, "bill"), (286, "shelf6_w"),
 (289.5, "vienna_w"), (292.5, ("About $5 billion of debt", "After the deal")), (297, "cash"), (302, "bill"), (306.5, "dia_cash"), (319.3, "shelf4_w"), (322.5, "walmart_w"), (326, "shelf5_w"),
 (328.5, "night_w"), (336.2, "mar18_w"), (341, "bright1_w"), (344.5, ("Around 2010", "A plan to sell shares, then dropped")), (349.5, "towers2"),
 (352.5, "parcels"), (357.2, "target_w"), (360.5, "blocks"), (363.5, "hager_w"), (370.4, "shelf7_w"),
 (373.7, "tupelo_w"), (377.3, "shelf3_w"), (381, "shelf5_w"), (385.5, "shelf4_w"), (389, "mar18_w"), (393, "cash"),
 (396, "carts_w"), (402.3, "bill"), (408.5, "paper"), (413.5, "towers"), (417, "bain2_w"), (420.3, ("Over $470 million", "In fees and interest, per Bloomberg")), (426.5, "shelf6_w"), (430, ("About $1.3 billion", "Put in by the owners and partners, and lost")), (435, "towers2"),
 (438.5, "oldbury_w"), (442.5, "cash"), (447.8, ("September 2017", "Bankruptcy protection")), (453, "shelf7_w"), (459.3, "vienna_w"), (464.5, "modesto_w"), (469.5, ("About 30,000 jobs lost", "In the United States")),
 (474.5, "shelf1_w"), (478, "parcels"), (481, "walmart_w"), (485, "cart"), (489.8, "dia_cash"), (496.7, "express_w", "Springfield Town Center, Virginia"), (500.7, "packing"), (505, ("$20 million", "A fund for former employees")), (510.5, "shelf1_w"),
 (514.8, "denver26_w", "Toys R Us, Denver, June 2026"), (522, ("120 new stores", "Announced in September 2026")), (527.5, "denver26_w"), (532.5, "shelf3_w"),
 (537.7, "paper"), (543, "towers"), (548, "bright1_w"), (552, ("The bank first", "The future second")), (557, "towers2"),
 (563.6, "houses"), (571.4, "packing"), (576, "key"), (583.7, "modesto_w"), (587.5, "signing"), (591, "night_w"),
]
SHORTS = [
 [(0, "modesto", "Closing sale, 2018"), (4, "parcels"), (6.1, ("The bigger problem", "A loan")), (8.5, "bain2", "Bain Capital's tower today"), (13.7, "towers"), (16.3, "dia_lbo_v"), (27.2, "cash"), (32.3, "dia_cash_v"), (40, "shelf1"), (43.5, "night")],
 [(0, "bright1"), (4.1, "parcels"), (8.6, ("About $50 million a year", "Reportedly, plus a share of sales")), (14.6, "parcels"), (18.1, "court"), (20.5, ("2006", "The court sides with Toys R Us")), (23.5, "cash"), (26.8, "shelf4"), (32.6, "shelf3"), (36.1, "signing"), (41.2, "night")],
 [(0, "signing"), (4.5, "dia_lbo_v"), (8.5, "dia_house_v"), (16, "cash"), (18.5, "bright1"), (23.5, ("About $5 billion of debt", "After the 2005 buyout")), (28, "bill"), (32.5, "shelf3"), (37, "hialeah", "Closing sale, 2018"), (40, ("About 30,000 jobs lost",)), (43, "night")],
]
