/** "Nearly! Say it after me: He should ask Meera." The part to repeat is what matters. */
const SAY_THIS = /^([\s\S]*\bsay\b[^:.!?]{0,30}:)\s*([\s\S]+)$/i

export const asksToRepeat = (text: string) => SAY_THIS.test(text)

export function splitLead(text: string): { lead: string; sentence: string } {
	const [, lead = '', sentence = text] = text.match(SAY_THIS) ?? []
	return { lead, sentence }
}
