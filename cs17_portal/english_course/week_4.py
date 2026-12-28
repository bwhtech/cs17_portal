"""Work: complaints, customers, choices and interviews."""

WEEK_4 = [
	{
		"title": "The phone that stopped working",
		"character": "Oscar",
		"story": """Two weeks ago you bought a new phone online. You saved money for six months. [happily] It was beautiful!
[disappointed] This morning the screen is black. You charged it all night. You pressed every button. You even asked your uncle, and he knows everything about phones. Nothing!
You are angry. You call customer support, and you hear music for ten minutes. Now you are more angry.
Support agent: [politely] Hello, customer support. Thank you for waiting. How can I help you today?
[thoughtful] Stop for a moment. The person on the phone did not break it. She has had forty calls today, and many people shouted at her. If you shout too, she will not want to help you.
[calmly] Take a breath. Say what you bought, when you bought it, and what is wrong. Say what you have already tried.
Maybe her first answer is not good enough. Then you do not shout. You say "I understand, but..." and you ask again.
[encouraging] What do you want: a repair, or a new phone? Be polite, and be clear.""",
		"roles": [{"role": "Support agent", "voice": "Young woman"}],
		"opening": "What is wrong with the new phone?",
		"partner": "Support agent",
		"student_role": "a customer with a broken phone",
		"partner_line": "[politely] Hello, customer support. How can I help you today?",
		"task": "The support agent is polite. She asks what is wrong, when they bought it, and what they tried. First she offers only a repair, which takes two weeks. When they politely say that the phone is new and ask again, she agrees to send a new one. She never asks for a number, an address or a payment.",
		"easy_phrases": "It stopped working.\nI bought it two weeks ago.\nI want a new one, please.",
		"harder_phrases": "I am calling about a problem with ...\nI have already tried ...\nI would prefer a replacement.",
		"writing_task": "You bought something, and it does not work. Write a polite message to the shop. Say what you bought, what is wrong, and what you want.",
	},
	{
		"title": "The broken app",
		"character": "Maya",
		"story": """A shop owner uses an app to take orders. He has used it every day for a year. [concerned] This morning the app does not open.
Shop owner: [frustrated] Come on, open! Why is it not opening?
He tries again and again. Ten customers are waiting. One of them looks at her watch and leaves.
The shop owner calls the support team. He is worried, and a little angry.
Shop owner: [worried] Hello, support? I cannot take any orders! I am losing money!
You work in the support team, and this is your call. [thoughtful] He does not know what is wrong. He only knows that it is not working. You cannot see his phone, so your questions are your eyes.
When did it stop? What does he see on the screen? Did anything change since yesterday?
A new support engineer often says "It works for me." [laughs] That never helps!
[calmly] Stay calm, and show that you understand. Ask good questions, one at a time. Find the problem, and say what you will do next.""",
		"roles": [{"role": "Shop owner", "voice": "Man"}],
		"opening": "What is the shop owner's problem?",
		"partner": "Shop owner",
		"student_role": "a support engineer",
		"partner_line": "[worried] Hello, support? Your app is not opening, and I have customers waiting!",
		"task": "The shop owner is worried and a little angry, and calms down when they are polite. His phone was updated last night, but he says so only when asked what changed. It works again after a restart.",
		"easy_phrases": "I will help you.\nWhat happened?\nPlease try again.",
		"harder_phrases": "I understand the problem.\nWhen did it start?\nCould you try restarting it?",
		"writing_task": "You fixed a customer's problem. Write a short message to them. Say what was wrong, what you did, and what to do if it happens again.",
	},
	{
		"title": "The two job offers",
		"character": "Maya",
		"story": """Imran has two job offers. [happily] Yesterday he had none!
The first job is in his home town. The pay is low, but he can live with his family, and the people in the office are kind. The second job is in Bengaluru. The pay is high, and he can learn a lot. But he does not know anyone there, and a room in the city costs a lot of money.
[tense] He must answer today!
At breakfast everybody has an opinion.
Mother: [lovingly] Stay here, Imran. Home is best. Who will cook for you there?
Friend: [excited] Go! It is a big chance! You can come home later!
Imran makes a list with two sides. The list does not help. Both sides are long.
Imran: [confused] When my mother speaks, I want to stay. When my friend speaks, I want to go. What should I do?
Now he calls you, because you always think before you speak.
[encouraging] There is no wrong answer here. Choose one job for him, and give a good reason. Then listen to his worries, and answer them.""",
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
		"easy_phrases": "I think you should ...\nIt is better because ...\nYou are right.",
		"harder_phrases": "If I were you, I would ...\nOn the other hand, ...\nIt depends on ...",
		"writing_task": "Which job would you take: the one at home, or the one in the big city? Write your choice and two reasons.",
	},
	{
		"title": "The interview: about yourself",
		"character": "Oscar",
		"story": """Today is your first job interview. [nervous] Your hands are cold. You are twenty minutes early, so you sit in a chair and wait.
Another student sits next to you. He is reading from a paper, very fast.
Student: [whispering] My name is... I was born in... my school was... my father is...
[thoughtful] He is learning his whole life by heart. But what does the interviewer really want to know?
The door opens. The interviewer has your papers in her hand.
Interviewer: [warmly] Good morning! Please come in and sit down. Tell me about yourself.
Almost every interview starts this way. She does not want your whole life. She wants three things: what you study, what you can do, and one thing you made.
It does not need to be a big thing. A small game, a web page, a program for your class: all of them are good. She only wants to hear you talk about it.
[encouraging] Sit up straight, and smile. Speak slowly. Short sentences are fine. You know yourself better than anyone!""",
		"roles": [
			{"role": "Interviewer", "voice": "Woman"},
			{"role": "Student", "voice": "Young man"},
		],
		"opening": "Which three things does the interviewer want to hear?",
		"partner": "Interviewer",
		"student_role": "yourself, in a job interview",
		"partner_line": "[warmly] Good morning! Thank you for coming. Please, tell me about yourself.",
		"task": "The interviewer is warm and professional. The student speaks as themselves. She asks what they study, what they can do well, and about one thing they made or a hobby, with one short question about it. A college exercise is a good answer. She does not ask about family, age or money.",
		"easy_phrases": "I study computer science.\nI am good at ...\nI made a ...",
		"harder_phrases": "I am currently studying ...\nI have experience with ...\nOne project I am proud of is ...",
		"writing_task": "Tell me about yourself. Write three sentences for an interview: what you study, what you can do, and one thing you made.",
	},
	{
		"title": "The interview: your strengths",
		"character": "Maya",
		"story": """[happily] Good news! You passed the first interview. Today you meet the manager.
Manager: [friendly] Welcome back! I have only a few questions. What is your biggest strength?
Many people say "I am hardworking" and stop. [thoughtful] But everybody says that! The manager heard it five times this morning.
A good answer has two parts. First comes one strength. Then comes one small story that shows it.
Here is Neha. She came before you.
Neha: [calmly] I am patient. Last month my program had an error, and I looked for it for two days. In the end I found it. It was one small letter!
The manager smiled, and he wrote something down. He will remember Neha.
What about you? Maybe you help your friends when they do not understand. Maybe you learn fast. Maybe you never give up. Each of these is a strength, when you have a story for it.
[encouraging] This month you met friends, asked the way, said sorry, and helped a customer. You can do this too! What is your strength? And what is your story?""",
		"roles": [
			{"role": "Manager", "voice": "Man"},
			{"role": "Neha", "voice": "Young woman"},
		],
		"opening": "What are the two parts of a good answer?",
		"partner": "Manager",
		"student_role": "yourself, in the second interview",
		"partner_line": "[friendly] Welcome back! Let us begin. What is your biggest strength?",
		"task": "This is a review of the month. The manager is friendly. The student speaks as themselves. He asks for one strength, then for a time when it helped them, then what they want to learn next. At the end he asks if they have a question for him. He does not ask about family, age or money.",
		"easy_phrases": "I am good at helping people.\nI want to learn ...\nThank you for your time.",
		"harder_phrases": "My biggest strength is ...\nFor example, last month I ...\nI would love to learn more about ...",
		"writing_task": "Write about your biggest strength. Say what it is, and tell one small story that shows it.",
	},
]
