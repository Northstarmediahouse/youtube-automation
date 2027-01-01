CLIPS = dict(bags=3365496, plantA=4198778, plantB=4198781, plantC=4198767, quarry=30911534, quarry2=31100028, ship=29904000, port=35907902, cranes=36091566,
             lagos1=29103994, lagos2=28925673, lagos3=28920106, traffic=31661044, refA=12891229, refN=10386895, refB=12891231, pumps=39102373, pump=15556113, sugar=5987613, sugar2=8580865,
             naira=27165162, market=27165007, tractor=12066569, build=10810476, build2=27531033, concrete=39924262, pasta=40118106)
PHOTOS = dict(portrait="portrait", deal="deal2014", governors="governors", sultan="sultan", kano54="Photo_View_of_the_market_square_in_the_city_o", bowls="Photo_Wooden_bowl_vendors_at_Kano_market_1954",
              kano="Kano_market", grains="Kano_Grains_Market__Dawanau_Market_", dawanau="Dawanau_Market", spices="Sandalwood_and_incense_materials_at_Kurmi_Mar", azhar="The_Al_Azhar_Mosque_in_Cairo_from_2010s_12",
              obajana="Dangote_cement_plant_Obajana_Kogi_state_Niger", bridge="Lagos_Lekki_Ikoyi_Link_Bridge", bridgeN="Lekki_link_bridge_at_night", zone="Lekki_free_trade_zone", column="Worlds_largest_crude_destillation_column_Dang",
              rocket="Column_Dangote_refinery", vessel="Vessel_at_Dangote_refinery_site__Lagos", water="Water_Way_at_Leki_village_by_Dangote_Refinery", palms="Palm_trees_beside_Dangote_Refinery_at_leki_vi")
