# no Marvel artwork, film footage or costumes; real people only in their own photos
CLIPS = dict()
PHOTOS = {k: k for k in """arad ditko_w downey_w favreau feige_w feige2_w feige3_w kirby_w kirby_show_w merrill_w panel_w panini_w perelman perelman2 cards shop_w disney_w disney_gate_w disney_ops_w shutter_w
 stanlee_w newsstand_w shop2_w shop4_w theatre_w theatre2_w projector_w clapper_w camera_w""".split()}
DRAWN = dict(dia_rights="Who owned the film rights", dia_licence="Licensing vs. owning", dia_loan="The 2005 loan", dia_buy="Growth paid for with debt",
             dia_rights_v="Who owned the film rights", dia_licence_v="Licensing vs. owning", dia_loan_v="The 2005 loan", dia_buy_v="Growth paid for with debt")
OWN = dict(toys=("002", "7d2bd3146f43.mp4"), paper=("008", "36996fbeed2f.mp4"), sign=("008", "388e684f549b.mp4"), docs=("008", "c50aa35fd81c.mp4"), calc=("008", "182620fa9384.mp4"), gavel=("008", "648a729804d0.mp4"),
           scales=("008", "3e8e22d230be.mp4"), cardhouse=("008", "96454272b76f.mp4"), office=("008", "fd28990403b3.mp4"), hand=("008", "868ea62552d4.mp4"), ticker=("004", "e8899f16d7ae.mp4"), fall=("008", "1020272d110d.mp4"),
           boardroom=("008", "22fa867a4575.mp4"), notebook=("008", "c0717ed278fb.mp4"), coffee=("008", "c8b1a6eda633.mp4"), window=("008", "8d01aedc2193.mp4"), sunrise=("006", "692be9ab7e97.mp4"), receipts=("002", "68bb471378be.mp4"),
           cash=("003", "1d37d1e6acd6.mp4"), filebox=("006", "9bb7f26c905c.mp4"), ocean=("001", "40f33778eb0b.mp4"), glass=("004", "6c4a9490f327.mp4"), nyse=("003", "b5a5844cdb07.mp4"), board=("003", "6764ca79c785.mp4"), budget=("002", "31812457e008.mp4"))
