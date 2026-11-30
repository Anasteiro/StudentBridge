"""Reading profiles: what each one changes, and the exact instructions the language model gets.

Two kinds of change are kept apart on purpose:
  * presentation (font, spacing, colours, focus tools) - deterministic, always works, the reader can tweak it;
  * wording (shorter sentences, key points, word explanations) - done by the local language model, checked by
    guards.py, and always shown with the original one click away.

Profiles describe needs, not diagnoses: anyone can pick any profile, and nobody has to say why.
"""
from __future__ import annotations

from dataclasses import dataclass, field

PROMPT_VERSION = "v2"   # bump when prompts change, so cached answers from old prompts are not reused

BASE_RULES = """Κανόνες που ΔΕΝ παραβιάζεις ποτέ:
1. Γράφεις μόνο στα ελληνικά (εκτός από όρους που είναι ήδη στα αγγλικά στο κείμενο).
2. Κρατάς ΑΚΡΙΒΩΣ όπως είναι: όλους τους αριθμούς, τύπους, σύμβολα, κώδικα, ονόματα, ημερομηνίες,
   αγγλικούς όρους και ακρωνύμια.
3. Δεν προσθέτεις πληροφορίες που δεν υπάρχουν στο κείμενο. Δεν παραλείπεις πληροφορίες.
4. Δεν αλλάζεις το νόημα. Αν υπάρχει άρνηση (δεν, μην, όχι, ούτε, χωρίς), την κρατάς.
5. Επιστρέφεις ΜΟΝΟ το αποτέλεσμα, χωρίς εισαγωγή, σχόλια ή εισαγωγικά."""


@dataclass
class Profile:
    id: str
    name: str
    short: str                     # one line for the profile picker
    rewrite: str = ""              # "", "sentences", "bullets", "easy"
    summary: bool = False          # 2-3 key points at the top of each section
    glossary: bool = False         # explain hard words
    describe_images: bool = False  # ask the vision model for picture descriptions
    style: dict = field(default_factory=dict)   # starting presentation; the reader can change all of it

    def system_prompt(self) -> str:
        if self.rewrite == "sentences":
            task = ("Ξαναγράφεις πανεπιστημιακό κείμενο ώστε να διαβάζεται εύκολα από άτομα με δυσλεξία.\n"
                    "- Σύντομες προτάσεις (έως 15 λέξεις), μία ιδέα σε κάθε πρόταση.\n"
                    "- Ενεργητική φωνή. Απλές, συχνές λέξεις όπου γίνεται χωρίς να χαθεί η ακρίβεια.\n"
                    "- Κάθε πρόταση σε νέα γραμμή.\n"
                    "- Οι επιστημονικοί όροι μένουν ίδιοι.")
        elif self.rewrite == "bullets":
            task = ("Μετατρέπεις πανεπιστημιακό κείμενο σε σύντομα σημεία, για άτομα που δυσκολεύονται να μείνουν "
                    "συγκεντρωμένα σε μεγάλες παραγράφους (π.χ. ΔΕΠΥ).\n"
                    "- 2 έως 6 σημεία, ένα σημείο σε κάθε γραμμή, χωρίς κουκκίδες ή αρίθμηση.\n"
                    "- Κάθε σημείο: μία ιδέα, έως 15 λέξεις.\n"
                    "- Με τη σειρά που εμφανίζονται στο κείμενο.")
        elif self.rewrite == "easy":
            task = ("Ξαναγράφεις κείμενο σε «Εύκολο στην Ανάγνωση» μορφή (Easy-to-Read), για άτομα με "
                    "μαθησιακές ή γνωστικές δυσκολίες.\n"
                    "- Πολύ σύντομες προτάσεις (έως 12 λέξεις), μία ιδέα σε κάθε πρόταση.\n"
                    "- Καθημερινές λέξεις. Αν ένας όρος είναι απαραίτητος, κράτα τον και εξήγησέ τον απλά "
                    "στην επόμενη πρόταση.\n"
                    "- Όχι μεταφορές, όχι παρενθέσεις, όχι διπλές αρνήσεις.\n"
                    "- Κάθε πρόταση σε νέα γραμμή.")
        else:
            return ""
        return f"{task}\n\n{BASE_RULES}"


