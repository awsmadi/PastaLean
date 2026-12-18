import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- A for loop directly over the call of a function that can raise.
def mk : Int → PastaLean.ProofMode.PyProofM (List Int) := fun (n : Int) ↦ do
  if h_1 : n < (0 : Int) then 
    throw (PastaLean.PyException.Raise "ValueError" (ToString.toString "negative"))
  let p'_ret_1 := [n, n +ₚ (1 : Int), n +ₚ (2 : Int)]
  return p'_ret_1

attribute [simp] mk

def mk'rn : Int → PastaLean.PyExcept (List Int) := fun (n : Int) ↦ do
  if h_1 : n < (0 : Int) then 
    throw (PastaLean.PyException.Raise "ValueError" (ToString.toString "negative"))
  let p'_ret_1 := [n, n +ₚ (1 : Int), n +ₚ (2 : Int)]
  return p'_ret_1

def total : Int → PastaLean.ProofMode.PyProofM Int := fun (n : Int) ↦ do
  let mut s : Int := (0 : Int)
  let p'_iter_1 := (← mk n)
  for b in (PastaLean.pyIter p'_iter_1) do
    s := s +ₚ b
  return s

attribute [simp] total

def total'rn : Int → PastaLean.PyExcept Int := fun (n : Int) ↦ do
  let mut s : Int := (0 : Int)
  let p'_iter_1 := (← mk'rn n)
  for b in (PastaLean.pyIter p'_iter_1) do
    s := s +ₚ b
  return s

def main' :=
  ((do
      for n in (PastaLean.pyIter [(0 : Int), (1 : Int), (5 : Int), (10 : Int)]) do
        let _ ←
          ((do
                let p'_arg1 ← total n
                let __py_result ← PastaLean.ProofMode.pyPrintProof [pyPrintArg n, pyPrintArg p'_arg1]
                return __py_result) :
              PastaLean.ProofMode.PyProofM _)) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      for n in (PastaLean.pyIter [(0 : Int), (1 : Int), (5 : Int), (10 : Int)]) do
        let _ ←
          ((do
                let p'_arg1 ← total'rn n
                let __py_result ← pyPrintIO [pyPrintArg n, pyPrintArg p'_arg1]
                return __py_result) :
              PastaLean.PyExcept _)) :
    PastaLean.PyExcept _)

def main : IO Unit := do
  let inputText ← IO.getStdin >>= fun h => h.readToEnd
  let inputStream : PastaLean.ProofMode.IOStream := PastaLean.ProofMode.IOStream.ofText inputText
  let initState : PastaLean.ProofMode.IOState := { input := inputStream, output := [] }
  let (result, finalState) :=
    (((do
          let _ ← main'
          pure ()) :
        PastaLean.ProofMode.PyProofM Unit))
      initState
  let outputLines := finalState.output
  for line in outputLines do
    IO.print line
  match result with
  | .ok _ =>
    pure ()
  | .error err =>
    throw (IO.userError (toString err))

def main'rn : IO Unit := do
  let result ←
    (((do
            let _ ← main''rn
            pure ()) :
          PastaLean.PyExcept Unit)).run
  match result with
  | .ok _ =>
    pure ()
  | .error err =>
    throw (IO.userError (toString err))

end PastaLean.User.Root
