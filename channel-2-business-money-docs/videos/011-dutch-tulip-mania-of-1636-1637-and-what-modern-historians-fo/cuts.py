CLIPS = dict(aerial=37787519, mill=37787525, mill2=38230880, park=37851130, yellow=39073767, rows=12614659, dig=7781742, striped=32009949, striped2=32112115, pink=31601895, oldbook=5095967, pen=11137423)
PHOTOS = {k: k for k in """alkmaar_w alkmaar2 alkmaar2_w aphid aphid_w aphid2 aphid2_w boss1 boss1_w boss2_w brewery_w broken1 broken1_w broken2 broken2_w broken3_w clusius_w clusius2_w dam_w dam_d field1_w field2 field2_w field3_w folly_w folly geckskap geckskap_w geckskap_d
 haarlem2_w haarlem2_d heren heren_w ij_w inn_w inn_d keuk_w mackay mackay_w marrel1 marrel1_w marrel1_d marrel2 marrel2_w marrel2_d marrel3_w marrel3_d monet_w monet2_w monkeys monkeys_w monkeys_d monkeys2 monkeys2_w monkeys2_d notary notary_w
 wagon wagon_w wagon_d wagonprint_w semper semper_d leyster leyster_d cosbook cosbook_d mackaybook mackaybook_w iznik1_w iznik2_w iznik3_w""".split()}
