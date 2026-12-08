"""Moltbook challenge solver tests. No network: challenge strings are fixtures."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from post_moltbook import SUBTRACT, parse, solve, _value, window_match


class RealChallengeTests(unittest.TestCase):
    def test_captured_multiply_ignores_the_word_for(self):
        # The live challenge that broke the first solver: "FoR" scored 0.857
        # against "four", so 26 x 32 was answered as 4 x 20.
        c = ("ClAw] FoR^cE O f] A LoOooB sSt-Er~ Is TwEnTy- SiX {NeW}ToNs Umm/ "
             "MuLtIpLiEd\\ By ThIrTy< TwO] DuRinG DoMiNaNcE~ PuSh, WhAt Is ToTaL?")
        self.assertEqual(parse(c)[:2], ([26, 32], "multiply"))
        self.assertEqual(solve(c), "832.00")

    def test_multiplies_is_a_multiply_signal(self):
        # The live challenge of 2026-12-04 that read "MuLtIpLiEs/" and was
        # answered 30.00 (23 + 7). "multiplies" is one edit from "multiplied"
        # and missed the 0.92 fuzzy bar, so the operation fell through to "and".
        c = ("A] lOoObSsT-eRr SwImS^ tHrOuGh ]cOoLaTtEr WaTeR, LoBo.bStErS LoOk UmM liKe, "
             "WiTh VeLoOwCiTee Of- TwEnTy ThReE MeTeRs PeR SeCoNd] AnD ClAw FoRce "
             "MuLtIpLiEs/ By SeVeN, HoW MaNy MeTeR sEc ToTaLlY?")
        self.assertEqual(parse(c)[:2], ([23, 7], "multiply"))
        self.assertEqual(solve(c), "161.00")

    def test_documented_subtract_example(self):
        c = ("A] lO^bSt-Er S[wImS aT/ tW]eNn-Tyy mE^tE[rS aNd] SlO/wS bY^ fI[vE, "
             "wH-aTs] ThE/ nEw^ SpE[eD?")
        self.assertEqual(solve(c), "15.00")

    def test_tens_split_across_three_fragments(self):
        self.assertEqual(_value("twenntyy")[0], 20)

    def test_live_challenge_reads_both_composites(self):
        # The live challenge that failed verification on 2026-12-03: the solver
        # answered 55.00 (35 + 20) against a correct 57.00 (35 + 22).
        c = ("A] lOoObsTtEr' s] cLaW- eX eR tSs^ lxO bqStEr um] eX eR tS^ thIrTy fIfE- "
             "nE wToNs, aNd^ aNoThEr] cLaW~ eX eR tS^ tWeN tY- tWo] nE wToNs, "
             "wH/aTs^ ToTaL- fOrCe?")
        self.assertEqual(parse(c)[:2], ([35, 22], "add"))
        self.assertEqual(solve(c), "57.00")

    def test_junk_fragment_is_not_absorbed_into_the_next_number(self):
        # "exerts" leaves a "ts" fragment. Scored as a whole chunk, "tstwenty"
        # reads 20 and eats the "twen"/"ty" of the number that follows.
        self.assertIsNone(_value("tstwenty"))
        self.assertEqual(_value("twentytwo")[0], 22)

    def test_mangled_letter_inside_a_composite_unit(self):
        # "five" arrived as "fife", one substitution away.
        self.assertEqual(_value("thirtyfife")[0], 35)

    def test_composite_tens_and_unit_joined(self):
        self.assertEqual(_value("twentytwo")[0], 22)

    def test_division(self):
        self.assertEqual(solve("tHiRtY dIvIdEd By FoUr"), "7.50")

    def test_addition_across_a_conjunction(self):
        c = "iT sPeEdS uP bY fIfTeEn aNd AdDs SeVeN"
        self.assertEqual(solve(c), "22.00")

    def test_two_numbers_is_the_floor(self):
        with self.assertRaises(ValueError):
            parse("nO nUmBeRs hErE")

    def test_tens_and_unit_split_into_separate_tokens_are_one_number(self):
        # The live challenge that failed verification on 2026-12-04: "tW/eN tY
        # tHrEe" reads as 20 then 3, and "lObSt" (out of "lobster") scored 0.889
        # against "lost", so 23 + 7 came out as 20 - 3 = 17.
        c = ("] A lO^bSt-Er S[wImS um lIkE] vElAwCiTeE aT tW/eN tY tHrEe cE nTiMeTeRs "
             "]pEr sEcOnD- aNd^ aCcElErAtEs bY sEvEn, wHaT sIs tHe nEw sPeEd?")
        self.assertEqual(parse(c)[:2], ([23, 7], "add"))
        self.assertEqual(solve(c), "30.00")

    def test_decimal_written_out_and_a_star_for_multiply(self):
        # The live challenge of 2026-12-04: 35 newtons times "two point five".
        # The star is the only multiply signal and "FiVee" carries a doubled
        # letter, so this failed as 35 x 2 = 70.
        c = ("A] LoOobssT- ErRr'S ClAw^ ExErTs- ThIrTy FiVee ] NeW- ToNs * TwO PoInT FiVee "
             "/ MeTeRs PeR SeCoNd, HoW/ MuCh ImPuLsE DoEs ThEe Lo.b st Errr GeNerAte?")
        self.assertEqual(parse(c)[:2], ([35, 2.5], "multiply"))
        self.assertEqual(solve(c), "87.50")

    def test_a_rate_and_a_duration_are_a_multiply(self):
        # The live challenge of 2026-12-04, the first attempt of the DTC writeup:
        # "tW/oO" joins to "twoo" and lost the length guard after doubles were
        # collapsed, leaving only the 3, and the sentence carries no operation
        # word at all, so 23.00 style addition gave 2 + 3 instead of 2 x 3.
        c = ("A] lOoObB sTtEeRr S^wIiMmS[ aT/ tW]oO mEeTtEeR sPeEr^ sEeCoOnD{ "
             "fOr~ tHrEeE sEeCoOnDs,| hOw/ fAaR\\ dId ThE lxObqstwer lO.bStEr TrAvEl?")
        self.assertEqual(parse(c)[:2], ([2, 3], "multiply"))
        self.assertEqual(solve(c), "6.00")

    def test_one_filler_token_between_a_ten_and_its_unit(self):
        # The live challenge of 2026-12-08: "tWeNnTy YyE] FfIiVvE" carries a junk
        # three letter fragment inside the number, so twenty five arrived as 20
        # and 5 and 25 + 32 was answered 25.00.
        c = ("A] lOoObbS t-ErRr S^wImS um] LiKe A-nOcH]eR lOoObBsT Errr ClAw FfOoRrCeE "
             "tWeNnTy YyE] FfIiVvE ^ NeWwTtOoNs / + { } tH-e OtHeR ClAw FfOoRrCeE "
             "TtHhIiRrTy TtWwOo ] NnEeWwTtOoNs, HoW/ mUcH TtOoTaLl FfOoRrCeE?")
        self.assertEqual(parse(c)[:2], ([25, 32], "add"))
        self.assertEqual(solve(c), "57.00")

    def test_a_sentence_word_is_not_an_operation(self):
        # "lobster" is not "lost", and swallowing it as a subtraction flips the
        # sign of the answer without any parsing error to show for it.
        self.assertIsNone(window_match("lobst", set(SUBTRACT)))
        self.assertEqual(window_match("slo" + "ws", set(SUBTRACT)), "slows")

if __name__ == "__main__":
    unittest.main()
