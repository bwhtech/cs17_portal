"""The voices and stories that a new site starts with. Desk is where they are changed."""

FIRST_VOICES = [
	{"title": "Young woman", "voice_id": "P7vsEyTOpZ6YUTulin8m", "look": "Cat"},
	{"title": "Young man", "voice_id": "iWNf11sz1GrUE4ppxTOL", "look": "Fox"},
	{"title": "Woman", "voice_id": "MwUMLXurEzSN7bIfIdXF", "look": "Elephant"},
	{"title": "Man", "voice_id": "2iAXJEMO2o0PqUHzvZwQ", "look": "Bear"},
]

FIRST_SCENARIOS = [
	{
		"title": "The lost charger",
		"character": "Oscar",
		"story": """Ravi has an exam at ten o'clock. He opens his bag. [surprised] His laptop charger is not there!
Ravi: [worried] Oh no! My battery is at five percent!
He looks under the bed. He looks on the table. [curious] Then he sees his friend Meera. She has a charger in her hand.
Meera: [cheerful] Hi Ravi! Why are you running?
Ravi smiles, but the charger is not his. [curious] What should he say?""",
		"roles": [{"role": "Ravi", "voice": "Young man"}, {"role": "Meera", "voice": "Young woman"}],
		"opening": "What did Ravi lose?",
		"partner": "Meera",
		"student_role": "Ravi",
		"partner_line": "[cheerful] Hi Ravi! You look worried. What happened?",
		"task": "Meera is kind, but she needs her charger back before lunch. She asks why he needs it and when he will return it. She gives it when he asks politely.",
	},
	{
		"title": "Asking for help",
		"character": "Oscar",
		"story": """You are in the computer lab. You run your program. [disappointed] It does not work, and you do not understand the error.
Your classmate Priya sits next to you. She is good at Python, but she is busy.
Priya: [thinking aloud] Hmm... one more line... no, that is not right.
You want her help. [encouraging] Ask in a nice way, say what the problem is, and thank her.""",
		"roles": [{"role": "Priya", "voice": "Young woman"}],
		"opening": "Why do you need help in this story?",
		"partner": "Priya",
		"student_role": "Priya's classmate",
		"partner_line": "[distracted] Hmm... oh, hi! Sorry, I was typing. What is it?",
		"task": "Priya is busy but kind. She asks what the error says and what they tried. Then she finds a small typing mistake, and they fix it together.",
	},
	{
		"title": "The first stand-up",
		"character": "Maya",
		"story": """It is Anita's first day in a software team. Every morning the team stands in a circle.
Team lead: [friendly] Good morning! What did you do yesterday? What will you do today? Is anything stopping you?
[softly] Anita is nervous.
Anita: [nervous] Yesterday I set up my laptop. Today I will read the code. But... I cannot log in to one tool.
Team lead: [warmly] Great, we can help you with that!
[happily] Anita smiles. It was not so hard.""",
		"roles": [{"role": "Team lead", "voice": "Man"}, {"role": "Anita", "voice": "Young woman"}],
		"opening": "Why was Anita nervous?",
		"partner": "Team lead",
		"student_role": "a new developer in the team",
		"partner_line": "[friendly] Good morning! Now it is your turn. What did you do yesterday?",
		"task": "The team lead asks about yesterday, then today, then what is stopping them, with one short question after each answer. Listen for past and future tense.",
	},
	{
		"title": "The broken app",
		"character": "Maya",
		"story": """A shop owner uses an app to take orders. [concerned] This morning the app does not open.
Shop owner: [frustrated] Come on, open! Why is it not opening?
Ten customers are waiting. The shop owner calls the support team. He is worried, and a little angry.
Shop owner: [worried] Hello, support? I cannot take any orders!
You work in the support team. [calmly] Stay calm, ask good questions, find the problem, and say what you will do next.""",
		"roles": [{"role": "Shop owner", "voice": "Man"}],
		"opening": "What is the shop owner's problem?",
		"partner": "Shop owner",
		"student_role": "a support engineer",
		"partner_line": "[worried] Hello, support? Your app is not opening, and I have customers waiting!",
		"task": "The shop owner is worried and a little angry, and calms down when they are polite. His phone was updated last night, but he says so only when asked what changed. It works again after a restart.",
	},
	{
		"title": "The two job offers",
		"character": "Maya",
		"story": """Imran has two job offers. The first job is in his home town. The pay is low, but he can live with his family. The second job is in Bengaluru. The pay is high, but he does not know anyone there. [tense] He must answer today!
Mother: [lovingly] Stay here, Imran. Home is best.
Friend: [excited] Go! It is a big chance!
Imran: [confused] What should I do?""",
		"roles": [
			{"role": "Imran", "voice": "Young man"},
			{"role": "Mother", "voice": "Woman"},
			{"role": "Friend", "voice": "Young woman"},
		],
		"opening": "What is good about the job at home?",
		"partner": "Imran",
		"student_role": "Imran's friend",
		"partner_line": "[confused] I must answer today, and I cannot decide. Which job should I take?",
		"task": "Imran asks for their choice and one reason. Then he worries about the other side, so that they must explain more. At the end he decides and thanks them.",
	},
]
