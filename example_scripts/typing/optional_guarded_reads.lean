import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- !/usr/bin/env python3
/-
Reads of an `Optional` parameter where an `is not None` test has passed.

Local types come from one join over every assignment, so `enc = encoding` under
`if encoding is not None:` used to type `enc` as `Optional[str]`, and the later
`enc.upper()` did not elaborate. A read that sits under its own `is not None`
test is typed by the payload. The `else` side of an `is None` test is left as it
was: a name read there is still the `Optional`.
-/
-- Reassigned from the parameter in the body of `if encoding is not None:`.
def pick := fun (encoding : Option String) ↦
  Id.run
    (do
      let mut enc : String := "utf-8"
      if let some encoding := encoding then 
        enc := encoding
      let p'_ret_1 := PastaLean.pyStringUpper enc +ₚ ":" +ₚ PastaLean.pyStr (PastaLean.pyLen enc)
      return p'_ret_1)

attribute [simp, taste_ingr] pick

def pick'rn := fun (encoding : Option String) ↦
  Id.run
    (do
      let mut enc : String := "utf-8"
      if let some encoding := encoding then 
        enc := encoding
      let p'_ret_1 := PastaLean.pyStringUpper enc +ₚ ":" +ₚ PastaLean.pyStr (PastaLean.pyLen enc)
      return p'_ret_1)

-- The same read in the matching branch of a conditional expression.
def pick_ifexp := fun (encoding : Option String) ↦
  let enc := (if !PastaLean.pyIsNone encoding then ((encoding : Option _).getD default) else "utf-8" : String)
  PastaLean.pyStringUpper enc +ₚ ":" +ₚ PastaLean.pyStr (PastaLean.pyLen enc)

attribute [simp, taste_ingr] pick_ifexp

def pick_ifexp'rn := fun (encoding : Option String) ↦
  let enc := (if !PastaLean.pyIsNone encoding then ((encoding : Option _).getD default) else "utf-8" : String)
  PastaLean.pyStringUpper enc +ₚ ":" +ₚ PastaLean.pyStr (PastaLean.pyLen enc)

-- An `Optional` local read in the `elif` of an `is None` test and after it.
def label := fun (n : Int) ↦
  Id.run
    (do
      let mut found : Option Int := Option.none
      if h_1 : n > (0 : Int) then 
        found := n
      if h_2 : PastaLean.pyIsNone found then 
        return "none"
      else
        if h_3 : (found).get! > (100 : Int) then 
          return "big"
      return "small")

attribute [simp, taste_ingr] label

def label'rn := fun (n : Int) ↦
  Id.run
    (do
      let mut found : Option Int := Option.none
      if h_1 : n > (0 : Int) then 
        found := n
      if h_2 : PastaLean.pyIsNone found then 
        return "none"
      else
        if h_3 : (found).get! > (100 : Int) then 
          return "big"
      return "small")

def main' :=
  ((do
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (pick Option.none)]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (pick "latin-1")]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (pick "")]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (pick_ifexp Option.none)]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (pick_ifexp "ascii")]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (label (0 : Int))]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (label (5 : Int))]
      let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg (label (500 : Int))]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let _ ← pyPrintIO [pyPrintArg (pick'rn Option.none)]
      let _ ← pyPrintIO [pyPrintArg (pick'rn "latin-1")]
      let _ ← pyPrintIO [pyPrintArg (pick'rn "")]
      let _ ← pyPrintIO [pyPrintArg (pick_ifexp'rn Option.none)]
      let _ ← pyPrintIO [pyPrintArg (pick_ifexp'rn "ascii")]
      let _ ← pyPrintIO [pyPrintArg (label'rn (0 : Int))]
      let _ ← pyPrintIO [pyPrintArg (label'rn (5 : Int))]
      let _ ← pyPrintIO [pyPrintArg (label'rn (500 : Int))]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
