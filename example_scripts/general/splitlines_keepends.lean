import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- str.splitlines(keepends=True): each part keeps its boundary characters, so the lengths sum
-- to the length of the text.
def shape := fun (text : String) ↦
  Id.run
    (do
      let mut parts : List String := PastaLean.pyStringSplitlines text (keepends := Bool.true)
      let mut first : Int := (0 : Int)
      let mut total : Int := (0 : Int)
      if h_1 : PastaLean.pyLen parts > (0 : Int) then 
        first := PastaLean.pyLen parts⦋(0 : Int)⦌
      for p in (PastaLean.pyIter parts) do
        total := total +ₚ PastaLean.pyLen p
      let p'_ret_1 := PastaLean.pyLen parts *ₚ (1000 : Int) +ₚ first *ₚ (100 : Int) +ₚ total
      return p'_ret_1)

attribute [simp, taste_ingr] shape

def shape'rn := fun (text : String) ↦
  Id.run
    (do
      let mut parts : List String := PastaLean.pyStringSplitlines text (keepends := Bool.true)
      let mut first : Int := (0 : Int)
      let mut total : Int := (0 : Int)
      if h_1 : PastaLean.pyLen parts > (0 : Int) then 
        first := PastaLean.pyLen parts⦋(0 : Int)⦌
      for p in (PastaLean.pyIter parts) do
        total := total +ₚ PastaLean.pyLen p
      let p'_ret_1 := PastaLean.pyLen parts *ₚ (1000 : Int) +ₚ first *ₚ (100 : Int) +ₚ total
      return p'_ret_1)

def main' :=
  ((do
      let mut codes : List Int :=
        [(10 : Int), (11 : Int), (12 : Int), (13 : Int), (28 : Int), (29 : Int), (30 : Int), (31 : Int), (133 : Int),
          (8232 : Int), (8233 : Int), (8203 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ←
          PastaLean.ProofMode.pyPrintProof
              [pyPrintArg codes⦋i⦌, pyPrintArg (shape ("a" +ₚ PastaLean.pyChr codes⦋i⦌ +ₚ "b"))]
      let mut texts : List String := ["a\x0d\nb", "a\n\x0db", "a\x0d\n\x0d\nb", "a\n", "\na", "", "abc"]
      for i in (PastaLean.pyRange (PastaLean.pyLen texts)) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg i, pyPrintArg (shape texts⦋i⦌)]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut codes : Array Int :=
        #[(10 : Int), (11 : Int), (12 : Int), (13 : Int), (28 : Int), (29 : Int), (30 : Int), (31 : Int), (133 : Int),
          (8232 : Int), (8233 : Int), (8203 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ← pyPrintIO [pyPrintArg codes⦋i⦌, pyPrintArg (shape'rn ("a" +ₚ PastaLean.pyChr codes⦋i⦌ +ₚ "b"))]
      let mut texts : Array String := #["a\x0d\nb", "a\n\x0db", "a\x0d\n\x0d\nb", "a\n", "\na", "", "abc"]
      for i in (PastaLean.pyRange (PastaLean.pyLen texts)) do
        let _ ← pyPrintIO [pyPrintArg i, pyPrintArg (shape'rn texts⦋i⦌)]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
