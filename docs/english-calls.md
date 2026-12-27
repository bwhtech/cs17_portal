# English calls

Once a day a student reads and hears a short story, then talks about it with an AI
tutor, Maya or Mohsin, on a voice call. Afterwards they get the recording, the transcript, up to three
corrections, two new phrases with their Hindi meaning, and homework.

## A call

1. **Warm up.** The student says two sentences after the tutor. They come from the last homework,
   those not yet said well first.
2. **Talk** about the story. After a mistake the tutor says the right sentence and the student
   repeats it, in small pieces if it is hard. When the student speaks Hindi, the tutor builds the
   English sentence with them piece by piece, with the meaning of each piece, and explains
   for as long as they ask.
3. **End.** 75 seconds before the time is up, the tutor teaches two new phrases, also to a student
   who made no mistake, and says what the homework is.

The call fills the screen. The waves move with both voices,
and the tutor's last sentence stays in large letters so that the student can repeat it. The story is
shown and can be hidden. The transcript is hidden and can be shown.

The tutor gets the student's words as text and cannot judge their pronunciation.

## Maya and Mohsin

Maya is a parakeet with a woman's voice, and Mohsin is an owl with a man's voice. They teach in
the same way. Each story has a **Character**, so the whole group meets the same one that day.
That character reads the story, takes the call and says the homework sentences. A call keeps
its character when the story later gets another one.

Their voices are in **CS17 English Settings**. When a voice or a story's character changes, the
stories concerned are read out again.

A new character needs an entry in `CHARACTERS` in `english_tutor.py` and in `characters.ts`, a
drawing, a voice field in the settings, and the option in the two **Character** fields.

## Homework

The page shows one step at a time: first the corrected sentences and the new phrases to hear
and say, each with its Hindi meaning word by word, then a few sentences to write. A spoken
sentence is done when most of its words were heard, or after three tries. Every try is kept.
Written answers are corrected by the model. Faculty see the answers in the call.

## Set up

In Desk, open **CS17 English Settings** and fill in:

- the ElevenLabs and OpenRouter API keys. Saving creates one agent in ElevenLabs and keeps
  it up to date. Do not edit that agent in ElevenLabs; the next save overwrites it.
- the safety email. Calls stay closed until there is one.
- the minutes in a call.

Faculty set the opening and closing time of the calls in the portal, in **Settings → English
calls**. It applies to every student.

The number of calls at the same moment depends on the ElevenLabs plan: Starter allows 6 and
Creator 10. More callers than that wait in a queue.

## Scenarios

**CS17 English Scenario** holds the stories. The whole group gets the same one each day: the
enabled one that was used longest ago. The story is read out once, when it is saved, and
that audio is played to everyone.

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

The voice is Flash v2.5, because it can say Hindi and can be slowed down for beginners.
ElevenLabs allows it only for an agent whose language is not English, so the agent is set to
Hindi. It understands and speaks both. If the model on OpenRouter fails in a call, a model
hosted by ElevenLabs takes over, so that the call does not drop.

The transcript comes from speech recognition, which can mishear a word or hide a mistake. The
recording is what counts.
