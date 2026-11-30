# Library audit

Folder: `/tmp/sb_baseline_gz_ez7do/proj/server/signs`  
library: `/tmp/sb_baseline_gz_ez7do/proj/server/signs/library.json` (sha256 f8e9b84ce049fff1)

| Measure | Value |
| --- | --- |
| library json entries | 1112 |
| effective entries | 1148 |
| added by lecture plan | 36 |
| recording files | 1165 |
| letter recordings | 24 |
| clips folder present | True |
| clip files | 1 |
| playable entries | 1112 |
| entries without recording | 36 |
| orphan recordings | 29 |
| orphans already recovered | 6 |
| broken recordings | 0 |
| identical recording groups | 0 |
| words claimed by several entries | 4 |
| awaiting review | not recorded |

## Orphaned recordings

| File | Kind | Evidence | Finding | Proposal |
| --- | --- | --- | --- | --- |
| poses/Kanw.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: do (ΚΑΝΩ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |
| poses/Panepisthmio.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: university (ΠΑΝΕΠΙΣΤΗΜΙΟ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |
| poses/Pinakas.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: board (ΠΙΝΑΚΑΣ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |
| poses/dialeksi.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: lecture (ΔΙΑΛΕΞΗ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |
| poses/ds-1013.json | dictasign-import | gloss stored in the recording | the word already belongs to who (ΠΟΙΟΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-1040.json | dictasign-import | gloss stored in the recording | the word already belongs to year (ΧΡΟΝΙΑ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-1042.json | dictasign-import | gloss stored in the recording | the word already belongs to yes (ΝΑΙ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-1043.json | dictasign-import | recovered by tools/recover_orphans.py | copied to yesterday (ΧΘΕΣ); this original is kept unchanged | nothing to do |
| poses/ds-1046.json | dictasign-import | gloss stored in the recording | the word already belongs to zero (ΜΗΔΕΝ), which has its own dictasign-import recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-216.json | dictasign-import | gloss stored in the recording | grade (ΒΑΘΜΟΣ) lists the word 'βαθμοσ' and has NO recording; Dicta-Sign gloss ΒΑΘΜΟΣ | review: candidate recording for that entry - watch the Dicta-Sign video and confirm it means what the entry means before attaching |
| poses/ds-279.json | dictasign-import | gloss stored in the recording | the word already belongs to finish (ΤΕΛΕΙΩΝΩ), which has its own dictasign-import recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-29.json | dictasign-import | gloss stored in the recording | the word already belongs to also (ΕΠΙΣΗΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-426.json | dictasign-import | gloss stored in the recording | the word already belongs to how (ΠΩΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-571.json | dictasign-import | gloss stored in the recording | the word already belongs to need (ΧΡΕΙΑΖΟΜΑΙ), which has its own dictasign-import recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-579.json | dictasign-import | recovered by tools/recover_orphans.py | copied to next (ΕΠΟΜΕΝΟ); this original is kept unchanged | nothing to do |
| poses/ds-580.json | dictasign-import | gloss stored in the recording | the word already belongs to good (ΚΑΛΟΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-585.json | dictasign-import | gloss stored in the recording | the word already belongs to no (ΟΧΙ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-684.json | dictasign-import | recovered by tools/recover_orphans.py | copied to professor (ΚΑΘΗΓΗΤΗΣ); this original is kept unchanged | nothing to do |
| poses/ds-749.json | dictasign-import | recovered by tools/recover_orphans.py | copied to same (ΙΔΙΟ); this original is kept unchanged | nothing to do |
| poses/ds-804.json | dictasign-import | recovered by tools/recover_orphans.py | copied to small (ΜΙΚΡΟ); this original is kept unchanged | nothing to do |
| poses/ds-84.json | dictasign-import | recovered by tools/recover_orphans.py | copied to big (ΜΕΓΑΛΟ); this original is kept unchanged | nothing to do |
| poses/ds-863.json | dictasign-import | gloss stored in the recording | the word already belongs to student (ΦΟΙΤΗΤΗΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-905.json | dictasign-import | gloss stored in the recording | the word already belongs to thanks (ΕΥΧΑΡΙΣΤΩ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-912.json | dictasign-import | gloss stored in the recording | the word already belongs to think (ΣΚΕΦΤΟΜΑΙ), which has its own dictasign-import recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-923.json | dictasign-import | gloss stored in the recording | the word already belongs to time (ΧΡΟΝΟΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-963.json | dictasign-import | gloss stored in the recording | the word already belongs to understand (ΚΑΤΑΛΑΒΑΙΝΩ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/ds-995.json | dictasign-import | gloss stored in the recording | the word already belongs to we (ΕΜΕΙΣ), which has its own feeder-dataset recording; this is a second version of it | keep untouched as an alternate version; choose between them in the Phase 1 review |
| poses/kathe.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: lec_every (ΚΑΘΕ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |
| poses/stoixeio.json | recorder | file name only (no gloss stored in the recording) | the file name sounds like: lec_element (ΣΤΟΙΧΕΙΟ, already has a recording) | review: a person must watch it and confirm before it is attached (never automatic) |

## Entries without a recording

| Id | Gloss | Pack | Words taken by other entries | Orphan candidates |
| --- | --- | --- | --- | --- |
| teach | ΔΙΔΑΣΚΩ | core | - | - |
| help | ΒΟΗΘΑΩ | core | - | - |
| bad | ΚΑΚΟΣ | core | - | - |
| easy | ΕΥΚΟΛΟ | core | - | - |
| important | ΣΗΜΑΝΤΙΚΟ | core | - | - |
| last | ΤΕΛΕΥΤΑΙΟ | core | - | - |
| correct | ΣΩΣΤΟ | core | - | - |
| wrong | ΛΑΘΟΣ | core | - | - |
| example | ΠΑΡΑΔΕΙΓΜΑ | core | - | - |
| so | ΑΡΑ | core | - | - |
| minute | ΛΕΠΤΟ | core | - | - |
| notes | ΣΗΜΕΙΩΣΕΙΣ | university | - | - |
| homework | ΕΡΓΑΣΙΑ | university | - | - |
| grade | ΒΑΘΜΟΣ | university | - | poses/ds-216.json |
| chapter | ΚΕΦΑΛΑΙΟ | university | - | - |
| solve | ΛΥΝΩ | university | - | - |
| theory | ΘΕΩΡΙΑ | university | - | - |
| definition | ΟΡΙΣΜΟΣ | university | - | - |
| theorem | ΘΕΩΡΗΜΑ | university | - | - |
| set | ΣΥΝΟΛΟ | university | - | - |
| function | ΣΥΝΑΡΤΗΣΗ | university | - | - |
| equation | ΕΞΙΣΩΣΗ | university | - | - |
| graph | ΓΡΑΦΗΜΑ | university | - | - |
| data | ΔΕΔΟΜΕΝΑ | university | - | - |
| lec_deal_with | ΑΣΧΟΛΟΥΜΑΙ | lecture | - | - |
| lec_at_least | ΤΟΥΛΑΧΙΣΤΟΝ | lecture | - | - |
| lec_something | ΚΑΤΙ | lecture | - | - |
| lec_maybe | ΙΣΩΣ | lecture | - | - |
| lec_time_occasion | ΦΟΡΑ | lecture | - | - |
| lec_depends | ΕΞΑΡΤΑΤΑΙ | lecture | - | - |
| lec_communicate | ΕΠΙΚΟΙΝΩΝΩ | lecture | - | - |
| lec_become | ΓΙΝΟΜΑΙ | lecture | g-291df9d1 | - |
| lec_none | ΚΑΝΕΝΑΣ | lecture | - | - |
| lec_better | ΚΑΛΥΤΕΡΑ | lecture | - | - |
| lec_then | ΤΟΤΕ | lecture | - | - |
| lec_welcome | ΚΑΛΩΣΟΡΙΖΩ | lecture | - | - |

## Identical recordings

(none)

## Words claimed by several entries (4)

The matcher plays the FIRST entry; the others are never reached through that word.

- `εγινε`: g-291df9d1, lec_become
- `προσπαθεια`: ds-949, lec_try
- `στοιχεια`: g-311aa46e, lec_element
- `συζητηση`: ds-238, lec_discuss

## Feeder quality fields

```json
{
 "feeder_signs": 239,
 "dataset_score": {
  "min": 0.6994,
  "max": 0.9947,
  "deciles": [
   0.946,
   0.974,
   0.979,
   0.982,
   0.984,
   0.986,
   0.988,
   0.989,
   0.992
  ]
 },
 "takes": {
  "6": 146,
  "10": 39,
  "1": 32,
  "9": 9,
  "14": 8,
  "8": 4,
  "5": 1
 },
 "single_take": 32,
 "agreeing_below_two": 32,
 "stored_doubtful_flag": 0
}
```
