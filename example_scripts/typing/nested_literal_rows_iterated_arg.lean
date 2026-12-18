import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- Rows of a nested list display, each bound by a for loop and passed to a list[int] parameter.
def first_item := fun (xs : List Int) ↦ xs⦋(0 : Int)⦌

attribute [simp, taste_ingr] first_item

def first_item'rn := fun (xs : List Int) ↦ xs⦋(0 : Int)⦌

def main' :=
  ((do
      let mut rows : List (List Int) :=
        [[(1 : Int), (2 : Int)], [(3 : Int), (4 : Int)], [(0 : Int), (0 : Int)], [-(4 : Int), -(1 : Int)],
          [(10 : Int), (10 : Int)], [(7 : Int), (7 : Int)]]
      for row in (PastaLean.pyIter rows) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (first_item row)]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut rows : List (List Int) :=
        [[(1 : Int), (2 : Int)], [(3 : Int), (4 : Int)], [(0 : Int), (0 : Int)], [-(4 : Int), -(1 : Int)],
          [(10 : Int), (10 : Int)], [(7 : Int), (7 : Int)]]
      for row in (PastaLean.pyIter rows) do
        let _ ← pyPrintIO [pyPrintArg (first_item'rn row)]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
