import stanza

# Load the Stanza English pipeline
nlp = stanza.Pipeline('en')

class stanza_Tool():
    def __init__(self):
        self.nlp = nlp

    def stanza_srl(self, text: str):
        doc = self.nlp(text)

        important_roles = ["nsubj", "nsubj:pass", "obj", "iobj", "obl", "nmod", "advmod", "neg", "aux"]

        summary_parts = []
        stanza_output = []

        for sentence in doc.sentences:
            subject, verb, obj, neg = None, None, None, None

            for word in sentence.words:
                # Collect summary parts
                if word.deprel in important_roles or word.head == 0:  # head == 0 → root (main verb)
                    summary_parts.append(word.text)

                # Extract specific roles
                if word.deprel.startswith("nsubj"):
                    subject = word.text
                elif word.deprel == "obj":
                    obj = word.text
                elif word.deprel == "neg":
                    neg = word.text
                elif word.head == 0:  # root verb
                    verb = word.text

            stanza_output.append({
                "subject": subject,
                "verb": verb,
                "obj": obj,
                "neg": neg
            })

        summary = " ".join(summary_parts)

        finalle = {"stanza_output": stanza_output, "suggested_summary": summary}
        return finalle


def main():
    print("Running the program..")
    quiz = "Why do I keep having headaches. Ohh I remember now I never took enough water during the summer hike! I took a moment to listen to her before I replied, but she'd already turned to face the other side of the street. We have to go. My father worked in a steel mill in West Virginia."
    
    tool = stanza_Tool()
    res = tool.stanza_srl(text=quiz)

    print("="*100)
    print(res)
    print("="*100)
        

if __name__ == "__main__":
    main()
