import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- A function annotated to return a dict can return an empty one: `dict()` or `{}`.
def empty_table :=
  (show Std.HashMap String Int from Std.HashMap.ofList [])

attribute [simp, taste_ingr] empty_table

def empty_table'rn :=
  (show Std.HashMap String Int from Std.HashMap.ofList [])

def empty_braces :=
  (show Std.HashMap String Int from Std.HashMap.ofList [])

attribute [simp, taste_ingr] empty_braces

def empty_braces'rn :=
  (show Std.HashMap String Int from Std.HashMap.ofList [])

def table_of := fun (pairs : List (String × Int)) ↦ PastaLean.pyDict pairs

attribute [simp, taste_ingr] table_of

def table_of'rn := fun (pairs : List (String × Int)) ↦ PastaLean.pyDict pairs

def pick := fun (flag : Bool) ↦ fun (k : String) ↦
  if PastaLean.pyTruthy flag then Std.HashMap.ofList [] else Std.HashMap.ofList [(k, (1 : Int))]

attribute [simp, taste_ingr] pick

def pick'rn := fun (flag : Bool) ↦ fun (k : String) ↦
  if PastaLean.pyTruthy flag then Std.HashMap.ofList [] else Std.HashMap.ofList [(k, (1 : Int))]

def main' :=
  ((do
      let mut t : Std.HashMap String Int := empty_table
      let mut u : Std.HashMap String Int := empty_braces
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (PastaLean.pyLen t), pyPrintArg (PastaLean.pyLen u)]
      t := PastaLean.pySetItem t "a" (1 : Int)
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (PastaLean.pyLen t), pyPrintArg t⦋"a"⦌]
      let mut v : Std.HashMap String Int := table_of [("a", (1 : Int)), ("b", (2 : Int)), ("a", (5 : Int))]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (PastaLean.pyLen v), pyPrintArg v⦋"a"⦌, pyPrintArg v⦋"b"⦌]
      let _ ←
        PastaLean.ProofMode.pyPrintProof
            [pyPrintArg (PastaLean.pyLen (pick Bool.true "z")), pyPrintArg (PastaLean.pyLen (pick Bool.false "z"))]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut t : Std.HashMap String Int := empty_table'rn
      let mut u : Std.HashMap String Int := empty_braces'rn
      let _ ← pyPrintIO [pyPrintArg (PastaLean.pyLen t), pyPrintArg (PastaLean.pyLen u)]
      t := PastaLean.pySetItem t "a" (1 : Int)
      let _ ← pyPrintIO [pyPrintArg (PastaLean.pyLen t), pyPrintArg t⦋"a"⦌]
      let mut v : Std.HashMap String Int := table_of'rn [("a", (1 : Int)), ("b", (2 : Int)), ("a", (5 : Int))]
      let _ ← pyPrintIO [pyPrintArg (PastaLean.pyLen v), pyPrintArg v⦋"a"⦌, pyPrintArg v⦋"b"⦌]
      let _ ←
        pyPrintIO
            [pyPrintArg (PastaLean.pyLen (pick'rn Bool.true "z")),
              pyPrintArg (PastaLean.pyLen (pick'rn Bool.false "z"))]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
