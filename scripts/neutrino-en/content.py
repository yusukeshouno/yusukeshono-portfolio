# English edition of the Neutrino picture books.
# VOLS: (title line 1, title line 2, theme). CAP: page -> caption text ("\n" = paragraph break in notes).
VOLS = [
    ("Whoosh,", "Through Your Hand", "Your hand and the sun"),
    ("The Sun", "at Night", "Particles through the Earth"),
    ("A Glow", "in the Dark", "Traces of invisible particles"),
    ("From Around a", "Black Hole?", "Particles from a distant galaxy"),
    ("Hey, Some", "Are Missing", "Prediction and observation"),
    ("Who Went", "Missing?", "Particles that change kind"),
    ("If We Meet", "Far Away", "Neutrino oscillation"),
    ("The Other", "Particle", "Antineutrinos"),
    ("Where Did This", "Ring Come From?", "An antineutrino's journey"),
    ("Two Particles and", "the Starry Sky", "Neutrinos and the mysteries of the universe"),
]
SERIES = "Neutrino Picture Book"
NOTE_HEAD = "For grown-ups"

CAP = {
3: "The sun.", 4: "Right in its middle,", 5: "a tiny particle was born.", 6: "A neutrino.", 7: "It left the sun,",
9: "off to the Earth.", 10: "To where you are.", 11: "Hold up your hand.", 13: "Whoosh.",
14: "It slipped right through your palm.", 15: "Did you feel anything?",
21: "Night has come.", 22: "Sun, where did you go?", 23: "Even when you look up at the sky,",
24: "all you can see are stars.", 25: "Let's step back and take a look.",
26: "The ground we stand on is on the round Earth.", 27: "If it's night over here,", 28: "it's daytime over there.",
29: "From the sun all the way to you,", 30: "trace a straight line with your finger.",
31: "Look, it goes right through the Earth!", 32: "The particle doesn't mind. Whoosh.",
33: "Into your hand at night,", 34: "the sun's particles come up from under your feet. How did anyone find that out?",
39: "Your hand didn't feel a thing.", 40: "So who noticed the particle?", 41: "Deep, deep under a mountain in Gifu.",
42: "There's a big round tank full of water.", 43: "Pitch dark.", 44: "A particle slipped through. Whoosh.",
45: "And another. Ahead of it, a yellow electron.", 46: "The neutrino bumped into the electron.",
47: "The electron shot off, racing through the water.", 48: "Where the electron went, a faint light spread out.",
49: "The light reaches the bottom of the tank. Which sensors caught it?",
50: "Looking at the same bottom from above... they line up in a ring!", 51: "The neutrino is already gone.",
52: "The trail of light is the particle's clue. Do they come from even farther away than the sun?",
57: "We saw a particle's trail in the water.", 58: "At the South Pole, people wait for neutrinos deep in the ice.",
59: "A light that raced through the ice.", 60: "From its trail, they work out which way the particle came from.",
61: "One, then another. After years of records,", 62: "lots of particles had come from the direction of one galaxy.",
63: "A galaxy, where faraway stars gather.", 64: "In its middle, there's a giant black hole.",
65: "Hot gas swirls close around it.", 66: "When fast particles crash there,", 67: "neutrinos can be born and fly out.",
68: "Did the particle that reached the ice come from there, too?", 69: "Even from faraway galaxies, a message from a particle.",
70: "And from the nearest star, the sun, how many reach us?",
75: "Now let's count the neutrinos coming from the sun.", 76: "Deep inside the sun, particles are being born today, too.",
77: "When they're born, they are electron neutrinos.", 78: "In this book, colors show the kinds. Electron neutrinos are red.",
79: "From the way the sun shines,", 80: "we can predict how many particles come our way.", 81: "About this many should come.",
82: "Now, let's check the red circles.", 83: "Red circles we predicted: 6.", 84: "Red circles we found: 2.",
85: "We checked on another day, too.", 86: "Still too few.", 87: "The particles that left the sun...", 88: "where did they go?",
93: "Yesterday's mystery: not enough red circles.", 94: "Look closely at the colors of the particles.",
95: "First, count only the red ones.", 96: "One, two.", 97: "Now count them all.", 98: "One, two, three, four, five, six!",
99: "Red is the electron neutrino.", 100: "Blue is muon, green is tau. They're all neutrinos.",
101: "When they leave the sun, they're all electron neutrinos.", 102: "But on Earth, we find other kinds, too.",
103: "Counting only red, there are too few.", 104: "Add them all up, and they match the number we predicted.",
105: "The particles we thought had vanished", 106: "had changed into another kind.",
111: "On the way from the sun, the particles changed kind.", 112: "Let's send some from here, too. Blue particles, off you go!",
113: "Under the mountains,", 114: "to the tank beneath a mountain.", 115: "Found one. Blue!", 116: "Found another. This time, red!",
117: "The next one will be...", 118: "which one?", 119: "You can't tell from just one.", 120: "So we send them again and again.",
121: "Depending on how far they travel,", 122: "the share found as red changes.", 123: "Particles sent as blue were found as red.",
124: "Oh, here's a red circle, too. It has a hole in the middle.",
129: "A red circle.", 130: "This one's red, too. It has a hole in the middle.", 131: "Two particles. How are they different?",
132: "Let's look at what comes out.", 133: "First, the red circle.", 134: "When it hits a neutron...",
135: "an electron can pop out.", 136: "An electron's charge is minus.", 137: "Next, the circle with a hole.",
138: "When it hits a proton...", 139: "a positron can pop out.", 140: "A positron's charge is plus.",
141: "The one that made an electron is an electron neutrino.", 142: "The one that made a positron is an electron antineutrino.",
143: "The electron and the positron are each other's “antiparticle.”",
144: "The neutrino and the antineutrino are antiparticles of each other, too.",
149: "Oh, that red ring.", 150: "Was it a red ring from the very start?", 151: "To the place this particle was sent from,",
152: "let's go back.", 153: "This is where the journey began.", 154: "What was sent off was a blue ring.",
155: "From there, under the mountains,", 156: "all the way, far away.", 157: "When it was found over there,",
158: "it was a red ring. It changed kind along the way.",
163: "That red ring. At the start of its journey, it was a blue ring.", 164: "And the blue circle? It can be found as red, too.",
165: "If they travel the same distance,", 166: "which one turns red more easily? Or are they the same?",
167: "We send lots of them and check them one by one.", 168: "Remember these two? The electron and its partner, the positron.",
169: "There are electrons inside your hand, too.", 170: "Electrons are part of matter.",
171: "Their partner, the positron, is part of antimatter.", 172: "The stars, and your hand, are made of matter.",
173: "Why did the universe end up with so much more matter than antimatter?",
174: "The neutrino and the antineutrino. Their journeys might hold a clue.",
}

