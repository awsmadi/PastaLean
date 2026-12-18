import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- A table of rows written as a list of non-empty list displays, each row passed to a list[int] parameter.
def first_two := fun (xs : List Int) ↦ xs⦋(0 : Int)⦌ +ₚ xs⦋(1 : Int)⦌

attribute [simp, taste_ingr] first_two

def first_two'rn := fun (xs : List Int) ↦ xs⦋(0 : Int)⦌ +ₚ xs⦋(1 : Int)⦌

def main' :=
  ((do
      let mut rows : List (List Int) :=
        [[(1 : Int), (2 : Int)], [(3 : Int), (4 : Int)], [(0 : Int), (0 : Int)], [-(4 : Int), -(1 : Int)],
          [(10 : Int), (10 : Int)], [(7 : Int), (7 : Int)], [(100 : Int), (3 : Int)], [-(5 : Int), (8 : Int)]]
      for i in (PastaLean.pyRange (PastaLean.pyLen rows)) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg i, pyPrintArg (first_two rows⦋i⦌)]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut rows : List (List Int) :=
        [[(1 : Int), (2 : Int)], [(3 : Int), (4 : Int)], [(0 : Int), (0 : Int)], [-(4 : Int), -(1 : Int)],
          [(10 : Int), (10 : Int)], [(7 : Int), (7 : Int)], [(100 : Int), (3 : Int)], [-(5 : Int), (8 : Int)]]
      for i in (PastaLean.pyRange (PastaLean.pyLen rows)) do
        let _ ← pyPrintIO [pyPrintArg i, pyPrintArg (first_two'rn rows⦋i⦌)]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
