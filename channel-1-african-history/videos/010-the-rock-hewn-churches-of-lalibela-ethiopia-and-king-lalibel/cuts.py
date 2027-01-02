CLIPS = dict(chisel=4457895, rain=14213658, rain2=7401029, jeru=4166630, jeru2=4166659, bees=10575291, candles=31799466, candles2=31799465)
PHOTOS = {k: k for k in """amawin_w crosses_w debre_w doorlight_w dragon_w drum_w em25_w em26_w george_w george2_w giobase giobase_w gioc gioc_w giohew1 giohew1_w giohew3 giohew3_f giohew3_w giosky giosky_w golg golg_w golg2_w land land_w libcrowd_w libdoor_w libfar_w libin_w libshade_w
 manus_f manus_w mar2_w marms_w mary mary_w mary2_w med1_w med2_w med3 med3_w med4_w medplan_f medplan_v medplan_w meskel meskel_w pillar_w priestgab_w riders_w roof_w timp_w tomb_w tree_w tunnel tunnel2 tunnels vigil vigil_w land2_w gioc2_w monkread_w simonmed_f gioplan_f plan_v
 medin1_w medin4_w medsim_w ezstone_w ortel_w steps_w scoria_w font_w stele_f stelae_f salcoin_f coin_v alv_f alv_d george em26 tomb wall19_w loot3_f""".split()}
