"""Meeting people, buying food, asking again, and where things are."""

WEEK_1 = [
	{
		"title": "Meeting a new friend",
		"character": "Maya",
		"story": """It is the first day of college. You are early. You sit on a bench and wait for the class. You do not know anyone.
[curious] A student sits down next to you. He has a big blue bag, and he looks a little nervous too.
Arjun: [friendly] Hello! Is this the computer science class?
[warmly] You smile. Yes, it is!
Arjun: [relieved] Oh, good! I went to three wrong rooms. I am Arjun. I am from Pune.
He opens his bag and takes out some biscuits.
Arjun: [happily] My mother made them. Please, take one! I like cricket, and I love old films.
The biscuit is very good. You are not so nervous now.
[encouraging] Now it is your turn. Say your name, say where you are from, and say what you like.""",
		"roles": [{"role": "Arjun", "voice": "Young man"}],
		"opening": "Where is Arjun from?",
		"partner": "Arjun",
		"student_role": "a new student in Arjun's class",
		"partner_line": "[friendly] Hi! I am Arjun. What is your name?",
		"task": "Arjun is friendly and a little nervous. He asks their name, then which city or village they are from, then what they like to do. After each answer he says one short thing about himself. He likes cricket and old films.",
		"easy_phrases": "Nice to meet you.\nI am from ...\nI like ...",
		"harder_phrases": "I grew up in ...\nIn my free time, I ...\nIt was great talking to you.",
		"writing_task": "Introduce yourself to a new friend. Write your name, where you are from, and two things you like.",
	},
	{
		"title": "At the college canteen",
		"character": "Oscar",
		"story": """It is one o'clock, and you are very hungry. [happily] The canteen smells wonderful!
There is a long line. You wait for ten minutes. At last it is your turn.
Canteen owner: [busy] Next, please! What would you like?
You look at the board. A samosa is 15 rupees. A plate of rice is 50 rupees. Tea is 10 rupees.
[thoughtful] You have only 70 rupees today.
Canteen owner: [kindly] Is it your first time here? Take your time. The rice is fresh, and the tea is hot.
The boy behind you is hungry too. He looks at the clock.
Canteen owner: [laughs] He can wait. Good food needs time!
[encouraging] So, what will you eat, and what will you drink? Ask in a polite way, and ask for the price. Do you have enough money?""",
		"roles": [{"role": "Canteen owner", "voice": "Woman"}],
		"opening": "How much is a plate of rice?",
		"partner": "Canteen owner",
		"student_role": "a hungry student",
		"partner_line": "[cheerful] Yes, what would you like today?",
		"task": "The canteen owner is busy but kind. She asks what they want, then how many, then if they want something to drink. The samosas are finished, so she offers something else. At the end she says the total price.",
		"easy_phrases": "Can I have ..., please?\nHow much is it?\nThat is all, thank you.",
		"harder_phrases": "I would like ..., please.\nWhat do you have today?\nCould I get that to take away?",
		"writing_task": "You are at the canteen. Write what you ask for, how you ask for the price, and how you say thank you.",
	},
	{
		"title": "Sorry, I didn't catch that!",
		"character": "Maya",
		"story": """It is evening, and your phone rings. It is Dev, from your class. He is at a busy bus stop.
Dev: [talking fast] Hi! Tomorrow the lab is in a new room, and we start early!
[confused] There is a lot of noise. You hear "lab", and you hear "early". But which room? What time?
Last month the same thing happened to Dev. He did not understand, but he said "Yes, yes, okay!" The next day he went to the wrong room. [laughs] He sat in a history class for one hour!
Dev: [embarrassed] I was too shy to ask.
[encouraging] You can do better. It is fine to ask again! Say: "Sorry, could you repeat that?" Or say: "Please speak slowly." Good speakers do it every day.
Now Dev is waiting. Find out the room and the time.""",
		"roles": [{"role": "Dev", "voice": "Young man"}],
		"opening": "Why is it hard to hear Dev?",
		"partner": "Dev",
		"student_role": "Dev's classmate",
		"partner_line": "[talking fast] Hi, it is Dev! Tomorrow the lab is in room twelve, at half past nine, okay?",
		"task": "Dev is friendly and in a hurry. He says each thing quickly, in one short sentence: the lab is in room twelve, it starts at half past nine, and they must bring their notebook. When they ask him to repeat or to slow down, he does it gladly. Before he goes, he asks them to tell him the room and the time.",
		"easy_phrases": "Can you repeat that, please?\nPlease speak slowly.\nI don't understand.",
		"harder_phrases": "Sorry, I didn't catch that.\nWhat does ... mean?\nJust to check, you said ...",
		"writing_task": "Your friend talks too fast on the phone. Write two polite questions you can ask, and one sentence to say thank you.",
	},
	{
		"title": "The lost charger",
		"character": "Oscar",
		"story": """Ravi has an exam at ten o'clock. It is on his laptop. He opens his bag. [surprised] His charger is not there!
Ravi: [worried] Oh no! My battery is at five percent!
He looks under the bed. There is only an old shoe. He looks on the table. There are books, and a cup of cold tea. He looks behind the door. Nothing!
Ravi: [thinking aloud] It was in my bag last night. Where is it now?
He runs out of his room. [curious] Then he sees his friend Meera. She has a charger in her hand.
Meera: [cheerful] Hi Ravi! Why are you running?
Ravi looks at the charger. [disappointed] It is not his. His charger is black, and this one is white. But it is the same kind!
Meera needs it too, before lunch. [curious] What should Ravi say?""",
		"roles": [{"role": "Ravi", "voice": "Young man"}, {"role": "Meera", "voice": "Young woman"}],
		"opening": "Where did Ravi look for his charger?",
		"partner": "Meera",
		"student_role": "Ravi",
		"partner_line": "[cheerful] Hi Ravi! You look worried. What happened?",
		"task": "Meera is kind, but she needs her charger back before lunch. She asks what happened, where he looked, why he needs it now, and when he will return it. She gives it when he asks politely. Listen for in, on and under.",
		"easy_phrases": "I can't find my ...\nIt is under the ...\nCan I use your ...?",
		"harder_phrases": "Could I borrow your ...?\nI have looked everywhere.\nI will give it back by ...",
		"writing_task": "Where are the things in your room? Write three sentences with in, on, under or next to.",
	},
	{
		"title": "The first day in the hostel",
		"character": "Maya",
		"story": """You arrive at the hostel with two heavy bags. [tired] It was a long journey, and you want to sit down.
The warden is at the door. He has a big list in his hand.
Warden: [friendly] Welcome! You must be the new student. Your room is upstairs, next to the stairs.
You carry your bags up. The room is small and clean. There is a bed under the window, and a table in the corner. [happily] You can see the garden from here!
But the hostel is big. [thoughtful] Where is the dining hall? Where can you get water? What time is dinner?
You go down again. The warden is still there.
Warden: [kindly] You can ask me anything. Every new student has a hundred questions!
[encouraging] Tell him who you are. Then ask your questions. And if he speaks too fast, you know what to say!""",
		"roles": [{"role": "Warden", "voice": "Man"}],
		"opening": "Where is your room?",
		"partner": "Warden",
		"student_role": "a new student in the hostel",
		"partner_line": "[friendly] Welcome to the hostel! What is your name, and where do you come from?",
		"task": "This is a review of the week. The warden asks their name, home town and course. Then he waits for their questions. The dining hall is behind the garden, the water is next to the stairs, and dinner is at eight. He says one answer very fast, so that they must ask him to repeat it.",
		"easy_phrases": "Where is the ...?\nWhat time is ...?\nIt is next to the ...",
		"harder_phrases": "Could you show me where ... is?\nIs there a ... near here?\nLet me know if ...",
		"writing_task": "Write a short message to your family about your first day in a new place. Say where you are, who you met, and one thing you like.",
	},
]
