"""At work: your project, feedback, emails, meetings and a demo."""

WEEK_5 = [
	{
		"title": "Explaining your project",
		"character": "Maya",
		"story": """Today is the project day at your college. Every student has a table and a laptop. [happily] Visitors walk around and look at the projects.
You made a small web page for the library. Students can see which books are free. You worked on it for a month.
At the next table, Sameer is talking to a visitor.
Sameer: [talking fast] It has three tables, and a server, and I used a new framework, and...
The visitor smiles, says thank you, and walks away. [thoughtful] What happened? Sameer talked about the code. He never said what it is for!
Now the visitor comes to your table. He is the head of a small company. He does not write code, but he likes good ideas.
Visitor: [curious] This looks interesting. What is it?
[encouraging] Begin with the problem: students walk to the library, and the book is gone. Then say what your project does. Then say how it helps. You can talk about the code later, if he asks.""",
		"roles": [{"role": "Visitor", "voice": "Man"}, {"role": "Sameer", "voice": "Young man"}],
		"opening": "Why did the visitor walk away from Sameer?",
		"partner": "Visitor",
		"student_role": "a student with a project to show",
		"partner_line": "[curious] Hello! This looks interesting. What did you make?",
		"task": "The visitor is curious and does not know computer words. The student may talk about the library page or a real project of their own. He asks what problem it solves, who uses it, what was difficult, and what they will add next. When they use a computer word, he asks what it means.",
		"easy_phrases": "I made a ...\nIt helps people to ...\nYou can use it to ...",
		"harder_phrases": "The problem was that ...\nThe idea behind it is ...\nThe hardest part was ...",
		"writing_task": "Write about a project or a program you made. Say what problem it solves, who can use it, and what was difficult.",
	},
	{
		"title": "Asking for feedback",
		"character": "Oscar",
		"story": """You are new in a software team. Yesterday you finished your first task. [happily] The page works, and you are proud of it.
This morning there are seven comments on your code. Seven! [worried] You read the first one: "Why did you do it this way?"
Is she angry? Is your work bad?
A colleague sees your face.
Colleague: [laughs] Only seven? On my first task I got thirty! She gives comments because she wants you to learn.
You read the comments again, more slowly. [thoughtful] Three of them are easy. Two are very useful. And two you do not understand at all.
Many new people say nothing now. They change something and hope that it is right. Then there are seven new comments!
It is faster to ask. Fatima, the senior developer, is at her desk, and she has a cup of tea.
Fatima: [warmly] Hi! Did you see my comments?
[encouraging] Thank her. Ask about the part you do not understand. And ask what you can do better next time.""",
		"roles": [{"role": "Fatima", "voice": "Woman"}, {"role": "Colleague", "voice": "Young man"}],
		"opening": "How many comments did you get?",
		"partner": "Fatima",
		"student_role": "a new developer in Fatima's team",
		"partner_line": "[warmly] Hi! Did you see my comments? Is anything not clear?",
		"task": "Fatima is senior, warm and honest. She likes the page, but the names in the code are hard to understand, and one function does too many things. She explains one point at a time and asks them to say it in their own words. She asks how they will change it, and when.",
		"easy_phrases": "Thank you for your help.\nWhat can I do better?\nI will change it.",
		"harder_phrases": "Could you explain what you mean by ...?\nThat makes sense.\nDo you have any other feedback?",
		"writing_task": "Someone gave you good advice about your work. Write a short message to them. Thank them, and say what you will change.",
	},
	{
		"title": "The email nobody answered",
		"character": "Maya",
		"story": """You need one small thing to finish your work. It is the new logo. Nikhil, the designer, has it.
On Monday you wrote him an email. No answer. On Tuesday you waited. No answer. [sighs] Now it is Wednesday, and your page must be ready tomorrow.
You look at your email again. It is very long. First you say hello, then you write about the weekend, then about the page, then about the colours. [thoughtful] The question is in the last line! Maybe he never saw it.
Your team lead has some advice.
Team lead: [kindly] He is not angry with you. He gets a hundred emails a day. Just call him. And next time, put the question first!
So you call. You are not angry, and you do not say "Why did you not answer me?"
Nikhil: [busy] Hello, Nikhil here.
[encouraging] Say who you are. Remind him in a friendly way. Say what you need, and say by when. One clear question gets one clear answer.""",
		"roles": [{"role": "Nikhil", "voice": "Young man"}, {"role": "Team lead", "voice": "Woman"}],
		"opening": "Why did Nikhil maybe not see the question?",
		"partner": "Nikhil",
		"student_role": "a developer who needs the new logo",
		"partner_line": "[busy] Hello, Nikhil here. Who is this?",
		"task": "It is a phone call. Nikhil is friendly but very busy, and he forgot the email. He says sorry and asks what exactly they need, in which size, and by when. First he offers to send it next week. When they say politely that it is for tomorrow, he agrees to send it this evening.",
		"easy_phrases": "Did you get my email?\nI need it by tomorrow.\nCan you send it today?",
		"harder_phrases": "I am just following up on ...\nI know you are busy, but ...\nCould you send it by ...?",
		"writing_task": "Nobody answered your email. Write it again, short and polite. Say what you need, why, and by when. Put the question first.",
	},
	{
		"title": "The team meeting",
		"character": "Oscar",
		"story": """It is Thursday, and your team has a meeting. There is one question today: what do we build next?
There are two ideas. Some people want a dark mode, because it looks nice. Others want to make the app faster, because it is slow on old phones.
Kavita leads the meeting. She writes both ideas on the board.
Kavita: [friendly] We have time for only one of them this month. What do you think?
Vikram: [confidently] Dark mode! All the big apps have it.
Two people nod. [thoughtful] But you do not agree. Last week you read the messages from the users. Nobody asked for a dark mode. Many people said that the app is slow.
You want to say it, but Vikram is so sure, and he has been here for five years. [nervous] Maybe it is better to be quiet?
No! They asked you because they want to know.
Kavita: [warmly] We have not heard from you yet. What is your opinion?
[encouraging] You can disagree and still be kind. Say what is good about his idea. Then say yours, and give a reason.""",
		"roles": [{"role": "Kavita", "voice": "Woman"}, {"role": "Vikram", "voice": "Man"}],
		"opening": "What do the users say about the app?",
		"partner": "Kavita",
		"student_role": "the newest person in the team",
		"partner_line": "[warmly] We have not heard from you yet. Which idea do you like, and why?",
		"task": "Kavita is fair and wants to hear them. She asks for their choice and a reason. Then she says what Vikram would say: a dark mode is quick to build, and all the big apps have it. She asks how they know what the users want, and what they would do first. At the end she thanks them for speaking up. Either choice is fine.",
		"easy_phrases": "I agree with you.\nI don't agree, because ...\nIn my opinion, ...",
		"harder_phrases": "I see your point, but ...\nHave we thought about ...?\nWhat if we ... first?",
		"writing_task": "Should every app have a dark mode? Write your opinion in three sentences. Give one reason, and one reason against it.",
	},
	{
		"title": "The first demo",
		"character": "Maya",
		"story": """Your team made an app for a small hospital. People can use it to book a visit. Today you show it to the customer for the first time.
Your team lead is ill this morning. [surprised] So you will do the demo!
You practise it once. It works. You practise it again. It works again. You drink some water.
The customer joins the video call. His name is Mr Thomas, and he looks at his watch.
Mr Thomas: [friendly] Good morning! I have fifteen minutes. Show me what you have.
You share your screen. You open the first page. [nervous] And then... nothing. The page is white. The internet is slow!
One second. Two seconds. It feels like an hour. [thoughtful] What do you do? Some people say "Sorry, sorry, sorry" ten times. But you can also stay calm, tell him what is happening, and tell him what he will see.
Then the page opens. [relieved]
[encouraging] Say hello, and say who you are. Say what the app does. Show one thing at a time, and ask him what he thinks. You have practised all of this!""",
		"roles": [{"role": "Mr Thomas", "voice": "Man"}],
		"opening": "Why do you do the demo today?",
		"partner": "Mr Thomas",
		"student_role": "a developer who shows the new app",
		"partner_line": "[friendly] Good morning! I can see your screen, but the page is white. Is something wrong?",
		"task": "This is a review of the week. Mr Thomas is friendly and has little time. He asks what is happening with the page, then what the app does, then how a person books a visit. He would like bigger letters for old people, and asks when that can be ready. He never talks about his own health.",
		"easy_phrases": "Let me show you.\nHere you can see ...\nDo you have any questions?",
		"harder_phrases": "Bear with me for a moment.\nAs you can see, ...\nI will get back to you on that.",
		"writing_task": "Write a short email to a customer after a demo. Thank them, say what they asked for, and say when it will be ready.",
	},
]
