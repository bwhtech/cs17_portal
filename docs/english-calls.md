# English calls

Once a day a student reads and hears a short story, then talks about it with an AI
tutor, Maya or Oscar, on a voice call. Afterwards they get the recording, the transcript, up to three
corrections, two new phrases with their Hindi meaning, and homework.

## A call

1. **Warm up.** The student says two sentences after the tutor: one from the last homework, and one
   from five calls ago, about a week, so that it is not forgotten. Those not yet said well come first.
   In the first week both come from the last homework.
2. **Talk** about the story, first one question with the tutor.
3. **The scene.** The student talks to one person from the story, such as the shop owner, and is
   somebody too, such as a support engineer. See below.
4. **End.** 75 seconds before the time is up, the tutor teaches two new phrases, also to a student
   who made no mistake, says what the homework is, and hangs up. The phrases come from the story's own
   list for the student's level. The tutor chooses others when the student knows those already.

The student has no button to end the call, because some hung up when the person in the scene said
goodbye. The tutor ends it, or the time limit does. A student who asks twice to stop gets a short
goodbye. Closing the page still ends the call. Silence does not: the tutor speaks again after
12 seconds.

In every part, after a mistake the tutor says the right sentence and the student repeats it, in
small pieces if it is hard. When the student speaks Hindi, the tutor builds the English sentence
with them piece by piece, with the meaning of each piece, and explains for as long as they ask.

The call fills the screen. The waves move with both voices, and the tutor's last sentence stays in
large letters so that the student can repeat it. A label says whose turn it is, and when to repeat:
"Your turn. Repeat it." The story is shown and can be hidden. The transcript is hidden and can be
shown. On a phone only one of them is open at a time.

While the call connects, the student can cancel it. A cancelled call still counts as one of the
day's tries. When the lesson is over, the page says at once that the student finished their call for
today. The review follows when it is ready.

The tutor gets the student's words as text and cannot judge their pronunciation.

## The scene

The tutor says who comes next. Then nobody talks for about three seconds, the microphone is off,
and the page says "Now you are talking to Shop owner. You are: a support engineer". After that the
person from the story is on the screen, with a drawing, a colour and a voice of their own. When the
student needs help, the tutor comes back for a moment, next to that person. At the end the page
says "You are back with Maya".

The tutor and the person are one AI with two voices. It opens and closes the scene with the tools
`open_scene` and `close_scene`, which run in the browser, and puts the person's words between
`<Partner>` marks. The student sees neither these marks nor those for the tone.

## Maya and Oscar

Maya is a parakeet with a woman's voice, and Oscar is an owl with a man's voice. They teach in
the same way. Each story has a **Character**, so the whole group meets the same one that day.
That character tells the story, takes the call and says the homework sentences. A call keeps
its character when the story later gets another one.

Their voices are in **CS17 English Settings**. When a voice or a story's character changes, the
stories concerned are read out again.

A new character needs an entry in `CHARACTERS` in `english_tutor.py` and in `characters.ts`, a
drawing, a voice field in the settings, and the option in the two **Character** fields.

## The voices of the people

**CS17 English Voice** is the collection: a name, an ElevenLabs voice and a look (cat, fox, elephant
or bear). Four come with the app. To add one, add the voice to your voices in ElevenLabs, then make
a record with its voice ID. When the voice ID changes, the stories that use it are read out again.

A new look needs a drawing, an entry in `FRIENDS` in `characters.ts` and the option in **Look**.

## Homework

The page shows one step at a time: first the corrected sentences and the new phrases to hear
and say, each with its Hindi meaning word by word, then a few sentences to write. A spoken
sentence is done when most of its words were heard, or after three tries. Every try is kept.
ElevenLabs writes down what the student said, and the portal compares the words with the sentence.
Capitals, commas and spaces do not matter: "log into" is "log in to". When the words do not match and
at most three are missing, the model gives a second opinion, because speech recognition mishears names
and writes "2" for "two". A word that was left out or changed is still a miss. If the model does not
answer within 8 seconds, the comparison stands.
Written answers are corrected by the model. An answer that changes after that must be checked again
before the student can finish. Faculty see the answers in the call.

