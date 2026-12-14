"""Generate curated movies.csv and realistic user ratings.csv for the Movie Recommendation System."""

from __future__ import annotations

import csv
from pathlib import Path
import random

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Curated catalog of 96 diverse, well-known films with rich metadata
MOVIES = [
    # Sci-Fi & Mind-Bending
    (1, "Inception", 2010, "Sci-Fi|Action|Thriller", "Christopher Nolan", "Leonardo DiCaprio|Joseph Gordon-Levitt|Elliot Page|Tom Hardy", "dream|subconscious|heist|memory|mind-bending", "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a CEO.", 148, 8.8, 35200, "Your mind is the scene of the crime."),
    (2, "Interstellar", 2014, "Sci-Fi|Drama|Adventure", "Christopher Nolan", "Matthew McConaughey|Anne Hathaway|Jessica Chastain|Michael Caine", "space|black hole|wormhole|time dilation|survival", "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.", 169, 8.7, 33800, "Mankind was born on Earth. It was never meant to die here."),
    (3, "The Matrix", 1999, "Sci-Fi|Action", "Lana Wachowski", "Keanu Reeves|Laurence Fishburne|Carrie-Anne Moss|Hugo Weaving", "simulation|cyberpunk|ai|hacker|martial arts", "A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers.", 136, 8.7, 24900, "Welcome to the Real World."),
    (4, "Blade Runner 2049", 2017, "Sci-Fi|Drama|Mystery", "Denis Villeneuve", "Ryan Gosling|Harrison Ford|Ana de Armas|Jared Leto", "cyberpunk|android|dystopia|memory|identity", "Young Blade Runner K's discovery of a long-buried secret leads him to track down former Blade Runner Rick Deckard.", 164, 8.0, 12900, "The key to the future is finally unearthed."),
    (5, "Arrival", 2016, "Sci-Fi|Drama|Mystery", "Denis Villeneuve", "Amy Adams|Jeremy Renner|Forest Whitaker|Michael Stuhlbarg", "linguistics|alien|time|communication|grief", "A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear around the world.", 116, 7.9, 17100, "Why are they here?"),
    (6, "Dune", 2021, "Sci-Fi|Adventure|Drama", "Denis Villeneuve", "Timothee Chalamet|Rebecca Ferguson|Oscar Isaac|Zendaya", "desert|empire|prophecy|space opera|politics", "Paul Atreides arrives on the desert planet Arrakis to protect the most valuable element in the galaxy.", 155, 8.0, 13400, "Beyond fear, destiny awaits."),
    (7, "Dune: Part Two", 2024, "Sci-Fi|Adventure|Action", "Denis Villeneuve", "Timothee Chalamet|Zendaya|Rebecca Ferguson|Javier Bardem", "desert|rebellion|prophecy|war|space opera", "Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.", 166, 8.6, 8900, "Long live the fighters."),
    (8, "Ex Machina", 2014, "Sci-Fi|Drama|Thriller", "Alex Garland", "Domhnall Gleeson|Alicia Vikander|Oscar Isaac", "ai|turing test|android|isolation|manipulation", "A young programmer is selected to participate in a ground-breaking experiment in synthetic intelligence by evaluating a humanoid AI.", 108, 7.7, 12600, "There is nothing more human than the will to survive."),
    (9, "Her", 2013, "Sci-Fi|Romance|Drama", "Spike Jonze", "Joaquin Phoenix|Scarlett Johansson|Amy Adams|Rooney Mara", "ai|loneliness|love|future|technology", "In a near future, a lonely writer develops an unlikely relationship with an operating system designed to meet his every need.", 126, 8.0, 13900, "A Spike Jonze Love Story."),
    (10, "Everything Everywhere All at Once", 2022, "Sci-Fi|Action|Comedy", "Daniel Kwan", "Michelle Yeoh|Stephanie Hsu|Ke Huy Quan|Jamie Lee Curtis", "multiverse|family|martial arts|absurdist|identity", "A middle-aged Chinese immigrant is swept up in an insane adventure in which she alone can save existence by exploring other universes.", 139, 7.8, 11400, "The universe is so much bigger than you realize."),
    (11, "The Martian", 2015, "Sci-Fi|Adventure|Drama", "Ridley Scott", "Matt Damon|Jessica Chastain|Kristen Wiig|Jeff Daniels", "mars|survival|astronaut|science|rescue", "An astronaut becomes stranded on Mars after his team assume him dead, and must rely on his ingenuity to signal Earth.", 144, 8.0, 19200, "Bring him home."),
    (12, "Eternal Sunshine of the Spotless Mind", 2004, "Sci-Fi|Romance|Drama", "Michel Gondry", "Jim Carrey|Kate Winslet|Kirsten Dunst|Mark Ruffalo", "memory|breakup|mind-bending|love|subconscious", "When their relationship turns sour, a couple undergoes a medical procedure to have each other erased from their memories.", 108, 8.3, 14300, "You can erase someone from your mind. Getting them out of your heart is another story."),

    # Action & Superhero & Crime Thrillers
    (13, "The Dark Knight", 2008, "Action|Crime|Drama", "Christopher Nolan", "Christian Bale|Heath Ledger|Aaron Eckhart|Gary Oldman", "superhero|vigilante|chaos|gotham|joker", "When the menace known as the Joker wreaks havoc and chaos on Gotham, Batman must accept one of the greatest psychological tests.", 152, 9.0, 31500, "Why so serious?"),
    (14, "Mad Max: Fury Road", 2015, "Action|Adventure|Sci-Fi", "George Miller", "Tom Hardy|Charlize Theron|Nicholas Hoult|Hugh Keays-Byrne", "post-apocalyptic|chase|survival|desert|rebellion", "In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search for her homeland with the aid of a drifter.", 120, 8.1, 21800, "What a lovely day."),
    (15, "John Wick", 2014, "Action|Crime|Thriller", "Chad Stahelski", "Keanu Reeves|Michael Nyqvist|Alfie Allen|Willem Dafoe", "assassin|revenge|gun-fu|underworld|hitman", "An ex-hitman comes out of retirement to track down the gangsters that killed his dog and took everything from him.", 101, 7.4, 18500, "Don't set him off."),
    (16, "Top Gun: Maverick", 2022, "Action|Drama", "Joseph Kosinski", "Tom Cruise|Miles Teller|Jennifer Connelly|Jon Hamm", "aviation|military|pilot|redemption|fighter jet", "After thirty years, Maverick is still pushing the envelope as a top naval aviator, training a detachment of graduates for a specialized mission.", 130, 8.2, 11200, "Feel the need... The need for speed."),
    (17, "Gladiator", 2000, "Action|Adventure|Drama", "Ridley Scott", "Russell Crowe|Joaquin Phoenix|Connie Nielsen|Oliver Reed", "rome|revenge|arena|emperor|honor", "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.", 155, 8.5, 17800, "A hero will rise."),
    (18, "Spider-Man: Into the Spider-Verse", 2018, "Animation|Action|Adventure", "Bob Persichetti", "Shameik Moore|Jake Johnson|Hailee Steinfeld|Mahershala Ali", "multiverse|superhero|coming-of-age|comic|brooklyn", "Teen Miles Morales becomes the Spider-Man of his universe and must join with five spider-powered individuals from other dimensions.", 117, 8.4, 15100, "More than one wears the mask."),
    (19, "Spider-Man: Across the Spider-Verse", 2023, "Animation|Action|Adventure", "Joaquim Dos Santos", "Shameik Moore|Hailee Steinfeld|Oscar Isaac|Brian Tyree Henry", "multiverse|superhero|destiny|animation|family", "Miles Morales catapults across the Multiverse, where he encounters a team of Spider-People charged with protecting its very existence.", 140, 8.6, 8600, "It's how you wear the mask that matters."),
    (20, "Avengers: Endgame", 2019, "Action|Adventure|Sci-Fi", "Anthony Russo", "Robert Downey Jr.|Chris Evans|Scarlett Johansson|Mark Ruffalo", "superhero|time travel|teamwork|sacrifice|marvel", "After the devastating events of Infinity War, the Avengers assemble once more to reverse Thanos's actions and restore balance.", 181, 8.4, 24500, "Part of the journey is the end."),
    (21, "The Batman", 2022, "Crime|Mystery|Action", "Matt Reeves", "Robert Pattinson|Zoe Kravitz|Paul Dano|Colin Farrell", "detective|noir|gotham|serial killer|vigilante", "When a sadistic serial killer begins murdering key political figures in Gotham, Batman is forced to investigate the city's hidden corruption.", 176, 7.8, 9700, "Unmask the truth."),
    (22, "Mission: Impossible - Fallout", 2018, "Action|Adventure|Thriller", "Christopher McQuarrie", "Tom Cruise|Henry Cavill|Ving Rhames|Rebecca Ferguson", "espionage|stunts|spy|nuclear|heist", "Ethan Hunt and his IMF team, along with some familiar allies, race against time after a mission gone wrong.", 147, 7.7, 9400, "Some missions are not a choice."),

    # Crime, Mystery & Psychological Thrillers
    (23, "Parasite", 2019, "Thriller|Drama|Comedy", "Bong Joon-ho", "Song Kang-ho|Lee Sun-kyun|Cho Yeo-jeong|Choi Woo-shik", "class divide|satire|con artist|social commentary|twist", "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.", 132, 8.5, 17500, "Act like you own the place."),
    (24, "Se7en", 1995, "Crime|Mystery|Thriller", "David Fincher", "Brad Pitt|Morgan Freeman|Kevin Spacey|Gwyneth Paltrow", "serial killer|detective|noir|seven deadly sins|dark", "Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.", 127, 8.6, 20100, "Seven deadly sins. Seven ways to die."),
    (25, "Zodiac", 2007, "Crime|Drama|Mystery", "David Fincher", "Jake Gyllenhaal|Mark Ruffalo|Robert Downey Jr.|Anthony Edwards", "serial killer|journalism|obsession|investigation|1970s", "Between 1968 and 1983, a San Francisco cartoonist becomes an amateur detective obsessed with tracking down the Zodiac Killer.", 157, 7.7, 10100, "There's more than one way to lose your life to a killer."),
    (26, "Gone Girl", 2014, "Drama|Mystery|Thriller", "David Fincher", "Ben Affleck|Rosamund Pike|Neil Patrick Harris|Tyler Perry", "marriage|manipulation|media|disappearance|twist", "With his wife's disappearance having become the focus of an intense media circus, a man sees the spotlight turned on him.", 149, 8.1, 18100, "You don't know what you've got 'til it's gone."),
    (27, "Shutter Island", 2010, "Mystery|Thriller|Drama", "Martin Scorsese", "Leonardo DiCaprio|Mark Ruffalo|Ben Kingsley|Michelle Williams", "asylum|twist|psychology|detective|trauma", "In 1954, a U.S. Marshal investigates the disappearance of a murderer who escaped from a hospital for the criminally insane.", 138, 8.2, 23200, "Some places never let you go."),
    (28, "Prisoners", 2013, "Crime|Drama|Thriller", "Denis Villeneuve", "Hugh Jackman|Jake Gyllenhaal|Viola Davis|Paul Dano", "kidnapping|detective|morality|rain|desperation", "When Keller Dover's daughter and her friend go missing, he takes matters into his own hands as the police pursue multiple leads.", 153, 8.1, 11400, "Every moment matters."),
    (29, "Knives Out", 2019, "Comedy|Crime|Mystery", "Rian Johnson", "Daniel Craig|Ana de Armas|Chris Evans|Jamie Lee Curtis", "whodunit|detective|mansion|inheritance|twist", "A detective investigates the death of the patriarch of an eccentric, combative family.", 130, 7.9, 11900, "Hell, any of them could have done it."),
    (30, "Glass Onion", 2022, "Comedy|Crime|Mystery", "Rian Johnson", "Daniel Craig|Edward Norton|Janelle Monae|Kate Hudson", "whodunit|island|billionaire|satire|detective", "Famed Southern detective Benoit Blanc travels to Greece for his latest case involving a tech billionaire and his eclectic friends.", 139, 7.1, 6100, "When the party ends, the mystery begins."),
    (31, "The Silence of the Lambs", 1991, "Crime|Drama|Thriller", "Jonathan Demme", "Jodie Foster|Anthony Hopkins|Scott Glenn|Ted Levine", "fbi|serial killer|psychology|profiler|suspense", "A young F.B.I. cadet must receive the help of an incarcerated and manipulative cannibal killer to catch another serial killer.", 118, 8.6, 15600, "To enter the mind of a killer she must challenge the mind of a madman."),
    (32, "Memento", 2000, "Mystery|Thriller", "Christopher Nolan", "Guy Pearce|Carrie-Anne Moss|Joe Pantoliano", "amnesia|nonlinear|revenge|polaroid|mind-bending", "A man with short-term memory loss attempts to track down his wife's murderer using notes and tattoos.", 113, 8.4, 14200, "Some memories are best forgotten."),
    (33, "The Prestige", 2006, "Drama|Mystery|Sci-Fi", "Christopher Nolan", "Christian Bale|Hugh Jackman|Scarlett Johansson|Michael Caine", "magic|rivalry|obsession|twist|victorian", "After a tragic accident, two stage magicians in 1890s London engage in a battle to create the ultimate illusion.", 130, 8.5, 15300, "Are you watching closely?"),
    (34, "The Departed", 2006, "Crime|Drama|Thriller", "Martin Scorsese", "Leonardo DiCaprio|Matt Damon|Jack Nicholson|Mark Wahlberg", "undercover|mafia|boston|betrayal|mole", "An undercover cop and a mole in the police attempt to identify each other while infiltrating an Irish gang in Boston.", 151, 8.5, 14400, "Lies. Betrayal. Sacrifice. How far will you take it?"),
    (35, "Goodfellas", 1990, "Crime|Drama", "Martin Scorsese", "Robert De Niro|Ray Liotta|Joe Pesci|Lorraine Bracco", "mafia|mob|rise and fall|new york|loyalty", "The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen and his mob partners.", 145, 8.7, 12300, "Three decades of life in the mafia."),
    (36, "The Godfather", 1972, "Crime|Drama", "Francis Ford Coppola", "Marlon Brando|Al Pacino|James Caan|Diane Keaton", "mafia|family|power|honor|classic", "The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant youngest son.", 175, 9.2, 19700, "An offer you can't refuse."),
    (37, "Pulp Fiction", 1994, "Crime|Drama", "Quentin Tarantino", "John Travolta|Uma Thurman|Samuel L. Jackson|Bruce Willis", "nonlinear|hitman|dialogue|los angeles|cult", "The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.", 154, 8.9, 26800, "Just because you are a character doesn't mean you have character."),
    (38, "No Country for Old Men", 2007, "Crime|Drama|Thriller", "Joel Coen", "Tommy Lee Jones|Javier Bardem|Josh Brolin|Woody Harrelson", "texas|hitman|money|fate|cat and mouse", "Violence and mayhem ensue after a hunter stumbles upon a drug deal gone wrong and more than two million dollars in cash.", 122, 8.2, 11400, "There are no clean getaways."),

    # Drama & Biopic & Prestige
    (39, "The Shawshank Redemption", 1994, "Drama", "Frank Darabont", "Tim Robbins|Morgan Freeman|Bob Gunton|William Sadler", "prison|hope|friendship|escape|redemption", "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.", 142, 9.3, 26200, "Fear can hold you prisoner. Hope can set you free."),
    (40, "Forrest Gump", 1994, "Drama|Romance|Comedy", "Robert Zemeckis", "Tom Hanks|Robin Wright|Gary Sinise|Sally Field", "history|love|destiny|inspirational|americana", "The history of the United States from the 1950s to the '70s unfolds from the perspective of an Alabama man with an IQ of 75.", 142, 8.8, 26500, "Life is like a box of chocolates."),
    (41, "Fight Club", 1999, "Drama|Thriller", "David Fincher", "Brad Pitt|Edward Norton|Helena Bonham Carter|Jared Leto", "consumerism|alter ego|anarchy|twist|identity", "An insomniac office worker and a devil-may-care soap maker form an underground fight club that evolves into much more.", 139, 8.8, 28100, "Mischief. Mayhem. Soap."),
    (42, "Whiplash", 2014, "Drama|Music", "Damien Chazelle", "Miles Teller|J.K. Simmons|Melissa Benoist|Paul Reiser", "jazz|drummer|perfectionism|mentor|ambition", "A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an abusive instructor.", 106, 8.5, 14500, "The road to greatness can take you to the edge."),
    (43, "Oppenheimer", 2023, "Drama|History|Thriller", "Christopher Nolan", "Cillian Murphy|Emily Blunt|Matt Damon|Robert Downey Jr.", "atomic bomb|physics|biography|politics|wwii", "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb.", 180, 8.3, 9200, "The world forever changes."),
    (44, "The Social Network", 2010, "Drama|Biography", "David Fincher", "Jesse Eisenberg|Andrew Garfield|Justin Timberlake|Armie Hammer", "startup|facebook|ambition|betrayal|tech", "As Harvard student Mark Zuckerberg creates the social networking site that would become known as Facebook, he is sued by the twins who claimed he stole their idea.", 120, 7.8, 11800, "You don't get to 500 million friends without making a few enemies."),
    (45, "Good Will Hunting", 1997, "Drama|Romance", "Gus Van Sant", "Matt Damon|Robin Williams|Ben Affleck|Stellan Skarsgard", "genius|math|therapy|boston|friendship", "Will Hunting, a janitor at M.I.T., has a gift for mathematics, but needs help from a psychologist to find direction in his life.", 126, 8.3, 11700, "Some people can never believe in themselves, until someone believes in them."),
    (46, "Dead Poets Society", 1989, "Drama|Comedy", "Peter Weir", "Robin Williams|Robert Sean Leonard|Ethan Hawke|Josh Charles", "boarding school|poetry|teacher|inspirational|youth", "Maverick teacher John Keating uses poetry to embolden his boarding school students to new heights of self-expression.", 128, 8.1, 10800, "He was their inspiration. He made their lives extraordinary."),
    (47, "The Truman Show", 1998, "Comedy|Drama|Sci-Fi", "Peter Weir", "Jim Carrey|Laura Linney|Noah Emmerich|Ed Harris", "reality tv|illusion|freedom|media|satire", "An insurance salesman discovers his whole life is actually a reality TV show.", 103, 8.2, 17700, "On the air. Unaware."),
    (48, "12 Angry Men", 1957, "Crime|Drama", "Sidney Lumet", "Henry Fonda|Lee J. Cobb|Martin Balsam|Jack Klugman", "jury|courtroom|justice|prejudice|debate", "The jury in a New York City murder trial is frustrated by a single member whose skeptical caution forces them to more carefully consider the evidence.", 96, 9.0, 8200, "Life is in their hands. Death is on their minds."),
    (49, "Schindler's List", 1993, "Drama|History", "Steven Spielberg", "Liam Neeson|Ralph Fiennes|Ben Kingsley|Caroline Goodall", "holocaust|wwii|humanity|survival|history", "In German-occupied Poland during World War II, industrialist Oskar Schindler gradually becomes concerned for his Jewish workforce.", 195, 9.0, 15200, "Whoever saves one life, saves the world entire."),
    (50, "The Green Mile", 1999, "Crime|Drama|Fantasy", "Frank Darabont", "Tom Hanks|Michael Clarke Duncan|David Morse|Bonnie Hunt", "prison|miracle|death row|empathy|supernatural", "A death row guard learns that a gentle giant in his charge possesses a mysterious gift.", 189, 8.6, 16600, "Walk a mile you'll never forget."),

    # Animation & Family
    (51, "Spirited Away", 2001, "Animation|Adventure|Fantasy", "Hayao Miyazaki", "Rumi Hiiragi|Miyu Irino|Mari Natsuki|Takashi Naito", "spirits|anime|coming-of-age|bathhouse|magic", "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits.", 125, 8.6, 15700, "The tunnel led Chihiro to a mysterious town."),
    (52, "Your Name", 2016, "Animation|Romance|Drama", "Makoto Shinkai", "Ryunosuke Kamiki|Mone Kamishiraishi|Ryo Narita|Aoi Yuki", "body swap|anime|comet|fate|time", "Two strangers find themselves linked in a bizarre way. When a connection forms, will distance be the only thing to keep them apart?", 106, 8.4, 10800, "I'm always searching for someone."),
    (53, "WALL-E", 2008, "Animation|Adventure|Sci-Fi", "Andrew Stanton", "Ben Burtt|Elissa Knight|Jeff Garlin|Fred Willard", "robot|space|ecology|love|pixar", "In the distant future, a small waste-collecting robot inadvertently embarks on a space journey that will ultimately decide the fate of mankind.", 98, 8.4, 18100, "After 700 years of doing what he was built for, he'll discover what he was meant for."),
    (54, "Coco", 2017, "Animation|Adventure|Family", "Lee Unkrich", "Anthony Gonzalez|Gael Garcia Bernal|Benjamin Bratt|Alanna Ubach", "music|family|day of the dead|mexico|pixar", "Aspiring musician Miguel enters the Land of the Dead to find his great-great-grandfather, a legendary singer.", 105, 8.4, 18700, "The celebration of a lifetime."),
    (55, "Toy Story", 1995, "Animation|Adventure|Comedy", "John Lasseter", "Tom Hanks|Tim Allen|Don Rickles|Jim Varney", "toys|friendship|pixar|childhood|adventure", "A cowboy doll is profoundly threatened and jealous when a new spaceman action figure supplants him as top toy in a boy's bedroom.", 81, 8.3, 17800, "The adventure takes off when the toys come to life."),
    (56, "Up", 2009, "Animation|Adventure|Comedy", "Pete Docter", "Ed Asner|Jordan Nagai|Christopher Plummer|Bob Peterson", "balloons|adventure|grief|friendship|pixar", "78-year-old Carl Fredricksen travels to Paradise Falls in his house equipped with balloons, inadvertently taking a young stowaway.", 96, 8.3, 19500, "Fly up to Venezuela."),
    (57, "Inside Out", 2015, "Animation|Adventure|Comedy", "Pete Docter", "Amy Poehler|Phyllis Smith|Richard Kind|Bill Hader", "emotions|mind|childhood|pixar|growing up", "After young Riley is uprooted from her Midwest life, her emotions conflict on how best to navigate a new city, house, and school.", 95, 8.1, 20300, "Meet the little voices inside your head."),
    (58, "The Lion King", 1994, "Animation|Adventure|Drama", "Roger Allers", "Matthew Broderick|Jeremy Irons|James Earl Jones|Nathan Lane", "africa|royalty|disney|family|musical", "Lion prince Simba and his father are targeted by his bitter uncle, who wants to ascend the throne himself.", 88, 8.5, 17600, "Life's greatest adventure is finding your place in the Circle of Life."),
    (59, "Ratatouille", 2007, "Animation|Comedy|Family", "Brad Bird", "Patton Oswalt|Ian Holm|Lou Romano|Peter O'Toole", "cooking|paris|rat|passion|pixar", "A rat who can cook makes an unusual alliance with a young kitchen worker at a famous Paris restaurant.", 111, 8.1, 16300, "He's dying to become a chef."),
    (60, "Howl's Moving Castle", 2004, "Animation|Adventure|Fantasy", "Hayao Miyazaki", "Chieko Baisho|Takuya Kimura|Akihiro Miwa|Tatsuya Gashuin", "magic|curse|anime|war|romance", "When an unconfident young woman is cursed with an old body by a spiteful witch, her only chance of breaking the spell lies with a young wizard.", 119, 8.2, 9300, "A heart's a heavy burden."),

    # Comedy, Romance & Feel-Good
    (61, "The Grand Budapest Hotel", 2014, "Comedy|Drama|Adventure", "Wes Anderson", "Ralph Fiennes|Tony Revolori|F. Murray Abraham|Saoirse Ronan", "hotel|whimsical|heist|europe|quirky", "A writer encounters the owner of an aging high-class hotel, who tells him of his early years serving as a lobby boy.", 99, 8.1, 14300, "A perfect holiday without leaving home."),
    (62, "La La Land", 2016, "Drama|Music|Romance", "Damien Chazelle", "Ryan Gosling|Emma Stone|John Legend|Rosemarie DeWitt", "jazz|musical|los angeles|ambition|love", "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations.", 128, 8.0, 16200, "Here's to the fools who dream."),
    (63, "Before Sunrise", 1995, "Drama|Romance", "Richard Linklater", "Ethan Hawke|Julie Delpy", "vienna|conversation|train|love|youth", "A young man and woman meet on a train in Europe, and wind up spending one evening together in Vienna.", 101, 8.1, 4100, "Can the greatest romance of your life last only one night?"),
    (64, "Superbad", 2007, "Comedy", "Greg Mottola", "Jonah Hill|Michael Cera|Christopher Mintz-Plasse|Bill Hader", "high school|party|friendship|teen|coming-of-age", "Two co-dependent high school seniors are forced to deal with separation anxiety after their plan to stage a booze-soaked party goes awry.", 113, 7.6, 7000, "Come and get some."),
    (65, "The Hangover", 2009, "Comedy", "Todd Phillips", "Bradley Cooper|Ed Helms|Zach Galifianakis|Justin Bartha", "las vegas|bachelor party|amnesia|road trip|chaos", "Three buddies wake up from a bachelor party in Las Vegas, with no memory of the previous night and the bachelor missing.", 100, 7.7, 16200, "Some guys just can't handle Vegas."),
    (66, "Palm Springs", 2020, "Comedy|Romance|Sci-Fi", "Max Barbakow", "Andy Samberg|Cristin Milioti|J.K. Simmons|Peter Gallagher", "time loop|wedding|desert|rom-com|existential", "Stuck in a time loop, two wedding guests develop a budding romance while living the same day over and over again.", 90, 7.4, 3100, "Today is tomorrow. Yesterday was tomorrow."),
    (67, "The Intouchables", 2011, "Drama|Comedy|Biography", "Olivier Nakache", "Francois Cluzet|Omar Sy|Anne Le Ny|Audrey Fleurot", "friendship|paris|caregiver|inspirational|true story", "After he becomes a quadriplegic from a paragliding accident, an aristocrat hires a young man from the projects to be his caregiver.", 112, 8.5, 16700, "Sometimes you have to reach into someone else's world to find out what's missing in your own."),
    (68, "Amelie", 2001, "Comedy|Romance", "Jean-Pierre Jeunet", "Audrey Tautou|Mathieu Kassovitz|Rufus|Lorella Cravotta", "paris|whimsical|kindness|quirky|love", "Amelie is an innocent and naive girl in Paris with her own sense of justice who decides to help those around her.", 122, 8.3, 11000, "She'll change your life."),
    (69, "Groundhog Day", 1993, "Comedy|Fantasy|Romance", "Harold Ramis", "Bill Murray|Andie MacDowell|Chris Elliott|Stephen Tobolowsky", "time loop|weatherman|self-improvement|classic|winter", "A narcissistic, self-centered weatherman finds himself in a time loop on Groundhog Day, and the day keeps repeating until he gets it right.", 101, 8.0, 7600, "He's having the worst day of his life... over, and over..."),
    (70, "Little Miss Sunshine", 2006, "Comedy|Drama", "Jonathan Dayton", "Abigail Breslin|Greg Kinnear|Toni Collette|Steve Carell", "road trip|family|pageant|dysfunctional|indie", "A family determined to get their young daughter into the finals of a beauty pageant take a cross-country trip in their VW bus.", 101, 7.8, 6900, "A family on the verge of a breakdown."),

    # Horror & Suspense
    (71, "Get Out", 2017, "Horror|Mystery|Thriller", "Jordan Peele", "Daniel Kaluuya|Allison Williams|Bradley Whitford|Catherine Keener", "satire|racism|hypnosis|suburbs|twist", "A young African-American visits his white girlfriend's parents for the weekend, where his simmering uneasiness turns into a nightmare.", 104, 7.8, 16900, "Just because you're invited, doesn't mean you're welcome."),
    (72, "A Quiet Place", 2018, "Horror|Drama|Sci-Fi", "John Krasinski", "Emily Blunt|John Krasinski|Millicent Simmonds|Noah Jupe", "silence|monsters|family|survival|post-apocalyptic", "A family is forced to live in silence while hiding from creatures that hunt by sound.", 90, 7.5, 13600, "If they hear you, they hunt you."),
    (73, "Hereditary", 2018, "Horror|Drama|Mystery", "Ari Aster", "Toni Collette|Alex Wolff|Milly Shapiro|Gabriel Byrne", "grief|cult|family|supernatural|psychological", "A grieving family is haunted by tragic and disturbing occurrences after the death of their secretive grandmother.", 127, 7.3, 7300, "Every family tree hides a secret."),
    (74, "The Shining", 1980, "Horror|Drama", "Stanley Kubrick", "Jack Nicholson|Shelley Duvall|Danny Lloyd|Scatman Crothers", "hotel|isolation|madness|classic|supernatural", "A family heads to an isolated hotel for the winter where a sinister presence influences the father into violence.", 146, 8.4, 16800, "A masterpiece of modern horror."),
    (75, "Alien", 1979, "Horror|Sci-Fi", "Ridley Scott", "Sigourney Weaver|Tom Skerritt|John Hurt|Ian Holm", "space|xenomorph|survival|nostromo|classic", "The crew of a commercial spacecraft encounters a deadly lifeform after investigating an unknown transmission.", 117, 8.5, 13900, "In space no one can hear you scream."),
    (76, "Nope", 2022, "Horror|Mystery|Sci-Fi", "Jordan Peele", "Daniel Kaluuya|Keke Palmer|Steven Yeun|Brandon Perea", "ufo|ranch|spectacle|california|creature", "The residents of a lonely gulch in inland California bear witness to an uncanny and chilling discovery.", 130, 6.8, 4200, "What's a bad miracle?"),

    # Fantasy & Adventure & Classics
    (77, "The Lord of the Rings: The Fellowship of the Ring", 2001, "Adventure|Fantasy|Action", "Peter Jackson", "Elijah Wood|Ian McKellen|Viggo Mortensen|Orlando Bloom", "middle earth|ring|quest|epic|fantasy", "A meek Hobbit from the Shire and eight companions set out on a journey to destroy the powerful One Ring.", 178, 8.9, 24200, "One ring to rule them all."),
    (78, "The Lord of the Rings: The Return of the King", 2003, "Adventure|Fantasy|Action", "Peter Jackson", "Elijah Wood|Viggo Mortensen|Ian McKellen|Sean Astin", "middle earth|war|epic|friendship|quest", "Gandalf and Aragorn lead the World of Men against Sauron's army to draw his gaze from Frodo and Sam.", 201, 9.0, 23200, "The eye of the enemy is moving."),
    (79, "Harry Potter and the Prisoner of Azkaban", 2004, "Adventure|Family|Fantasy", "Alfonso Cuaron", "Daniel Radcliffe|Emma Watson|Rupert Grint|Gary Oldman", "magic|hogwarts|time travel|friendship|wizard", "Harry Potter, Ron and Hermione return to Hogwarts School of Witchcraft and Wizardry for their third year of study.", 142, 7.9, 20800, "Something wicked this way comes."),
    (80, "Jurassic Park", 1993, "Adventure|Sci-Fi|Thriller", "Steven Spielberg", "Sam Neill|Laura Dern|Jeff Goldblum|Richard Attenborough", "dinosaurs|island|theme park|science|survival", "A pragmatic paleontologist touring an almost complete theme park on an island in Central America is tasked with protecting kids after a power failure.", 127, 8.2, 15700, "An adventure 65 million years in the making."),
    (81, "Pirates of the Caribbean: The Curse of the Black Pearl", 2003, "Adventure|Fantasy|Action", "Gore Verbinski", "Johnny Depp|Geoffrey Rush|Orlando Bloom|Keira Knightley", "pirates|curse|ocean|treasure|swordfight", "Blacksmith Will Turner teams up with eccentric pirate Captain Jack Sparrow to save his love from Jack's former pirate allies.", 143, 8.1, 19900, "Prepare to be blown out of the water."),
    (82, "Indiana Jones: Raiders of the Lost Ark", 1981, "Action|Adventure", "Steven Spielberg", "Harrison Ford|Karen Allen|Paul Freeman|John Rhys-Davies", "archaeology|treasure|nazis|adventure|classic", "In 1936, archaeologist and adventurer Indiana Jones is hired by the U.S. government to find the Ark of the Covenant.", 115, 8.4, 11900, "The return of the great adventure."),
    (83, "Back to the Future", 1985, "Adventure|Comedy|Sci-Fi", "Robert Zemeckis", "Michael J. Fox|Christopher Lloyd|Lea Thompson|Crispin Glover", "time travel|delorean|1950s|classic|teen", "Marty McFly, a 17-year-old high school student, is accidentally sent 30 years into the past in a time-traveling DeLorean.", 116, 8.5, 19100, "He's the only kid ever to get into trouble before he was born."),
    (84, "Pan's Labyrinth", 2006, "Drama|Fantasy|War", "Guillermo del Toro", "Ivana Baquero|Sergi Lopez|Maribel Verdu|Doug Jones", "fairy tale|spain|dark fantasy|labyrinth|fascism", "In the Falangist Spain of 1944, the bookish young stepdaughter of a sadistic army officer escapes into an eerie fantasy world.", 118, 8.2, 10200, "Innocence has a power evil cannot imagine."),

    # Modern Hits & International Cinema
    (85, "3 Idiots", 2009, "Comedy|Drama", "Rajkumar Hirani", "Aamir Khan|R. Madhavan|Sharman Joshi|Kareena Kapoor", "college|engineering|friendship|education|inspirational", "Two friends are searching for their long lost companion. They revisit their college days and recall the memories of their friend.", 170, 8.4, 2400, "All is well."),
    (86, "RRR", 2022, "Action|Drama|History", "S.S. Rajamouli", "N.T. Rama Rao Jr.|Ram Charan|Alia Bhatt|Ajay Devgn", "rebellion|friendship|india|epic|brotherhood", "A fictitious story about two legendary revolutionaries and their journey away from home before they started fighting for their country.", 187, 7.8, 1200, "Rise. Roar. Revolt."),
    (87, "Oldboy", 2003, "Action|Drama|Mystery", "Park Chan-wook", "Choi Min-sik|Yoo Ji-tae|Kang Hye-jung|Kim Byeong-ok", "revenge|twist|corridor|korean|mystery", "After being kidnapped and imprisoned for fifteen years, Oh Dae-Su is released, only to find that he must track down his captor in five days.", 120, 8.3, 8200, "15 years of imprisonment, 5 days of vengeance."),
    (88, "Memories of Murder", 2003, "Crime|Drama|Mystery", "Bong Joon-ho", "Song Kang-ho|Kim Sang-kyung|Kim Roi-ha|Song Jae-ho", "serial killer|detective|korean|rain|investigation", "In a small Korean province in 1986, two detectives struggle with the case of multiple young women being found murdered.", 132, 8.1, 3600, "Based on the true story of Korea's first serial murders."),
    (89, "City of God", 2002, "Crime|Drama", "Fernando Meirelles", "Alexandre Rodrigues|Leandro Firmino|Phellipe Haagensen|Douglas Silva", "brazil|favela|photography|gangs|coming-of-age", "In the slums of Rio, two kids' paths diverge as one struggles to become a photographer and the other a kingpin.", 130, 8.6, 7000, "If you run, the beast catches you; if you stay, the beast eats you."),
    (90, "Amadeus", 1984, "Drama|Music|Biography", "Milos Forman", "F. Murray Abraham|Tom Hulce|Elizabeth Berridge|Roy Dotrice", "mozart|envy|classical music|genius|vienna", "The life, success and troubles of Wolfgang Amadeus Mozart, as told by Antonio Salieri, the contemporaneous composer who was insanely jealous.", 160, 8.4, 4100, "Everything you've heard is true."),
    (91, "Portrait of a Lady on Fire", 2019, "Drama|Romance", "Celine Sciamma", "Noemie Merlant|Adele Haenel|Luana Bajrami|Valeria Golino", "painting|18th century|french|love|memory", "On an isolated island in Brittany at the end of the eighteenth century, a female painter is obliged to paint a wedding portrait of a young woman.", 122, 8.1, 2400, "Do not regret. Remember."),
    (92, "Past Lives", 2023, "Drama|Romance", "Celine Song", "Greta Lee|Teo Yoo|John Magaro", "destiny|childhood|new york|seoul|love", "Nora and Hae Sung, two deeply connected childhood friends, are wrested apart after Nora's family emigrates from South Korea.", 106, 7.8, 1700, "What if this is a past life as well?"),
    (93, "The Holdovers", 2023, "Comedy|Drama", "Alexander Payne", "Paul Giamatti|Da'Vine Joy Randolph|Dominic Sessa", "boarding school|christmas|1970s|mentorship|heartwarming", "A curmudgeonly instructor at a New England prep school remains on campus during Christmas break to babysit a handful of students.", 133, 7.9, 1500, "Discomfort and joy."),
    (94, "Anatomy of a Fall", 2023, "Crime|Drama|Thriller", "Justine Triet", "Sandra Huller|Swann Arlaud|Milo Machado-Graner|Antoine Reinartz", "courtroom|marriage|french|mystery|trial", "A woman is suspected of her husband's murder, and their blind son faces a moral dilemma as the main witness.", 151, 7.7, 1900, "Did she do it?"),
    (95, "Poor Things", 2023, "Sci-Fi|Comedy|Romance", "Yorgos Lanthimos", "Emma Stone|Mark Ruffalo|Willem Dafoe|Ramy Youssef", "victorian|surreal|awakening|science|adventure", "The incredible tale about the fantastical evolution of Bella Baxter, a young woman brought back to life by a brilliant and unorthodox scientist.", 141, 7.8, 3400, "She's like nothing you've ever seen."),
    (96, "Barbie", 2023, "Comedy|Adventure|Fantasy", "Greta Gerwig", "Margot Robbie|Ryan Gosling|America Ferrera|Kate McKinnon", "satire|doll|identity|pink|pop culture", "Barbie and Ken are having the time of their lives in the colorful and seemingly perfect world of Barbie Land, until they get a chance to go to the real world.", 114, 6.8, 8300, "She's everything. He's just Ken."),
]

