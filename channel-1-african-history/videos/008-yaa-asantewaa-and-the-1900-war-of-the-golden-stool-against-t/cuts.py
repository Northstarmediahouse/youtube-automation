PHOTOS = {k: k for k in """gstool gstool_w gstool_d meeting meeting_w meeting_d submission_w prempeh_w seychelles_w fort_1900s fort_w garrison_w garrison_d people_w palace1874_w
 statue statue_w statue_d statue_far museum house ejisu_fields ambush ambush_w fight_w maxim_w staff_w burn_w burn2_w willcocks_d mahe_forest mahe_forest_w stool_lv_w stool_bm_w stool_top ornament ornament_w ornament2_w
 forest forest_w pano_w qmstool_w chair_d sphere_fort sphere_view harbour merne ccastle_w gw_geo_w gw_fish_w elmina_w sword_w sword2 arch_w theatre_d kente shrine shrine_court shrine_out shrine_drums fort_yard""".split()}
OWN = dict(king=("007", "38dbaabc2240.jpg"))
DRAWN = dict(map_asante="Asante, in today's Ghana", map_exile="Sent into exile", dia_siege="The siege of Kumasi", dia_siege_v="The siege of Kumasi")
FOCUS = dict(statue=.68, gstool=.42)
LONG = [
 (0, "gstool_d", "The real Golden Stool, 1935"), (4, "ambush_w"), (6.3, "meeting_w"), (13.5, "kente"), (17.9, "gstool_w"), (21, ("Nobody sat on it", "Not even the king")), (24.5, "statue_far"), (28.5, "statue_d"), (31.6, ("Yaa Asantewaa", "Queen mother of Ejisu")),
 (35.1, "map_asante"), (41, "palace1874_w", "The king's residence, Kumasi, 1874"), (45.7, "ornament_w", "Asante royal gold, before 1874"), (49, "shrine_court", "Traditional Asante building"), (51.4, "gw_geo_w", "Asante brass gold weights, 1800s"), (53.4, "gw_fish_w"),
 (55.6, "stool_bm_w", "A carved Asante stool"), (59.4, ("Sika Dwa Kofi", "The Golden Stool")), (62.8, "sword_w", "Okomfo Anokye Sword Site, Kumasi"), (66.3, "pano_w"), (70, ("Osei Tutu", "The first Asantehene")), (74, "gstool_w"), (77.1, ("Sunsum", "The spirit of the nation")),
 (80.2, "stool_lv_w"), (85.3, "gstool_w", "On its own chair, with its attendants"), (90.5, "king", "The Asante king, Kumasi, 2017"), (97, "people_w"),
 (99.8, "qmstool_w", "A queen mother's stool"), (103.4, ("Ohemaa", "Queen mother")), (107, "stool_top"), (110.5, "qmstool_w"), (114.4, "museum", "Yaa Asantewaa Museum, Ejisu"), (117.4, "map_asante"),
 (120.8, "elmina_w", "Elmina Castle, on the coast"), (126.6, "ccastle_w", "Cape Coast Castle"), (132.3, "burn2_w", "Kumasi, 1874"), (135.8, "burn_w"), (139.2, "fort_w", "The British fort in Kumasi, 1890s"),
 (145.4, "submission_w", "Prempeh's submission, drawn in 1896"), (152.7, "prempeh_w", "King Prempeh and his attendants"), (157.9, "map_exile"), (163, "harbour", "Mahé, Seychelles"),
 (166, "ejisu_fields", "Near Ejisu"), (170, "house", "Yaa Asantewaa's family house, Besease"), (175.9, "statue_w"), (179, ("Born around 1840", "Exact year unknown")),
 (183.1, "theatre_d", "Map from 1901"), (187.5, "ornament2_w"), (191, "gstool_d"), (193, "forest_w"), (196, "pano_w"),
 (199.3, "meeting_w", "The meeting, 28 March 1900"), (208.6, "prempeh_w"), (211.8, "gstool_w"), (216.9, ("“Why am I not sitting on it?”", "As his demand was reported")),
 (221.9, "meeting_d"), (224.5, "gstool_d"), (229.2, "shrine_out", "Asante shrine house, near Ejisu"), (234.2, "shrine"),
 (237.2, ("Oral tradition", "Versions differ")), (241.5, "shrine_drums"), (246.5, "burn2_w"), (251, "statue_d"),
 (256, ("“If you, the men, will not go forward, we will.”", "As remembered in oral tradition")), (262, "statue_far"), (267.7, "shrine_court"), (272.8, "statue_w"), (275.4, "museum"), (277.6, ("Chosen to lead the war",)), (281.3, "maxim_w", "British soldiers with Maxim guns, Kumasi"),
 (284.9, "sphere_fort", "The fort at Kumasi, 1900"), (288.5, "fort_w"), (292.5, "garrison_w", "Inside the fort, 1900"), (299, "dia_siege"),
 (309, "forest_w"), (313.3, "garrison_d"), (318.3, "ambush_w", "Drawn for the Illustrated London News, 1900"),
 (323.9, "sphere_view", "Looking out from the fort, 1900"), (327.5, "ccastle_w"), (330.5, "sphere_fort"), (333.3, "willcocks_d", "James Willcocks"), (336.2, "staff_w", "Willcocks and his staff at the fort"),
 (339, "fight_w", "From a book printed in 1901"), (345.3, "ambush_w"), (350.2, ("About 1,000 British and allied dead", "Perhaps twice as many Asante. Figures vary.")), (355.5, "pano_w"),
 (358.6, "statue_far"), (361.5, ("Captured, or gave herself up?", "Accounts differ")), (365.9, "merne", "Mahé, Seychelles"), (369.6, "seychelles_w", "Prempeh and followers in exile"), (373, ("1 January 1902", "Asante is annexed")), (376.9, "fort_w"),
 (379.2, "mahe_forest_w", "Mahé, printed in 1908"), (383.5, ("1921", "She dies in exile")), (386.6, "seychelles_w"), (391.9, "ejisu_fields", "Near Ejisu"),
 (396.5, "gstool_w"), (402.4, "forest_w"), (406, ("The stool was never taken",)), (409.3, "chair_d", "An Asante chair of state"), (412.5, "gstool_d"),
 (415.5, "pano_w"), (420, "ornament_w", "Asante royal gold, before 1874"), (423.9, ("Sentenced to death", "By an Asante court")), (427.8, "fort_yard", "The old fort today"), (431.5, "gstool_w", "The Golden Stool, 1935"),
 (435.3, "statue_far", "Yaa Asantewaa monument, Ejisu"), (440, "museum"), (444, ("2000", "100 years since the war")), (448.5, "statue_w"), (451, "arch_w", "Independence Arch, Accra"), (454, ("1957", "Ghana's independence")),
 (457.4, "meeting_w"), (459.4, "gstool_w"), (461.5, "statue_d"), (466, "gstool_d"), (470.6, ("Worth more than any army",)),
 (475.5, "statue_far"), (479.5, ("Timbuktu", "Next time")), (484, "statue_far"),
]
SHORTS = [
 [(0, "gstool", "The real Golden Stool, 1935"), (5.5, ("The Golden Stool", "Asante, Ghana")), (8.7, "sword2", "Okomfo Anokye Sword Site, Kumasi"), (13.3, "forest"), (17.1, "kente"), (21.1, "gstool", "On its own chair"), (25.5, "meeting", "The meeting, 28 March 1900"), (29.6, "ambush"), (32.1, "gstool"), (34.7, "statue")],
 [(0, "meeting", "28 March 1900"), (3.3, "gstool", "The Golden Stool, 1935"), (8.1, "shrine"), (10.3, ("Oral tradition", "Versions differ")), (14.5, "statue"), (19.9, ("Yaa Asantewaa", "Queen mother of Ejisu")), (22.5, "statue"), (24.5, ("“If you, the men, will not go forward, we will.”", "Oral tradition")), (28.6, "statue"), (30.5, "sphere_fort", "The fort at Kumasi, 1900"), (33.5, "dia_siege_v"), (38, "mahe_forest", "Seychelles"), (41.5, "gstool")],
 [(0, "forest"), (3.5, "ejisu_fields", "Ghana"), (6.8, "gstool", "The Golden Stool, 1935"), (12.1, "ambush"), (15, "ornament", "Asante royal gold, before 1874"), (20, ("Sentenced to death", "By an Asante court")), (23.5, "fort_1900s", "The British fort, Kumasi"), (26.5, ("Changed to exile",)), (30, "kente"), (33.7, "gstool"), (38.2, "statue")],
]
