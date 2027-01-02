CLIPS = dict(pour=33938968, pour2=5121754, forest=29636628, palms=35454090, lagos=29103994, lagos2=28925673)
PHOTOS = {k: k for k in """bm236_w bm242_w bm246_w headmaa_w horn1_w horn2_w plaqber_w plaqcam_w detail_w hunters_w drums_w igunhead_w warchief_w bmask_w room25_w idiamet_w idiamethead_w berl29_w idiahead_w tusk_w port4_w portpike_w portmus_w altar_w saltc_w salt2_w wall19_w port2_w port3_w manilla2_w manilla3_w bmext2_w bmcourt_w leiden_w humb_w smith_w horniext_w camb_w palace_w gate_w market_w obacourt_w ovon3_w bmsouth_w coral38_w
 plaqber_f portmet_f horn1_f hunters_f drums_f bmask_f headmaa_f ovon2_f eweka_f loot3_f burnt_f compound_f shrine_f altar36_f dapper_f king1600_f draw97_f iya54_f rooster_f plates_f roofpl_f benair_f lagosm_f headback_f peabody_f wall19_f track_f camp_f march_f iyanow_f
 burnt_v loot2_v portmet_v manilla_v manilla2_v palace_v market_v wall19_v berl29 idiahead horn1 detail bmask room25 drums hunters plaqcam headmaa peabody port4 portpike bm236 idiamet igunhead""".split()}