DRAWN = dict(map_nigeria="Nigeria", map_africa="Dangote Cement across Africa", map_africa_v="Dangote Cement across Africa")
FOCUS = dict(pump=.75, plantC=.4)
OWN = dict(factory=("001", "4a94beaa9cdf.mp4"), notebook=("001", "9e1ff8c121d7.mp4"), coffee=("003", "d17de6c62199.mp4"), ticker=("004", "e8899f16d7ae.mp4"), fall=("002", "58bd403501b7.mp4"))
LONG = [
 (0, "bags"), (2.2, "ship"), (6.2, "naira"), (8.2, ("Trade it, or make it?",)), (10.8, "plantA", "Stock footage"), (14, "sugar"), (17, "portrait", "Aliko Dangote, 2011"), (20.5, ("Richest person in Africa", "Forbes estimate, 2026")), (24.2, "lagos2", "Lagos, Nigeria"), (29, "quarry"),
 (33.5, "map_nigeria"), (39.8, "kano54", "Kano, 1954"), (47, "grains", "Kano grain market"),
 (55, "kano", "Kano"), (58.6, ("The schoolboy trader", "Cartons of sweets, a small profit")), (63.9, "spices", "Kurmi Market, Kano"),
 (69.2, "azhar", "Al-Azhar Mosque, Cairo"), (72.8, "dawanau", "Dawanau Market, Kano"), (78.8, "naira"), (88.1, ("Paid back quickly",)),
 (92.4, "traffic", "Lagos"), (97.2, "sugar2"), (99.3, "bags"), (102, "build"),
 (109.5, "lagos1"), (115.2, "build2"), (120.5, "cranes"), (124, "ship"),
 (127.7, "port"), (133.4, "cranes"), (139.6, ("A small slice", "Between the seller abroad and the buyer at home")), (144.7, "factory"),
 (149.6, "lagos3"), (153.4, "refN", "Stock footage"), (156.8, ("Mid-1980s", "Nigeria's currency is sharply devalued")), (163, "naira"), (170, "bridge", "Lagos"), (176.5, "plantC", "Stock footage"),
 (184.1, ("About 1999", "From importer to maker")), (188, "plantB"), (192.4, "quarry2"),
 (200.3, "sugar"), (207.2, ("Dangote Sugar", "One of Africa's largest refiners")), (211.8, "pasta"), (215.2, "bags"),
 (218.2, "quarry2"), (221, "quarry"), (225.5, "plantA"), (231.6, ("Years of work", "Before a single bag is sold")),
 (236.6, "obajana", "Dangote's plant at Obajana"), (241.5, "map_nigeria"), (246.9, "plantC"), (250, "build"), (255.5, "concrete"), (260.1, ("Critics: too much market power", "The company says it had no special protection")), (267, "portrait"),
 (270.9, "ship"), (275, "bags"), (280, ("2010", "Dangote Cement joins the stock exchange")), (284.9, "plantB"),
 (288.4, "map_africa"), (301.4, "plantA"),
 (306.4, ("Own every step",)), (309.8, "quarry2"), (312.6, "plantC"), (315, "bags", "Stock footage"), (319.5, "plantB"),
 (325, ("2008", "First time on Forbes's billionaires list")), (329.9, "portrait"), (335.5, "deal", "Dangote, left, in 2014"), (340.8, ("Mostly companies, not cash",)),
 (345.6, ("Subscribe to Quiet Wealth",)), (349.4, "coffee"),
 (353.8, "refA", "Stock footage"), (360, "pumps"), (364.6, "refB"), (370.6, "port"),
 (375.2, "portrait"), (379.8, "column", "Building the Dangote refinery"),
 (386, ("Why build so big?",)), (390.2, "refN", "Stock footage"), (399, "pump"), (404, "lagos3"), (408.2, "rocket"),
 (411.8, "zone", "Lekki Free Zone"), (416.6, "vessel", "Dangote refinery site"), (423.5, "water", "Beside the refinery site"),
 (429.6, "column"), (434.1, ("About $20 billion", "A common estimate; figures vary")), (441.3, "palms", "Coast beside the refinery"), (446.9, ("650,000 barrels a day", "The company's figure, February 2026")), (453, "refB"), (458.7, "rocket"),
 (464.4, "ship"), (470, "pumps"), (475.1, "lagos1"), (480.9, ("About 70 percent", "Of Nigeria's petrol, August 2026")), (486, "pump"), (489.4, ("December 1, 2026", "The refinery joins the stock exchange")), (495, "column"),
 (500, "tractor"), (508.6, "plantC"),
 (514.2, "portrait"), (519.2, ("$28.5 billion", "Forbes, March 2026")), (525, "bridgeN", "Lagos"), (529.5, "ticker"), (533.5, ("Up about $29 billion in a day", "Bloomberg estimate")), (540.4, "fall"), (546.4, "plantB"),
 (550.3, "naira"), (556, "market"), (560.9, "lagos2"),
 (567.8, "governors", "With Bill Gates and Nigerian governors"), (575, "sultan"),
 (581.7, "bowls", "Kano, 1954"), (585.5, "market"), (588.5, "plantA"), (592.7, "refN"), (595.5, ("More than forty years",)),
 (598.3, "notebook"), (603, "kano"), (609.9, ("Know the customer first",)),
 (614, "bags"), (618.8, "sugar"), (621.5, "market"), (625.1, ("Great fortunes, great risk",)), (630.4, "naira"), (636.3, ("Not financial advice",)), (639, "coffee"),
 (642.4, "cranes"), (645.6, "plantC"), (650.0, ("Quiet Wealth",)),
]
SHORTS = [
 [(0, "portrait"), (3.6, "ship"), (8.7, "bags"), (10.8, "port"), (15.3, ("About 1999", "From importer to maker")), (19, "plantB"), (22.2, "sugar"), (24.1, "plantA"), (27, "build"), (32, "map_africa_v"), (37.5, "quarry"), (41, "plantB"), (44.9, "portrait")],
 [(0, "refA", "Stock footage"), (4, "pumps"), (7.7, "refB"), (10.1, "portrait"), (15, "column", "Building the refinery"), (19.9, "zone", "Lekki"), (23.9, "vessel", "The refinery site"), (28.7, ("About $20 billion", "A common estimate")), (33.2, "column"), (36.5, ("650,000 barrels a day", "Designed level")), (40.6, "pump"), (43.3, "lagos1"), (46.1, "portrait")],
 [(0, "portrait"), (5.6, "lagos2"), (7.7, "column", "Building the refinery"), (12, ("Up about $29 billion in a day", "Bloomberg estimate")), (18.6, "plantA", "Stock footage"), (23, "column"), (26.9, "traffic", "Lagos"), (31.5, "naira"), (37, ("Concentration",)), (41, "plantC"), (45.6, "portrait")],
]
