PHOTOS = {k: k for k in """ansar_w camel_w digitize digitize_w djin1_w djin2_w djin_fort_w djin_old_w icc_w icc2_w market_w ms_arith ms_arith_d ms_stars ms_stars_d ms_fattash ms_fattash_d ms_law_d ms_letter_d ms_folio ms_folio_d ms_photo ms_photo_w ms_loc
 print_old_w river1_w river2_w river3_w river5_w saltcam_w sank1 sank1_w serval_w street1 street3_w t139068 t68_w t69_w t71_w t73_w t86_w t87_w yahya_w yahya_street_w giy2_w bamako librairie djin1""".split()}
AI = dict(pack=("pack.jpg", "Packing the manuscripts"), library=("library.jpg", "A family library in Timbuktu"), cart=("cart.jpg", "Trunks moved by night"), boat=("boat.jpg", "By boat down the Niger"), wall=("wall.jpg", "Manuscripts hidden in a wall"), boxes=("boxes.jpg", "Archival boxes in Bamako"))
DRAWN = dict(map_timb="Timbuktu, Mali", map_trade="Trade routes to Timbuktu", map_north="Northern Mali, 2012", map_bamako="From Timbuktu to Bamako", map_bamako_v="From Timbuktu to Bamako", map_timb_v="Timbuktu, Mali")
FOCUS = dict(ms_photo=.45, pack=.38, cart=.42, boat=.42, digitize=.45, library=.75, t139068=.5, wall=.65, sank1=.75, djin1=.6)
LONG = [
 (0, "ansar_w", "Armed men in Timbuktu, 2012"), (3.8, "cart"), (9.4, "ms_photo_w", "A Timbuktu manuscript"), (15.2, "pack"), (18.5, "boat"),
 (21.4, "t71_w", "Ahmed Baba Institute, Timbuktu"), (24, "t73_w", "Scanning manuscripts, Timbuktu"), (28.3, "ms_folio_d", "From a Timbuktu family library"), (33.4, "t69_w", "Empty manuscript boxes, Timbuktu"),
 (38, "map_timb"), (44.9, "print_old_w", "Timbuktu, from an old print"), (47.5, "saltcam_w", "Salt traders in Timbuktu, 1911"), (51.7, "map_trade"), (57, "ms_law_d", "Islamic law, from Timbuktu"), (63.3, "street3_w", "Timbuktu"), (67.4, "djin_old_w", "Timbuktu's great mosque, drawn 1896"), (72.7, "yahya_street_w", "Sidi Yahya mosque"),
 (76.9, "sank1_w", "Sankoré mosque"), (81.4, "yahya_w", "Sidi Yahya mosque and school"), (87.4, "camel_w"), (91.2, "river1_w", "The Niger near Timbuktu"), (94.9, ("“…the treasures of wisdom come from Timbuktu”", "A popular saying")),
 (99.8, "djin1_w", "Djinguereber mosque"), (104.4, "djin_fort_w", "Djinguereber, early 1900s"), (110.3, "djin2_w"), (115.6, "djin1_w"), (120.3, "djin_fort_w"),
 (124.9, "ms_fattash_d", "Ta'rikh al-Fattash, a history"), (130.4, "ms_letter_d", "A letter calling for peace"), (136.7, "ms_stars", "On the movement of the stars"), (140.5, "ms_arith", "Problems in arithmetic"), (144.3, "ms_loc"),
 (148.4, "library"), (154, "librairie", "A library in Timbuktu"), (157.8, "ms_folio"), (160.4, "library"),
 (167.1, "ms_law_d"), (169.5, ("Ahmad Baba", "Born in 1556")), (173.3, "ms_photo_w"), (176.3, "map_trade"), (182.7, "street1", "Timbuktu"), (187.4, ("About 1,600 books", "By his own account")),
 (191.6, "print_old_w"), (195.5, "river3_w", "The Niger River"), (198.6, "street3_w"), (203.1, "wall"), (210.2, "ms_arith_d"),
 (213.8, "t71_w", "Ahmed Baba Institute"), (218, "t73_w"), (223.7, ("The Ahmed Baba Institute", "Named after the scholar")), (226.3, "t86_w", "Ben Essayouti Library, Timbuktu"), (229.9, "t87_w"),
 (233.5, "ms_folio_d", "Mamma Haidara Library"), (236, ("Abdel Kader Haidara", "Librarian and collector")), (239.5, "river2_w", "The Niger near Timbuktu"), (243.4, "ms_photo_w"), (246.8, "librairie"),
 (254.2, "map_north"), (262.9, "ansar_w", "Ansar Dine fighters, Timbuktu, 2012"), (268, "street1"), (270.6, ("April 2012", "Timbuktu is taken")), (274, "yahya_street_w"),
 (277, "market_w", "Timbuktu market, 1997"), (281, "djin2_w"), (284, "yahya_w"), (287, ("Tombs smashed", "Part of a World Heritage Site")), (291.2, "street3_w"),
 (294.5, "t71_w"), (298, "ms_stars_d"), (302, "ms_loc"), (306, "ansar_w"), (309.8, "t73_w", "Ahmed Baba Institute"),
 (313.8, "pack"), (319.3, "street1"), (323.4, "cart"), (327, "map_bamako"),
 (332.8, "pack"), (339.8, "map_bamako"), (346.9, "boat"), (349.7, "street3_w"), (354.1, "cart"), (361.5, "river2_w"), (364.5, "ms_photo_w"),
 (367.9, "t68_w", "Empty manuscript boxes, Timbuktu"), (372.5, ("Around 350,000?", "Estimates vary widely")), (377.1, "ms_fattash_d"), (381.6, "ms_letter_d"),
 (386.9, "serval_w", "French troops arrive in Bamako, January 2013"), (393.4, "street1"), (397.3, "t69_w", "Ahmed Baba Institute, after the occupation"), (401.5, "t68_w"),
 (405.8, ("It wasn't true",)), (408.5, "ms_folio_d"), (412.2, ("About 4,000 lost", "Burned or stolen, by UNESCO's count")), (417, "t69_w"),
 (422.1, "bamako", "Bamako"), (425, "river5_w", "The Niger near Bamako"), (429.9, "ms_arith_d"), (433.4, "boxes"), (437.8, "ms_photo_w", "Cleaning a manuscript, page by page"),
 (444.5, "icc_w", "International Criminal Court, The Hague"), (450.1, "yahya_w", "Sidi Yahya mosque"), (455.2, "icc2_w"), (461.5, "djin1_w"),
 (465.5, "bamako"), (469.9, "street3_w"), (473.2, ("August 2025", "The first big shipment goes home")), (479.2, "map_timb"), (483.6, "sank1_w"), (488.6, "digitize_w", "Digitizing, Timbuktu"), (491.9, "ms_stars_d"),
 (496.4, "print_old_w"), (502.1, "ms_fattash_d"), (505.5, "ms_law_d"), (508, "ms_stars_d"), (510.8, "library"),
 (514.2, "t86_w"), (517.3, "library"), (521.6, "cart"), (527, "ms_photo_w"),
 (531.4, ("Lalibela", "Next time")), (535.2, "giy2_w", "Lalibela, Ethiopia"),
]
SHORTS = [
 [(0, "street1", "Timbuktu, Mali"), (4.8, "sank1"), (11.6, "ms_photo", "A Timbuktu manuscript"), (14.1, "pack"), (19.7, "map_bamako_v"), (23.6, "boat"), (27.2, "cart"), (31.9, ("Around 350,000?", "Estimates vary widely")), (38.9, "t139068", "Empty manuscript boxes, Timbuktu"), (45.3, "ms_photo")],
 [(0, "ms_photo", "A Timbuktu manuscript"), (6, "map_timb_v"), (11.3, "ms_fattash", "A West African history"), (16.7, "ms_stars", "On the movement of the stars"), (20, "ms_arith", "Problems in arithmetic"), (23.4, "ms_folio"), (29.1, "ms_fattash"), (35.8, "library"), (38.9, "wall"), (41.3, "digitize", "Digitizing, Timbuktu")],
 [(0, "sank1", "Timbuktu"), (2, ("Ahmad Baba", "Born in 1556")), (7.2, "ms_fattash", "A Timbuktu manuscript"), (11.1, "djin1", "Djinguereber mosque"), (14.5, ("1591", "A Moroccan army takes Timbuktu")), (19, "street1"), (26.1, "library"), (29.2, ("About 1,600 books", "By his own account")), (33.5, "ms_photo"), (38, "t139068", "Ahmed Baba Institute"), (42.5, "pack")],
]
