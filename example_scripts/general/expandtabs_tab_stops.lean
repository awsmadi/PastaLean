import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- str.expandtabs() with the default tab size and with 4 and 3; each answer packs three lengths.
def tab_lengths := fun (code : Int) ↦
  let t := ("a" +ₚ PastaLean.pyChr code +ₚ "\tb\tcd" : String)
  PastaLean.pyLen (PastaLean.pyStringExpandtabs t) *ₚ (1000 : Int) +ₚ
      PastaLean.pyLen (PastaLean.pyStringExpandtabs t (4 : Int)) *ₚ (10 : Int) +ₚ
    PastaLean.pyLen (PastaLean.pyStringExpandtabs ("\t" +ₚ t) (3 : Int))

attribute [simp, taste_ingr] tab_lengths

def tab_lengths'rn := fun (code : Int) ↦
  let t := ("a" +ₚ PastaLean.pyChr code +ₚ "\tb\tcd" : String)
  PastaLean.pyLen (PastaLean.pyStringExpandtabs t) *ₚ (1000 : Int) +ₚ
      PastaLean.pyLen (PastaLean.pyStringExpandtabs t (4 : Int)) *ₚ (10 : Int) +ₚ
    PastaLean.pyLen (PastaLean.pyStringExpandtabs ("\t" +ₚ t) (3 : Int))

def main' :=
  ((do
      let mut codes : List Int :=
        [(98 : Int), (233 : Int), (12354 : Int), (769 : Int), (128512 : Int), (10 : Int), (13 : Int), (9 : Int),
          (11 : Int), (12 : Int), (133 : Int), (8232 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg codes⦋i⦌, pyPrintArg (tab_lengths codes⦋i⦌)]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut codes : Array Int :=
        #[(98 : Int), (233 : Int), (12354 : Int), (769 : Int), (128512 : Int), (10 : Int), (13 : Int), (9 : Int),
          (11 : Int), (12 : Int), (133 : Int), (8232 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ← pyPrintIO [pyPrintArg codes⦋i⦌, pyPrintArg (tab_lengths'rn codes⦋i⦌)]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