LONG = [
 (0, "shop_w"), (3.3, ("1996: bankrupt", "It could not pay its debts")), (8.7, "docs"), (12.6, "sign"), (16.2, "disney_w", "Walt Disney Studios, Burbank"), (21, "kirby_show_w", "A comic art exhibition, 2018"),
 (27.4, "cash"), (30.6, ("Debt. Ownership.", "And one risky loan")),
 (35.3, "newsstand_w", "A comic book stand, 1945"), (39.4, "stanlee_w", "Stan Lee, 1975"), (43.5, "kirby_w", "Jack Kirby, 1982"), (45.1, "ditko_w", "Steve Ditko, 1959"), (47.8, "kirby_show_w"), (54, ("Heroes with problems", "Flaws and money worries")), (59.5, "shop2_w"),
 (65.1, "toys"), (71.5, "theatre_w"), (76.3, "projector_w"), (82.2, ("Valuable on paper", "Not yet on screen")), (87.3, "perelman", "Ronald Perelman, 2009"), (91.4, ("1989", "He buys Marvel for about $82 million")), (94.3, "nyse"), (98.1, "perelman2"),
 (104.6, "shop_w"), (108.5, "cash"), (114, "shop4_w"), (120, ("Millions of copies", "Of some single issues")), (123.5, "shop2_w"), (128, "ticker"),
 (132.9, "dia_buy"), (138.9, "panini_w", "The Panini brothers, Modena"), (142, "dia_buy"), (145.3, "docs"), (148.2, "nyse"), (153.8, "cardhouse"), (158.1, "glass"),
 (161.8, ("Printed in the millions", "Never going to be rare")), (166.2, "fall"), (167.9, "shutter_w"), (170.3, "cards", "Collector cards"), (173, "office"), (179.3, "fall"), (182.1, "calc"),
 (186.2, "paper"), (188.9, ("December 27, 1996", "Marvel files for Chapter 11")), (193.8, "scales"), (197.8, "perelman", "Ronald Perelman, 2009"), (199.9, "docs"), (201.6, ("Carl Icahn", "He held much of the debt")), (205.5, "boardroom"), (208.4, "gavel"), (212.9, "sign"),
 (215, "toys"), (219.2, ("Toy Biz", "A maker of Marvel toys")), (224.4, "receipts"), (227, "arad", "Avi Arad"), (230, "hand"), (232.5, ("1998", "Marvel Enterprises")), (236.8, "calc"), (240, "receipts"), (247.2, "office"), (250.6, "sunrise"),
 (253.6, "cash"), (258, "disney_ops_w", "A studio lot, Burbank"), (261, "sign"), (265.7, "dia_licence"), (272.1, "dia_rights"),
 (288, "docs"), (292.4, ("Most other heroes: about $25 million", "By one account. Not confirmed")), (300.4, "filebox"), (306.3, "theatre2_w"), (314.3, ("Spider-Man, 2002", "More than $800 million worldwide")), (319.8, "cash"), (323.1, "receipts"),
 (326.3, "coffee"), (330, ("Subscribe to Quiet Wealth", "True money stories, facts checked")),
 (334, "camera_w"), (337, ("David Maisel", "Former film executive")), (343, "clapper_w"), (350.6, "cash"), (356.5, "merrill_w", "Merrill Lynch, New York"), (362, "dia_loan"),
 (372.9, ("The security", "Captain America, the Avengers, Black Panther and more")), (379.8, "scales"), (383.8, "cardhouse"), (388.5, "sign"), (392, "filebox"), (395, ("Iron Man", "A second-tier hero")), (400.6, "shop2_w"), (403.5, "disney_gate_w", "Studio gates, Burbank"), (407.3, "office"),
 (409.3, "feige_w", "Kevin Feige, 2017"), (413.5, "feige2_w"), (417.9, ("2007", "Head of production")), (421.1, "feige3_w", "Kevin Feige, 2016"), (425.9, "kirby_show_w"), (430.4, "favreau", "Jon Favreau, 2016"), (432.6, "downey_w", "Robert Downey Jr., 2008"), (439.9, "cardhouse"), (442.1, "dia_licence"),
 (447.1, "projector_w"), (450.5, ("More than $580 million", "Iron Man, worldwide")), (456.7, "theatre_w"), (464.4, "panel_w", "Downey and Favreau at Comic-Con, 2012"), (467.1, "camera_w"), (472, ("Two films, one world", "The profits belong to Marvel")), (477.5, "cash"),
 (480.7, "disney_w", "Walt Disney Studios, Burbank"), (485, ("August 31, 2009", "About $4 billion")), (490.7, "disney_gate_w"), (496.8, "ticker"), (500.7, "theatre2_w"), (504.7, ("Avengers: Endgame, 2019", "Billions across the series")), (510.6, "sign"), (515.3, "disney_ops_w"), (521.2, ("1996: bankrupt", "2009: about $4 billion")), (527.1, "dia_loan"), (531.9, "kirby_show_w"), (535, "window"),
 (538.3, "coffee"), (541.7, ("Debt magnifies everything", "The good years and the bad")), (546.6, "fall"), (549.9, "budget"), (554.3, "dia_licence"), (562.4, "clapper_w"), (566.5, ("Who owns what you build?",)), (570.9, "ocean"), (578.7, "notebook"),
 (584.3, ("Not financial advice",)), (589.5, "shop_w"), (594.2, "sunrise"),
]
SHORTS = [
 [(0, "shop_w"), (4.4, ("1996: bankrupt",)), (7.6, "dia_buy_v"), (15.5, "fall"), (18.4, "shutter_w"), (21.8, "dia_licence_v"), (29.2, "merrill_w", "Merrill Lynch"), (32.6, "clapper_w"), (35.2, "disney_w", "Walt Disney Studios"), (37.8, ("About $4 billion", "13 years later")), (40.8, "sunrise"), (43.4, "kirby_show_w")],
 [(0, "clapper_w"), (6, "cash"), (7.6, "dia_loan_v"), (17.7, ("The security: its own heroes",)), (23.2, "cardhouse"), (28.5, "office"), (30.8, "downey_w", "Robert Downey Jr., 2008"), (36, ("More than $580 million", "Iron Man, worldwide")), (39.4, "theatre_w"), (41.3, "shop_w")],
 [(0, "theatre2_w"), (2.5, ("More than $800 million", "Spider-Man, 2002")), (5.8, "theatre_w"), (8.1, "sign"), (11, "dia_licence_v"), (25.2, "camera_w"), (28.5, "disney_gate_w"), (31.4, "notebook"), (35.2, ("Who owns it?", "Who keeps the profit?")), (38.8, "coffee")],
]
