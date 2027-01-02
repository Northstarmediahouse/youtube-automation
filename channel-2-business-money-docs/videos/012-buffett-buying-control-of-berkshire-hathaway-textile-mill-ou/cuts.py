CLIPS = dict(loomA=10628544, loomB="10628544b", loomC="10628544c", loomD="10628544d", reels=41032674, bobbin=35469631, fastloom=30183333, empty=8219164, cigar=9208702, cigar2=6997005, phone=1721320, pennies=7062994, board=6951393, letter=5778854, pen=8478946, rowing=11595200, boats=11014643, boat=9633849,
 tree=40382393, bills=5466769, notebook=5480588, cotton=40754470, car=33129205, tvcam=40153225, brick=18644754, train=28865255, river=29581749, wind=35440669, ledger=7235016)
PHOTOS = {k: k for k in """hath hath_w hath_d hathside hathside_w ku ku_w sel sel_w prem_f prem_v omaha omaha_w omapc_w omapc2_w cert cert_w geico_w fair2 fair2_w ni ni_w ni2_w meeting meeting_w wams_w
 carding_f combing_f inter_f spinning_f spinning_v spooling_f warping_f weaving_f inspecting_f adams_f albion_f coventry_f philipe_f stanton_f stanton_v row_f""".split()}
DRAWN = dict(dia_plan="The plan", dia_offer="The eighth of a dollar", dia_split="Who owned Berkshire", dia_machines="Why the savings vanished", dia_worth="Net worth of the company", dia_offer_v="The eighth of a dollar", dia_split_v="Who owned Berkshire", dia_machines_v="Why the savings vanished")
FOCUS = dict(hath=.38, ku=.45, sel=.52, ni=.45, meeting=.72, omaha=.5, hathside=.4, fair2=.5, cert=.5)
LONG = [
 (0, "loomA"), (3.6, ("12.5 cents a share",)), (7.1, "weaving_f", "A Berkshire weaver, 1944"), (12.6, "loomB"), (14.7, "ku_w", "Warren Buffett, 2005"),
 (18.7, ("About $200 billion", "His own estimate")), (23.5, "hath_w", "Hathaway Mills, photographed in 2007"), (28.9, "sel_w", "Warren Buffett, 2015"), (33, "meeting_w", "Berkshire Hathaway's 2025 meeting"),
 (37.1, "cotton"), (42.1, "wams_w", "New Bedford's mills, drawn in 1876"), (45.6, "hathside_w", "Hathaway Mills, New Bedford"), (48.1, "coventry_f", "Berkshire Fine Spinning, 1944"), (52, "adams_f", "Adams, Massachusetts, 1944"), (55.8, "row_f", "Inside the Berkshire mills, 1944"),
 (58.9, "bobbin"), (61.7, "reels"), (66.5, "dia_worth"), (76.5, "fair2_w", "A derelict New Bedford mill"),
 (78.8, "omapc_w", "Omaha, Nebraska, on an old postcard"), (82, "omapc2_w"), (85.1, ("Benjamin Graham", "His teacher")), (89.1, "cert_w", "An old stock certificate"), (93.3, "pennies"),
 (97, "cigar"), (99.5, ("Cigar butts",)), (101.6, "cigar2"), (106.3, "cigar"),
 (110.5, "philipe_f", "A Berkshire mill, Fall River, 1944"), (113.5, "reels"), (119.5, ("December 1962", "Buying at about $7.50 a share")), (123.5, "cert_w"), (127.7, "dia_plan"),
 (133.3, "hath_d"), (136.5, "spooling_f", "Spooling yarn, 1944"), (139.3, "stanton_f", "Seabury Stanton, 1957"), (145, "phone"),
 (149.9, ("$11.50", "Agreed out loud")), (152.8, "stanton_f"), (155.7, "board"), (158.6, "dia_plan"), (163.5, "loomC"),
 (166.3, "letter"), (170.5, "hathside_w"), (175.3, ("$11.375", "Not $11.50")), (179.5, "letter"), (184.6, "dia_offer"), (192.8, "pennies"),
 (195.7, "sel_w"), (198.4, ("He didn't sell", "He bought more")), (202.3, "cert_w"),
 (207.2, "albion_f", "A Berkshire mill, Rhode Island, 1944"), (213.4, "board"), (218.9, "stanton_f", "Seabury Stanton"), (222.8, "hath_w"),
 (226.1, "warping_f", "Inside a Berkshire mill, 1944"), (229.2, "reels"), (235, "prem_f", "Warren Buffett, 2010"), (239.2, "meeting_w"), (242.3, ('"A monumentally stupid decision"', "Letter to shareholders, 2014")),
 (246, "loomB"), (248.9, ("Ken Chace", "Put in charge of the mills")), (252.3, "carding_f", "Carding cotton, 1944"), (255.5, "spinning_f"),
 (259.3, "ni_w", "National Indemnity, photographed later"), (266, ("$8.6 million", "March 1967")), (270.4, "letter"), (275.8, "ni2_w"), (279.5, "omaha_w", "Omaha today"),
 (283.8, "ni_w"), (287.3, "ledger"), (292.2, "dia_split"), (302, "cert_w"),
 (306.3, ("About $100 billion", "His own estimate")), (311.6, "meeting_w"), (315, "sel_w"), (321.3, "notebook"),
 (329.4, "hath_w"), (333, "combing_f", "Combing cotton, 1944"), (336.6, "inter_f"), (340, "fastloom"), (344.5, "bobbin"),
 (347.4, "dia_machines"), (358, "loomC"), (361.3, "empty"), (364.6, ("Cost: about $13 million", "Sold for about $163,000")), (370, "loomD"), (374.2, "inspecting_f", "Checking the cloth, 1944"), (377.9, "fair2_w"),
 (380.5, "rowing"), (386.4, "boats"), (390, "boat"),
 (393.9, "prem_f"), (397.4, "tvcam"), (403.8, "hath_d"), (405.9, "ni2_w"), (409.3, "loomB"), (412.4, ("Twice as much", "His estimate, 2010")),
 (417.9, "sel_w"), (423, "tree"),
 (434.6, "ku_w", "Warren Buffett, 1930 to 2026"), (440.2, "adams_f", "A Berkshire mill, 1944"), (444.1, "meeting_w", "Shareholder meeting, 2025"), (446.7, "geico_w", "GEICO"), (448.6, "train"), (450.6, "wind"), (452.7, "omaha_w"), (454.4, "hath_w"), (456.4, "sel_w"),
 (460.9, ("1. Anger", "Wait a day")), (465.2, "letter"), (469.8, "phone"), (474.8, "river"),
 (478.9, ("2. Sunk costs", "Where should the next dollar go?")), (483, "loomD"), (488, "car"), (490.5, "pen"), (493.1, "bills"),
 (498.9, ("3. Name the mistake", "Then build")), (503.3, "loomA"), (507, "ni_w"), (510, "meeting_w"), (513.5, "notebook"),
 (519.7, "hath_w", "Hathaway Mills, torn down in 2014"), (525, "brick"),
]
SHORTS = [
 [(0, "ku", "Warren Buffett"), (2.9, "spinning_v", "A Berkshire mill, 1944"), (6.2, "stanton_v", "Seabury Stanton, 1957"), (10.5, "letter"), (13.4, "dia_offer_v"), (17.5, ("He refused to sell", "He bought more")), (20.6, "cert", "An old stock certificate"), (24.2, "loomA"), (26, ('"A monumentally stupid decision"', "His 2014 letter")), (30, "sel"), (32.9, "hath", "Hathaway Mills"), (35.5, "river"), (39.4, "hathside")],
 [(0, "prem_v", "Warren Buffett"), (3, "spinning_v", "A Berkshire mill, 1944"), (5.5, "loomA"), (10.1, "bobbin"), (12.6, "dia_machines_v"), (21.3, "empty"), (24, ("Cost: about $13 million", "Sold for about $163,000")), (29, "fair2"), (31.6, "rowing"), (36, "boats"), (39.9, "sel")],
 [(0, "ni", "National Indemnity, Omaha"), (3, "sel", "Warren Buffett"), (6.7, "omaha"), (9.1, "ledger"), (11.5, "hath", "Hathaway Mills"), (13.7, "dia_split_v"), (24.6, "cert", "An old stock certificate"), (27.3, ("About $100 billion", "His own estimate")), (31.9, "meeting", "Berkshire Hathaway's 2025 meeting"), (34.1, "ku"), (38, "hathside")],
]