SUMMARY_PROMPT = """Διαβάζεις μια ενότητα πανεπιστημιακού υλικού και γράφεις τα 2 ή 3 πιο σημαντικά σημεία της,
για έναν φοιτητή που θέλει να δει με μια ματιά τι λέει.
- Κάθε σημείο έως 15 λέξεις, απλά ελληνικά.
- Μόνο ό,τι λέει το κείμενο. Κανένας αριθμός ή όρος που δεν υπάρχει στο κείμενο.
Απάντησε ΜΟΝΟ με JSON: {"points": ["...", "..."]}"""

GLOSSARY_PROMPT = """Από τις υποψήφιες λέξεις που σου δίνονται, διαλέγεις έως 5 που ένας φοιτητής πρώτου έτους ίσως δεν
ξέρει, και τις εξηγείς πολύ απλά (έως 15 λέξεις η καθεμία), με το νόημα που έχουν σε αυτό το κείμενο.
- Ο όρος πρέπει να είναι γραμμένος ακριβώς όπως στη λίστα.
- Η εξήγηση να είναι σωστή και γενική· αν δεν είσαι σίγουρος για έναν όρο, μην τον βάλεις.
Απάντησε ΜΟΝΟ με JSON: {"terms": [{"term": "...", "explanation": "..."}]}"""

EXPLAIN_PROMPT = """Ένας φοιτητής διάλεξε ένα κομμάτι από το υλικό του μαθήματος και πάτησε «Εξήγησέ μου».
Εξήγησέ του τι λέει, πολύ απλά, σε 2 έως 4 σύντομες προτάσεις στα ελληνικά.
- Μόνο ό,τι λέει το κομμάτι. Κανένας αριθμός, τύπος ή όνομα που δεν υπάρχει στο κομμάτι.
- Αν είναι τύπος ή κώδικας, πες με λόγια τι σημαίνει.
- Επέστρεψε μόνο την εξήγηση."""

ALT_PROMPT = """Περιγράφεις μια εικόνα από πανεπιστημιακό υλικό για φοιτητή που δεν τη βλέπει (αναγνώστης οθόνης).
- 1 έως 2 προτάσεις στα ελληνικά, έως 40 λέξεις.
- Πες τι δείχνει και τι σημαίνει για το μάθημα (π.χ. τι δείχνει ένα διάγραμμα), όχι χρώματα και διακόσμηση.
- Μην ξεκινάς με «Εικόνα που δείχνει». Αν είναι μόνο διακοσμητική, απάντησε ακριβώς: ΔΙΑΚΟΣΜΗΤΙΚΗ
Θέμα της διαφάνειας/ενότητας: {context}"""


PROFILES: dict[str, Profile] = {p.id: p for p in [
    Profile(
        id="clean", name="Καθαρή μορφή", short="Ίδιο κείμενο, προσβάσιμη δομή και εργαλεία ανάγνωσης",
        style={"font": "noto", "size": 18, "line": 1.6, "letter": 0, "word": 0, "theme": "light", "width": 70},
    ),
    Profile(
        id="dyslexia", name="Δυσλεξία", short="Σύντομες προτάσεις, ευανάγνωστη γραμματοσειρά, άνετα διαστήματα",
        rewrite="sentences", glossary=True,
        style={"font": "didact", "size": 20, "line": 1.8, "letter": 0.04, "word": 0.14, "theme": "cream",
               "width": 60, "ruler": True, "rare": True},
    ),
    Profile(
        id="adhd", name="Συγκέντρωση / ΔΕΠΥ", short="Τα βασικά πρώτα, σύντομα σημεία, μία ενότητα τη φορά",
        rewrite="bullets", summary=True,
        style={"font": "noto", "size": 19, "line": 1.7, "letter": 0, "word": 0.05, "theme": "light", "width": 62,
               "focus": True},
    ),
    Profile(
        id="easy", name="Εύκολο στην ανάγνωση", short="Πολύ απλά ελληνικά, εξηγήσεις λέξεων, περίληψη",
        rewrite="easy", summary=True, glossary=True,
        style={"font": "didact", "size": 21, "line": 1.9, "letter": 0.03, "word": 0.12, "theme": "light",
               "width": 55, "rare": True},
    ),
    Profile(
        id="lowvision", name="Χαμηλή όραση / αναγνώστης οθόνης",
        short="Μεγάλα γράμματα, υψηλή αντίθεση, περιγραφές εικόνων", describe_images=True,
        style={"font": "fira", "size": 26, "line": 1.6, "letter": 0.02, "word": 0.05, "theme": "dark", "width": 50},
    ),
]}