# Archetype profiles so collaborative filtering discovers genuine genre/director clusters
USER_PROFILES = [
    ("Sci-Fi & Nolan Enthusiast", ["Sci-Fi", "Thriller", "Mystery"], ["Christopher Nolan", "Denis Villeneuve"]),
    ("Prestige Crime & Noir Fan", ["Crime", "Thriller", "Mystery"], ["David Fincher", "Martin Scorsese", "Bong Joon-ho"]),
    ("Animation & Family Lover", ["Animation", "Family", "Adventure", "Fantasy"], ["Hayao Miyazaki", "Pete Docter"]),
    ("Action & Epic Blockbuster Fan", ["Action", "Adventure", "Sci-Fi"], ["Peter Jackson", "Ridley Scott", "George Miller"]),
    ("Indie Drama & Romance Fan", ["Drama", "Romance", "Comedy"], ["Damien Chazelle", "Richard Linklater", "Wes Anderson"]),
    ("Horror & Suspense Buff", ["Horror", "Mystery", "Thriller"], ["Jordan Peele", "Ari Aster", "Stanley Kubrick"]),
    ("International & Classic Cinephile", ["Drama", "Crime", "History", "Music"], ["Park Chan-wook", "Bong Joon-ho", "Sidney Lumet"]),
    ("Comedy & Feel-Good Viewer", ["Comedy", "Romance", "Adventure"], ["Rian Johnson", "Rajkumar Hirani", "Robert Zemeckis"]),
]