NOTES = {
17: ["At the center of the sun, nuclear fusion produces neutrinos. Almost all the neutrinos that reach Earth pass straight through our bodies without interacting. Try following the small dot in the pictures together with your child."],
35: ["As the Earth rotates, the side facing away from the sun has night. Most neutrinos from the sun pass right through the Earth, so at night they arrive from below the ground. They don't always come from directly beneath; the direction depends on the time and place."],
53: ["Super-Kamiokande is a water-filled observatory about 1,000 meters underground in the Kamioka Mine, Gifu Prefecture, Japan.",
     "When an electron moves through water faster than light travels in water, faint Cherenkov light spreads out in a cone.",
     "Here we drew an electron heading toward the bottom. The light-blue dots mark sensors that received light. The shape of the lit area and the trail depends on the direction the particle travels."],
71: ["IceCube at the South Pole studies high-energy neutrinos using light produced in the ice. After many observations, it found signals coming from the direction of the active galaxy NGC 1068.",
     "A likely source is the region just outside the central supermassive black hole, where hot gas gathers. Exactly where they are produced is still being studied; the picture shows this hypothesis."],
89: ["From the way the sun produces energy, we can predict how many neutrinos reach Earth. Early observations of the electron type found fewer than predicted, and this remained a mystery for a long time. The numbers of circles are examples for comparison, not measured values."],
107: ["Electron-type neutrinos leaving the sun are shown in red, muon-type in blue, and tau-type in green. The colors are just markers to tell the types apart. The SNO experiment measured both the number of electron-type neutrinos and the total of all three types, showing that they changed type along the way. The numbers and breakdowns in the pictures are for illustration."],
125: ["Even neutrinos born as the same type are more or less likely to be detected as a given type depending on how far they travel and their energy. This is neutrino oscillation. The picture shows an example with the same energy and different distances. Farther does not always mean more likely to change."],
145: ["The red circle stands for an electron neutrino, and the red circle with a hole for its antiparticle. The hole is just this book's marker. Neither has electric charge. With enough energy, the former reacts with a neutron to produce an electron and a proton, and the latter reacts with a proton to produce a positron and a neutron. The pictures focus on the electron and the positron. Plus and minus are their two charges."],
159: ["The ring is an antineutrino, and its color is this book's marker for the type. This example shows muon-type antineutrinos sent off and detected far away as the electron type. Which type it was along the way is not measured, and not every result turns out the same."],
175: ["The electron and the positron are antiparticles of each other, and the positron is an example of antimatter. In today's universe, antimatter is extremely rare compared with matter. Researchers compare how often muon-type neutrinos are detected as the electron type for neutrinos and for antineutrinos, taking into account effects such as Earth's matter, to look for a fundamental difference between the two. Such a discovery could be a clue to the imbalance of matter in the universe, but it would not by itself explain where that imbalance came from."],
}
REFS71 = [("Observation report", "IceCube Collaboration, Science (2022)"), ("DOI", "10.1126/science.abg3395")]