## Set up

In Desk, open **CS17 English Settings** and fill in:

- the ElevenLabs and OpenRouter API keys. Saving creates one agent in ElevenLabs and keeps
  it up to date. Do not edit that agent in ElevenLabs; the next save overwrites it.
- the safety email. Calls stay closed until there is one.
- the minutes in a call, 6 unless you change it.

Faculty set the opening and closing time of the calls in the portal, in **Settings → English
calls**. It applies to every student.

Saving the settings also reads out the stories that have no audio yet, one after another. A story
that fails is in the Error Log, and the next save tries it again.

Check the credit in ElevenLabs first. On its pay-as-you-go plan in December 2026, all 30 stories
took about 6,700 credits, once, and a call about 220 credits a minute. Ten students who each call for
6 minutes use about 13,000 a day. When the credit runs out, no call can start.

The number of calls at the same moment depends on the ElevenLabs plan: Starter allows 6 and
Creator 10. More callers than that wait in a queue.

## Scenarios

**CS17 English Scenario** holds the stories. The app comes with 30, for six weeks of five calls. The
first four weeks follow the college's workbook, English for Life, in new words and easiest first. The
last two weeks are about work. Every fifth story is a review.

The whole group gets the same story each day: first the new ones in the order of their **Lesson**
number, then the enabled one that was used longest ago. A day without calls moves nothing, and a student
who misses a day misses that story. The story is read out once, when it is saved, and that audio is
played to everyone. To change the order, change the numbers.

- **Phrases** are what the tutor teaches at the end, one list for Pre-A1 and A1 and one for A2 and B1.
- **Writing task** is what everybody writes after that story, such as a leave request. Without it, each
  student gets a task about their own call.
- To let a person speak in the story, start a line with their name: `Shop owner: My app is not
  opening!` Add each person to **People in the story**, with a voice.
- Words in square brackets are the tone: `[worried] Hello, support?` They are not shown or read out.
- **Scene** says whom the student talks to, who the student is, and the person's first words.
  Without it, the student only talks with the tutor.
- A story is up to 200 easy words. A line with a colon near its start is taken for a person who speaks.
- Give the tutor and that person voices that are easy to tell apart, such as a woman's and a man's.

## Levels

Faculty set a student's level (Pre-A1 to B1) on the student's page. It sets how fast the tutor
talks, how long the turns are and how much the tutor leads. After a call the page suggests a level;
it never changes by itself.

## What is kept

The transcript, the recording and the homework answers stay in the portal until someone
deletes the call. ElevenLabs deletes its copy of a call after 30 days. A student sees their own calls,
and faculty see those of their cohort. Guardians do not see them.

If a student says something that suggests they are in danger, the tutor stops the lesson and gives
the helpline numbers. The call is marked for faculty, and the safety email gets a message
that does not say what was said. This runs after the call and an AI decides it, so it can miss
things.

## How a call runs

`english_call.start_call` checks the hour and the day's tries, gets a one-use token from
ElevenLabs and gives the browser the student's level, story and memory of the last three
calls. The browser then talks to ElevenLabs directly, and ElevenLabs asks the model on
OpenRouter. When the call ends, `english_review.save_call` fetches the record and
`english_review.review_call` writes the review and the homework. A job every five minutes picks up calls whose
browser was closed.

The voice in a call is Eleven v4 Turbo, and the story is read with Eleven v4, because both can act: they
follow the tone marks. They have no speed setting, so slow speech is asked for in words. The
homework sentences use Flash v2.5, which can be slowed down. The agent's language is Hindi. It
understands and speaks both Hindi and English. If the model on OpenRouter fails in a call, a model
hosted by ElevenLabs takes over, so that the call does not drop.

The transcript comes from speech recognition, which can mishear a word or hide a mistake. The
recording is what counts.