OWN = dict(niger=("009", "c780a75e1630.jpg"))
DRAWN = dict(map_mali="The Mali Empire, about 1330", dia_wax="Lost-wax casting", dia_wax_v="Lost-wax casting", map_benin="Benin City, Nigeria", map_benin_v="Benin City, Nigeria")
LONG = [
 (0, "berl29_w"), (3, "burnt_f", "The Oba's compound, Benin City, 1897"), (7.5, "bm236_w", "Head of an Oba, British Museum"), (9.6, "tusk_w", "Carved ivory tusk"), (11.6, "wall19_f", "Palace plaques"), (16, "loot3_f", "British officers with looted art, 1897"),
 (21.3, "plaqber_w"), (25, "market_w", "Benin City"), (29.5, "palace_w", "The Oba's palace, Benin City"), (32.7, "leiden_w", "Wereldmuseum, Leiden, Netherlands"), (37.5, "hunters_w"), (40.8, "bmcourt_w", "The British Museum, London"),
 (44.3, "map_benin"), (54.2, "benair_f", "Benin City, Edo State"), (57.8, "market_w"),
 (60.4, "king1600_f", "A king of Benin, in a Dutch book from the 1600s"), (65.5, "headmaa_w"), (70, "dapper_f", "Benin City, printed in 1686"), (74.3, "iya54_f", "The inner city wall, 1950s"), (78, "iyanow_f", "What remains of the walls"),
 (81.2, "draw97_f", "Benin City, drawn by a British officer in 1897"), (85, "drums_w"), (88.7, "igunhead_w", "Probably the casters' ancestor, in clay"), (93, "horn1_w"), (96.5, "rooster_f", "Brass cockerel, 18th century"), (100.2, "obacourt_w", "King's Square, Benin City"),
 (104.4, "plaqber_f"), (108, "detail_w"), (112, "dia_wax"), (124.4, "pour"), (128.2, "horn2_w"), (132, "drums_f"), (135.3, "idiahead_w"), (138, "warchief_w"), (140.5, "headback_f"),
 (143, "port2_w", "A brass manilla from Benin"), (146.5, "salt2_w", "Ivory salt cellar with Portuguese figures"), (151.5, "saltc_w"), (156.3, "port4_w", "A court official holding two manillas"), (160.5, "port3_w"), (162.6, "manilla2_w", "A manilla in a museum in Augsburg, Germany"), (166.3, "manilla3_w"),
 (169.2, "portpike_w", "A Portuguese man, seen by Benin's casters"), (173, "portmus_w"), (176, "portmet_f"),
 (179.5, "peabody_f"), (183.3, "drums_w"), (187, "hunters_f"), (190, "horn1_f"), (192.7, "bm236_w"), (196.3, "headmaa_f"),
 (200.3, "shrine_f", "A royal ancestral altar, 1891"), (205, "altar36_f", "Royal ancestral altars, 1936"), (208.8, "wall19_w"), (212, "roofpl_f", "A palace roof, copied from a plaque"), (215.5, "hunters_w"), (217.6, "plaqcam_w"), (220, "plates_f", "Plaques in a book from 1900"),
 (223.2, "tusk_w"), (226.5, "bmask_w", "Ivory mask of Idia, British Museum"), (231.5, "bmask_f"), (235.5, "berl29_w", "Head of a queen mother, Berlin"), (239.3, "idiamethead_w"),
 (242.3, ("FESTAC, 1977", "Nigeria's festival of Black and African culture")), (248, "room25_w", "The Idia mask, British Museum"), (252.9, "bmsouth_w", "The British Museum, London"), (255.8, "bmask_w"), (258.6, "lagos", "Lagos, Nigeria"),
 (261, "palms"), (265.5, "track_f", "British map of the 1897 expedition"), (269.3, "ovon2_f", "Oba Ovonramwen"), (273.2, "draw97_f"), (275.2, ("James Phillips", "British official, November 1896")), (280.6, "dapper_f"), (284, "tusk_w"),
 (289, "forest"), (298.8, "altar_w", "Brass altar piece from Benin"), (303.2, "track_f"), (305.4, ("January 4, 1897", "The party is attacked on the road")), (312.6, "forest"), (317, "track_f"),
 (322.4, "march_f", "On the British expedition, 1897"), (326, "track_f"), (328, ("Admiral Harry Rawson", "Led about 1,200 soldiers and marines")), (333, "camp_f", "In camp, on the return from Benin"), (337.3, "compound_f", "The Oba's compound during the attack"), (341, "burnt_f", "Inside the burned compound, February 1897"), (344, "draw97_f"), (349.5, "headmaa_f"), (354.3, "march_f"),
 (358.6, "horn1_f"), (362.5, "peabody_f"), (364.8, "tusk_w"), (367.8, "loot3_f", "British officers with looted art, 1897"), (372.8, "burnt_f", "Plaques on the ground, 1897"),
 (378.6, "ovon3_w", "Ovonramwen taken into exile, a modern sculpture"), (382.5, "ovon2_f", "Oba Ovonramwen"), (387.5, "plates_f"), (391.4, "bm242_w", "British Museum"), (393.5, "humb_w", "Humboldt Forum, Berlin"), (395.5, "warchief_w", "Metropolitan Museum, New York"),
 (399.2, "detail_w"), (403.8, "plaqcam_w"), (409, "idiahead_w"), (412, "headmaa_w"),
 (415.9, "gate_w", "Near the Oba's palace, Benin City"), (420, "eweka_f", "Oba Eweka the Second"), (425.8, "palace_w", "The Oba's palace today"), (430, "pour"), (434, "coral38_w", "A modern Benin brass by Phil Omodamwen"),
 (438.8, "lagosm_f", "National Museum, Lagos"), (444.5, "horn2_w"), (450.8, "humb_w", "Humboldt Forum, Berlin"), (456.5, "berl29_w"), (460, "smith_w", "National Museum of African Art, Washington"), (463.6, "horniext_w", "Horniman Museum, London"),
 (466.9, "plaqber_w"), (469.2, "leiden_w", "Wereldmuseum, Leiden"), (473.5, "peabody_f"), (478.2, "camb_w", "Benin heads on show in Cambridge"), (484, "drums_f"), (487.3, "lagos2", "Lagos, Nigeria"),
 (492.9, "gate_w"), (497.5, "palace_w"), (501.5, "hunters_f"), (504.8, "benair_f", "Benin City"), (511.5, "obacourt_w"), (515.2, "palace_w"), (520, "market_w"), (524.5, ("The opening was called off", "November 2025")), (528.2, "gate_w"),
 (530.9, "bmext2_w", "The British Museum from the air"), (535.5, "bmsouth_w"), (540, "bm242_w"), (543.5, "bm246_w"),
 (547.3, "shrine_f"), (551.5, "drums_w"), (555, "loot3_f"), (559, "room25_w"),
 (564.4, "market_w", "Benin City"), (567, "pour"), (571.5, "coral38_w"), (574.5, "berl29_w"), (578.7, "niger", "The Niger River, Mali"), (583.6, "map_mali"),
]
SHORTS = [
 [(0, "horn1"), (3.2, "detail"), (6.7, "drums"), (10, "manilla2_v", "A brass manilla"), (13.3, "portpike", "A Portuguese man, cast in Benin"), (16.8, "port4", "Holding two manillas"), (20, "manilla_v"), (26.1, "dia_wax_v"), (34.5, "berl29"), (39.2, "loot2_v", "British officers with looted art, 1897"), (43.3, "peabody")],
 [(0, "room25", "Ivory mask of Idia"), (7.3, "bmask"), (11, "berl29", "Head of a queen mother"), (14.5, "bmask", "British Museum"), (18, "burnt_v", "Benin City, 1897"), (22.1, "room25"), (25.4, "lagos", "Lagos, Nigeria"), (28.9, "idiamet", "Its twin, in New York"), (33.1, "wall19_v"), (37.3, "hunters"), (40, "bm236", "British Museum"), (43.6, "bmask")],
 [(0, "detail"), (2.6, "map_benin_v"), (12.2, "market_v", "Benin City, Nigeria"), (16.4, "headmaa", "Head of an Oba"), (19.3, "drums"), (22.5, "pour"), (26.5, "igunhead"), (29.5, "dia_wax_v"), (34.3, "loot2_v", "British officers with looted art, 1897"), (38.5, "palace_v", "The Oba's palace today")],
]
