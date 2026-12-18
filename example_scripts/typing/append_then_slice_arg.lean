import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- A list built with append in loops, then a slice of it passed to a function whose parameter is list[str].
def join_parts := fun (first : String) ↦ fun (rest : List String) ↦
  Id.run
    (do
      let mut out : String := first
      for r in (PastaLean.pyIter rest) do
        out := out +ₚ "/" +ₚ r
      return out)

attribute [simp, taste_ingr] join_parts

def join_parts'rn := fun (first : String) ↦ fun (rest : List String) ↦
  Id.run
    (do
      let mut out : String := first
      for r in (PastaLean.pyIter rest) do
        out := out +ₚ "/" +ₚ r
      return out)

def tail_join := fun (a : List String) ↦ fun (b : List String) ↦
  Id.run
    (do
      let mut rel : List String := []
      for x in (PastaLean.pyIter a) do
        rel := PastaLean.pyAppend rel ".."
      for y in (PastaLean.pyIter b) do
        rel := PastaLean.pyAppend rel y
      if h_1 : PastaLean.pyLen rel = (0 : Int) then 
        return "."
      let p'_ret_1 :=
        join_parts rel⦋(0 : Int)⦌ (PastaLean.pySlice rel (some (1 : Int)) (some (PastaLean.pyLen rel)) none)
      return p'_ret_1)

attribute [simp, taste_ingr] tail_join

def tail_join'rn := fun (a : List String) ↦ fun (b : List String) ↦
  Id.run
    (do
      let mut rel : List String := []
      for x in (PastaLean.pyIter a) do
        rel := PastaLean.pyAppend rel ".."
      for y in (PastaLean.pyIter b) do
        rel := PastaLean.pyAppend rel y
      if h_1 : PastaLean.pyLen rel == (0 : Int) then 
        return "."
      let p'_ret_1 :=
        join_parts'rn rel⦋(0 : Int)⦌ (PastaLean.pySlice rel (some (1 : Int)) (some (PastaLean.pyLen rel)) none)
      return p'_ret_1)

def main' :=
  ((do
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (tail_join ["x", "y"] ["p", "q", "r"])]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (tail_join [] ["p"])]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (tail_join [] [])]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (tail_join ["x"] [])]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let _ ← pyPrintIO [pyPrintArg (tail_join'rn ["x", "y"] ["p", "q", "r"])]
      let _ ← pyPrintIO [pyPrintArg (tail_join'rn [] ["p"])]
      let _ ← pyPrintIO [pyPrintArg (tail_join'rn [] [])]
      let _ ← pyPrintIO [pyPrintArg (tail_join'rn ["x"] [])]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
