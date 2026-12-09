"""Categories, offline fallback questions and demo leaderboard players."""
CATS = {
 "general":    dict(name="General Knowledge", tid=9,  icon="🧠", color="#7c3aed", count="200+"),
 "science":    dict(name="Science",           tid=17, icon="🔬", color="#06b6d4", count="200+"),
 "technology": dict(name="Technology",        tid=30, icon="📱", color="#3b82f6", count="25+"),
 "history":    dict(name="History",           tid=23, icon="🏛️", color="#f59e0b", count="200+"),
 "geography":  dict(name="Geography",         tid=22, icon="🌍", color="#10b981", count="200+"),
 "sports":     dict(name="Sports",            tid=21, icon="⚽", color="#f97316", count="100+"),
 "movies":     dict(name="Movies",            tid=11, icon="🎬", color="#ec4899", count="200+"),
 "mathematics":dict(name="Mathematics",       tid=19, icon="➗", color="#8b5cf6", count="50+"),
 "computer":   dict(name="Computer Science",  tid=18, icon="💻", color="#6366f1", count="100+"),
 "literature": dict(name="Literature",        tid=10, icon="📚", color="#f43f5e", count="100+"),
}
# (question, correct answer, [3 wrong answers], explanation)
FALLBACK = {
 "general": [
  ("How many continents are there on Earth?", "7", ["5", "6", "8"], "By the usual convention Earth has seven continents."),
  ("Which is the largest ocean?", "Pacific Ocean", ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean"], "The Pacific covers about a third of Earth's surface."),
  ("Which gas do plants absorb from the air for photosynthesis?", "Carbon dioxide", ["Oxygen", "Nitrogen", "Helium"], "Plants turn carbon dioxide and water into sugar and oxygen."),
 ],
 "science": [
  ("Which planet is known as the Red Planet?", "Mars", ["Venus", "Jupiter", "Mercury"], "Iron oxide (rust) on its surface gives Mars its red colour."),
  ("What is the chemical symbol for gold?", "Au", ["Ag", "Gd", "Go"], "Au comes from the Latin word 'aurum'."),
  ("Which part of the cell is called its powerhouse?", "Mitochondria", ["Nucleus", "Ribosome", "Golgi apparatus"], "Mitochondria produce most of the cell's ATP energy."),
 ],
 "technology": [
  ("What does USB stand for?", "Universal Serial Bus", ["Universal Service Board", "United Serial Bus", "Unified System Bridge"], "USB is a standard for connecting devices to computers."),
  ("Who co-founded Apple with Steve Jobs?", "Steve Wozniak", ["Bill Gates", "Larry Page", "Elon Musk"], "Steve Wozniak designed the Apple I and II."),
  ("What does GPS stand for?", "Global Positioning System", ["General Positioning System", "Global Pointing Service", "Geographic Position Signal"], "GPS uses satellites to work out your location."),
 ],
 "history": [
  ("In which year did World War II end?", "1945", ["1939", "1942", "1950"], "WWII ended in 1945 with the surrender of Germany and Japan."),
  ("Who was the first President of the United States?", "George Washington", ["Thomas Jefferson", "Abraham Lincoln", "John Adams"], "Washington served from 1789 to 1797."),
  ("Which ancient civilization built the pyramids of Giza?", "Ancient Egyptians", ["Romans", "Mayans", "Greeks"], "The Great Pyramid was built for Pharaoh Khufu around 2560 BC."),
 ],
 "geography": [
  ("What is the capital city of Australia?", "Canberra", ["Sydney", "Melbourne", "Perth"], "Sydney is the largest city, but Canberra is the capital."),
  ("Which is the largest country in the world by area?", "Russia", ["Canada", "China", "United States"], "Russia covers more than 17 million square kilometres."),
  ("Mount Everest lies in which mountain range?", "Himalayas", ["Andes", "Alps", "Rockies"], "Everest sits on the Nepal-Tibet border in the Himalayas."),
 ],
 "sports": [
  ("How many players does each soccer team have on the pitch?", "11", ["9", "10", "12"], "Each side fields eleven players, including the goalkeeper."),
  ("Which country hosted the 2016 Summer Olympics?", "Brazil", ["China", "United Kingdom", "Japan"], "The 2016 Games were held in Rio de Janeiro."),
  ("In tennis, what does the score 'love' mean?", "Zero", ["One", "Fifteen", "Ten"], "'Love' is the tennis term for a score of zero."),
 ],
 "movies": [
  ("Who directed the 1993 film 'Jurassic Park'?", "Steven Spielberg", ["James Cameron", "George Lucas", "Ridley Scott"], "Spielberg directed it, based on Michael Crichton's novel."),
  ("Which film features the line 'I'll be back'?", "The Terminator", ["Predator", "RoboCop", "Die Hard"], "Arnold Schwarzenegger says it in The Terminator (1984)."),
  ("In 'The Lion King', what is Simba's father called?", "Mufasa", ["Scar", "Rafiki", "Zazu"], "Mufasa is the king and Simba's father; Scar is his brother."),
 ],
 "mathematics": [
  ("What is 12 × 12?", "144", ["124", "134", "148"], "12 × 12 = 144."),
  ("What is the square root of 81?", "9", ["7", "8", "11"], "9 × 9 = 81."),
  ("What do the angles of a triangle add up to?", "180°", ["90°", "270°", "360°"], "The interior angles of any triangle sum to 180 degrees."),
 ],
 "computer": [
  ("What does CPU stand for?", "Central Processing Unit", ["Central Program Utility", "Computer Personal Unit", "Core Processing Utility"], "The CPU executes the instructions of a program."),
  ("Which data structure works on a first-in, first-out basis?", "Queue", ["Stack", "Tree", "Heap"], "A queue removes the oldest item first, like a line of people."),
  ("Which language is mainly used to style web pages?", "CSS", ["HTML", "SQL", "Python"], "CSS controls colours, layout and fonts; HTML provides structure."),
 ],
 "literature": [
  ("Who wrote 'Romeo and Juliet'?", "William Shakespeare", ["Charles Dickens", "Jane Austen", "Mark Twain"], "Shakespeare wrote the play in the 1590s."),
  ("Who wrote the novel '1984'?", "George Orwell", ["Aldous Huxley", "Ray Bradbury", "H. G. Wells"], "Orwell published 1984 in 1949."),
  ("In which book series would you find the school Hogwarts?", "Harry Potter", ["Percy Jackson", "The Hunger Games", "Narnia"], "Hogwarts is the wizarding school in J.K. Rowling's series."),
 ],
}
# Demo players so the leaderboard is never empty: (name, category, difficulty, score, accuracy, seconds)
SEED = [("Nova", "science", "hard", 1000, 100, 96), ("Pixel", "computer", "medium", 900, 90, 120),
        ("Orbit", "geography", "easy", 900, 90, 88), ("Zephyr", "movies", "medium", 800, 80, 140),
        ("Lumen", "history", "hard", 700, 70, 170), ("Quasar", "sports", "easy", 600, 60, 130)]