DRAWN = dict(map_benin="Benin City, Nigeria", map_lali="Lalibela, Ethiopia", map_jer="From Jerusalem to Lalibela", dia_steps="Carved from the top down", dia_site="Eleven churches", dia_steps_v="Carved from the top down", dia_site_v="Eleven churches", map_lali_v="Lalibela, Ethiopia", map_jer_v="From Jerusalem to Lalibela")
FOCUS = dict(giosky=.5, giohew1=.5, gioc=.5, golg=.5, george=.3, vigil=.45, meskel=.5, land=.4, em26=.5, mary=.5)
LONG = [
 (0, "giosky_w"), (3, "gioc_w"), (5.5, "giohew1_w"), (9, "amawin_w"), (13.6, "land_w", "Lalibela, Ethiopia"), (17.6, "gioc2_w", "Bete Giyorgis, seen from the hillside"), (23.9, "giohew3_w"), (27.5, "priestgab_w", "Inside Bete Gabriel-Rufael"), (31.1, "alv_d", "From Francisco Álvares's book, 1540"), (36.4, "giosky_w"),
 (40.8, "crosses_w", "A priest at Lalibela"), (45, "stele_f", "Aksum, Ethiopia"), (49, "ezstone_w", "The Ezana Stone, 4th century"), (53.2, "stelae_f"),
 (57.7, "manus_f", "A priest with an old manuscript, Lalibela"), (62.2, "manus_w"), (66, "drum_w", "A church drum, Lalibela"), (69, "mary_w", "Painted ceiling, Bete Maryam"), (73.5, "jeru", "Jerusalem"),
 (78, "map_lali"), (84, "land2_w", "The highlands near Lalibela"), (88.2, "land_w"), (92, ("King Lalibela", "Ruled from around 1181 to 1221")), (96, "giohew3_f"),
 (99.7, "bees"), (109, "tomb_w"), (113, ("“The bees recognise his sovereignty”", "How his name is often explained")), (117, "bees"),
 (122.7, "gioc_w"), (126.1, "salcoin_f", "A coin of Saladin"), (133, "jeru2", "Jerusalem"), (136.5, "map_jer"), (142, "libfar_w", "Bete Abba Libanos"),
 (146.3, "scoria_w"), (150.4, "dia_site"), (156.5, "golg_w", "Carved figure, Bete Golgotha"), (159.5, "golg2_w"), (162.2, "land_w"),
 (165.5, "dia_site"), (170.6, "tunnels", "Tunnels and passages between the churches"), (174.5, "giosky_w", "Bete Giyorgis, the church of Saint George"), (178.5, "giobase_w"),
 (181.9, "debre_w", "Volcanic rock, red and grey"), (187, "riders_w"), (190.8, "meskel_w"),
 (195, "dia_steps"), (204.5, "giohew1_w"), (207.8, "gioc_w"),
 (211.2, "dia_steps"), (219, "medin1_w", "Bete Medhane Alem"), (223.3, "libdoor_w", "Bete Abba Libanos"), (227, "em26_w", "Bete Amanuel"),
 (230.6, "chisel"), (235.5, "meskel_w"), (239, "debre_w"), (242.5, "em25_w", "Bete Amanuel stands free in its pit"), (245.5, "libfar_w", "Bete Abba Libanos, joined to the cliff"),
 (249.2, "rain"), (256, "giobase_w"), (260.7, "font_w"), (264, "steps_w"),
 (268.3, "med2_w", "Bete Medhane Alem"), (272.5, "medplan_f", "Drawn in 1885"), (277, "med3_w"), (280.4, "medsim_w", "Its pillars, drawn in 1885"), (283.5, "medin4_w", "Inside Bete Medhane Alem"),
 (286.7, "pillar_w"), (290.5, "candles2"), (294.8, "doorlight_w"), (299.5, "mary2_w"),
 (304.4, "libin_w", "Inside Bete Abba Libanos"), (308.7, "riders_w"), (314.5, ("Four or five phases?", "7th to 13th century, many scholars think")), (320, "libdoor_w"), (325, "em26_w"), (330, "simonmed_f", "Plan of Bete Medhane Alem, 1885"),
 (332, "med1_w"), (337, "golg2_w"), (340.7, "tree_w"), (344.3, ("Roha became Lalibela", "The town took his name")),
 (348.8, "giosky_w", "Bete Giyorgis"), (354.8, "giohew1_w"), (358.5, "gioplan_f", "Plan of Bete Giyorgis, 1885"), (361.8, "giohew3_f"), (365, "tunnels"), (368.3, "giohew3_w"),
 (371.2, "george_w", "Saint George, painted in Bete Giyorgis"), (376.5, "george2_w"), (380, "dragon_w"), (383, "gioc_w"), (385.5, "giobase_w"),
 (388.5, "alv_f", "Álvares's book, printed in 1540"), (394, "ortel_w", "An old European map of Ethiopia"), (399.9, "libcrowd_w"), (402.4, "alv_d"), (408, ("He swore by God", "That every word was true")),
 (412.5, "doorlight_w"), (415, "monkread_w", "Reading at a church door, Lalibela"), (419.5, "priestgab_w"), (423, "crosses_w"), (426.3, "manus_w"),
 (429, "candles"), (432, "vigil_w", "Christmas vigil, Lalibela, January 2020"), (437, "timp_w", "Priests at Timket, Addis Ababa"), (442.8, "vigil_w"), (450, "candles2"),
 (452.5, ("1978", "One of the first World Heritage sites")), (457.2, "rain2"), (461.5, "debre_w"), (465, "roof_w", "A protective roof at Lalibela"), (470.9, "libshade_w"), (474, "mar2_w", "Bete Maryam under its roof"), (477.5, "marms_w"),
 (480.8, "land2_w"), (484.3, "land_w"), (488.5, ("War in 2021 and 2023", "Fighting around the town again in late 2026")), (494, "gioc2_w"), (499, "libfar_w"), (503.3, "candles"),
 (508.4, "giohew1_w"), (513, "giosky_w"), (518.4, "golg_w"), (522, "libcrowd_w"), (526, "alv_f"), (530, "giohew3_w"),
 (534.1, "map_benin"), (538.9, "wall19_w", "Brass plaques from the Kingdom of Benin"), (544.2, "loot3_f", "British officers with looted art, 1897"), (547.4, "giosky_w"),
]
SHORTS = [
 [(0, "giosky", "Lalibela, Ethiopia"), (3.5, "meskel"), (6, "giohew1"), (11.1, "dia_steps_v"), (22.2, "med3", "Bete Medhane Alem"), (25.3, "tunnel"), (28.4, "golg"), (31.5, "vigil", "Christmas vigil at Lalibela"), (36.5, "giohew3")],
 [(0, "giosky", "Bete Giyorgis, Lalibela"), (6.2, "plan_v", "Its plan, drawn in 1885"), (10.2, "giohew3"), (14.2, "giobase"), (18.3, "gioc"), (21.5, "george", "Saint George, painted in the church"), (28.3, "giohew1"), (34.5, "tunnel2"), (39, "giosky")],
 [(0, "coin_v", "A coin of Saladin"), (4, "map_jer_v"), (9.2, "land", "The highlands of Lalibela"), (13.3, "giosky"), (18.4, "dia_site_v"), (21.8, "golg", "Bete Golgotha"), (25.7, "gioc"), (29.6, "med3"), (35.3, "mary", "Painted ceiling, Bete Maryam"), (41.8, "giohew3")],
]