def generate_movies_csv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "movie_id", "title", "year", "genres", "director", "cast",
            "keywords", "overview", "runtime", "vote_average", "vote_count", "tagline",
        ])
        for row in MOVIES:
            writer.writerow(row)


def generate_ratings_csv(path: Path, n_users: int = 80, seed: int = 42) -> None:
    rng = random.Random(seed)
    rows: list[tuple[int, int, float]] = []

    for user_id in range(1, n_users + 1):
        _, fav_genres, fav_directors = USER_PROFILES[(user_id - 1) % len(USER_PROFILES)]
        fav_genre_set = set(fav_genres)
        fav_dir_set = set(fav_directors)

        # Each user rates ~35-50 movies biased toward their taste profile
        n_ratings = rng.randint(35, 50)
        scored_candidates: list[tuple[float, tuple]] = []
        for m in MOVIES:
            m_genres = set(m[3].split("|"))
            overlap = len(m_genres & fav_genre_set)
            dir_bonus = 2.0 if m[4] in fav_dir_set else 0.0
            selection_weight = 1.0 + overlap * 2.5 + dir_bonus + rng.random() * 1.5
            scored_candidates.append((selection_weight, m))

        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        chosen = [m for _, m in scored_candidates[:n_ratings]]

        for m in chosen:
            m_genres = set(m[3].split("|"))
            overlap = len(m_genres & fav_genre_set)
            base = 2.6 + (m[9] - 7.0) * 0.35 + overlap * 0.55
            if m[4] in fav_dir_set:
                base += 0.65
            noise = rng.gauss(0.0, 0.45)
            rating = max(1.0, min(5.0, round((base + noise) * 2) / 2))
            rows.append((user_id, m[0], rating))

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "movie_id", "rating"])
        writer.writerows(rows)


if __name__ == "__main__":
    movies_path = DATA_DIR / "movies.csv"
    ratings_path = DATA_DIR / "ratings.csv"
    generate_movies_csv(movies_path)
    generate_ratings_csv(ratings_path)
    print(f"Generated {len(MOVIES)} movies -> {movies_path}")
    print(f"Generated user ratings -> {ratings_path}")