# Narration (read-aloud). Covers read the series and title; other pages read the caption.
NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
VOL_STARTS = [1, 19, 37, 55, 73, 91, 109, 127, 147, 161]
def narration():
    N = {}
    for i, s in enumerate(VOL_STARTS):
        a, b, _ = VOLS[i]
        N[s] = f"Neutrino Picture Book, volume {NUM[i]}. {a} {b}"
        if not N[s].endswith(("?", "!", ".")): N[s] += "."
    for n, t in CAP.items():
        N[n] = t
    return N

SITE = {
    "title": "Neutrino Picture Books — 10 Volumes",
    "h1small": "Neutrino", "h1": "Picture Books: 10 Volumes",
    "lead": "Picture books about neutrinos, made for my five-year-old son. Across ten volumes, a neutrino born in the sun travels through your hand and through the Earth.",
    "desc": "A tiny particle born at the center of the sun: the neutrino. Ten picture books, 176 pages, following its journey through the palm of your hand.",
}

# Manual line breaks for on-page captions ("|" = line break). Narration uses CAP unchanged.
CAPBR = {
30: "trace a straight line|with your finger.", 31: "Look, it goes right|through the Earth!",
41: "Deep, deep under|a mountain in Gifu.", 46: "The neutrino bumped|into the electron.",
49: "The light reaches the bottom of the tank.|Which sensors caught it?",
50: "Looking at the same bottom from above...|they line up in a ring!",
60: "From its trail, they work out|which way the particle came from.", 64: "In its middle, there's|a giant black hole.",
68: "Did the particle that reached the ice|come from there, too?", 102: "But on Earth, we find|other kinds, too.",
123: "Particles sent as blue|were found as red.", 142: "The one that made a positron|is an electron antineutrino.",
143: "The electron and the positron|are each other's “antiparticle.”", 150: "Was it a red ring|from the very start?",
163: "That red ring. At the start of its journey,|it was a blue ring.", 167: "We send lots of them|and check them one by one.",
168: "Remember these two?|The electron and its partner, the positron.", 169: "There are electrons|inside your hand, too.",
}