DRAWN = dict(dia_year="The tulip year", dia_chain="One bulb, many promises", dia_legend="How the legend travelled", dia_year_v="The tulip year", dia_chain_v="One bulb, many promises", dia_legend_v="How the legend travelled")
FOCUS = dict(folly=.72, heren=.7, monkeys=.5, monkeys2=.6, wagon=.45, geckskap=.5, marrel1=.3, marrel2=.35, field2=.6, broken1=.55)
LONG = [
 (0, "semper_d", "Semper Augustus, painted in the 1600s"), (4, "wagon_w", "Flora's Wagon of Fools, about 1637"), (9, "monkeys_w"), (13.3, "folly_w", "The Tulip Folly, painted in 1882"), (20, "oldbook"), (24, "mackaybook_w"), (27.3, "pen"), (32.8, "marrel1_w", "A Dutch tulip book, 1600s"),
 (38.2, "striped"), (41.5, "aerial", "The Netherlands"), (44.3, "iznik3_w", "Ottoman dish with tulips, late 1500s"), (50, "iznik1_w"), (54, "iznik2_w", "Ottoman tiles with tulips"), (57.5, "clusius_w", "Carolus Clusius, painted in 1585"), (61.5, ("Leiden, 1593", "Clusius takes charge of a garden")), (67, "clusius2_w"), (70, "marrel3_w"),
 (73.4, "dam_w", "Amsterdam, painted later in the 1600s"), (79.5, "ij_w", "Ships at Amsterdam"), (84.5, "heren_w", "Canal houses, Amsterdam"), (88, "boss2_w"),
 (92.2, "boss1_w", "Ambrosius Bosschaert, early 1600s"), (98.1, "boss2_w"), (102.6, "marrel2_w"), (107, "leyster_d", "Painted by Judith Leyster"),
 (112.4, "broken1_w", "A streaked tulip"), (116.5, "broken2_w"), (120.8, "broken3_w"), (124, "aphid_w", "An aphid"), (129, "aphid2_w"), (132.5, "striped2"), (138, "marrel2_d"), (141.5, "semper_d", "Semper Augustus"),
 (148, "marrel1_d", "Named after an admiral"), (152.5, "marrel3_d"), (156.3, "cosbook_d", "A tulip seller's book, 1637"), (161, "marrel2_w"),
 (165.7, "dia_year"), (172, "dig"), (177, "alkmaar_w"), (181, "notary_w", "A Dutch notary, painted later in the 1600s"), (186, "dia_chain"), (194, "inn_w", "A Dutch tavern, by Adriaen van Ostade"), (199, "inn_d"),
 (203.9, "cosbook_d"), (207, ("Late 1636 to early 1637", "Prices rise fast")), (212, "dia_chain"), (217, "haarlem2_w", "Haarlem, painted later in the 1600s"), (222, "haarlem2_d"), (225, "wagonprint_w", "Flora's Wagon of Fools, print, 1637"),
 (229, "alkmaar2_w", "Alkmaar, about 1615"), (235, "inn_d"), (239.1, "marrel1_w"), (242, ("About 90,000 guilders", "On paper, for the whole sale")), (247, "alkmaar_w"), (251.5, "pen"),
 (255, "oldbook"), (259.5, "mackaybook_w", "Mackay's book, 1841"), (264.5, "mackay_w", "Charles Mackay"), (269, "folly_w"), (273.5, "wagon_d"), (277, "ij_w"), (281, ("The sailor's lunch", "A story, not a record")), (286, "marrel3_d"), (290.5, "inn_w"),
 (294.9, "dia_legend"), (302.5, "geckskap_w", "Flora's Fool's Cap, a print from 1637"), (309.6, "wagonprint_w", "Printed in 1637, after the crash"), (315.3, "geckskap_d"), (321.9, "oldbook"), (326.5, "dia_legend"),
 (332, "monkeys2_w", "Satire on Tulip Mania, Jan Brueghel the Younger"), (338, "monkeys2_d"), (343.5, "monkeys_d"), (348.5, "wagon_w"), (353, "mill"),
 (357.6, "oldbook"), (360.5, ("Anne Goldgar", "Tulipmania, 2007")), (366, "notary_w"), (371.5, "pen"), (375.5, "haarlem2_w"), (380.5, ("Around 350 people", "All she could identify in the trade")), (386, "haarlem2_d"),
 (391.5, "dam_d"), (395, ("No one found bankrupt", "Because of tulips")), (399.5, "heren_w"), (404, "ij_w"), (409, "inn_d"), (414, "monet_w", "Painted by Claude Monet, 1886"), (418.5, "pen"),
 (421.6, "semper_d"), (425, ("Around 5,000 guilders", "For the very rarest bulbs")), (430, "heren_w"), (435, "pink"), (438, "marrel2_d"), (441, ("Peter Garber", "Economist, 1989")), (446, "broken3_w"), (450, "rows"), (455.5, "striped2"),
 (459.5, "wagonprint_w"), (463.5, "notary_w"), (468, "pen"), (473, "haarlem2_w"), (477.5, "dia_chain"), (482.5, "cosbook_d"), (488, ("February 1637", "A sharp rise, a sudden fall")), (493, "inn_w"), (497.5, "folly_w"),
 (501, "monet2_w", "Painted by Claude Monet, 1886"), (506, "field2_w"), (510.3, "aerial"), (515, "park", "Keukenhof gardens"), (519, "keuk_w"), (522, "field1_w"), (525.5, "monkeys_w"), (530, "wagon_d"),
 (534.8, "field3_w"), (539, "yellow"), (543, "mill2"), (547.5, "rows"), (552, "oldbook"), (557, "mackaybook_w"), (561.5, "geckskap_w"), (565.9, "notary_w"), (572.3, "marrel1_d"), (576.5, "monkeys2_w"), (580.8, "mill"),
]
SHORTS = [
 [(0, "wagon", "Flora's Wagon of Fools, about 1637"), (4, "semper"), (7, "monkeys"), (10.7, ("Anne Goldgar", "Tulipmania, 2007")), (15, "notary"), (18, ("Around 350 traders", "All she could identify")), (21.8, "haarlem2_d"), (25.1, "marrel2"), (28.7, "dia_legend_v"), (37.5, "broken1"), (41.3, "semper")],
 [(0, "marrel1"), (2.6, "ij_w"), (6.5, "marrel3_w"), (9.8, "inn_d"), (14.8, "mackay", "Charles Mackay"), (18.5, "mackaybook"), (22.4, ("No evidence it happened",)), (26, "dia_legend_v"), (30.5, "geckskap", "A mocking print from 1637"), (37.1, "monkeys2"), (40.3, "semper")],
 [(0, "semper", "Semper Augustus"), (4.8, "broken1"), (8.2, "marrel2"), (11.6, "aphid", "An aphid"), (16.3, "broken2"), (19.5, "striped2"), (22.6, "marrel1"), (25.9, "semper", "Semper Augustus"), (30, ("Thousands of guilders", "Reportedly, for one bulb")), (33, "leyster"), (36.4, "striped"), (40.7, "field2")],
]
