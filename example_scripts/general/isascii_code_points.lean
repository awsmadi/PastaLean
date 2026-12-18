import PastaLean
import Libraries
import Std.Tactic.Do

open PastaLean
open Libraries
open Std.Do

set_option linter.all false

set_option maxHeartbeats 200000

namespace PastaLean.User.Root

-- str.isascii() on one character per row, then on short texts; 1 means ASCII.
def ascii_flag := fun (code : Int) ↦
  let s := (PastaLean.pyChr code : String)
  if PastaLean.pyTruthy (PastaLean.pyIsAscii s) then (1 : Int) else (0 : Int)

attribute [simp, taste_ingr] ascii_flag

def ascii_flag'rn := fun (code : Int) ↦
  let s := (PastaLean.pyChr code : String)
  if PastaLean.pyTruthy (PastaLean.pyIsAscii s) then (1 : Int) else (0 : Int)

def text_flag := fun (text : String) ↦ if PastaLean.pyTruthy (PastaLean.pyIsAscii text) then (1 : Int) else (0 : Int)

attribute [simp, taste_ingr] text_flag

def text_flag'rn := fun (text : String) ↦ if PastaLean.pyTruthy (PastaLean.pyIsAscii text) then (1 : Int) else (0 : Int)

def main' :=
  ((do
      let mut codes : List Int :=
        [(0 : Int), (9 : Int), (10 : Int), (32 : Int), (48 : Int), (65 : Int), (97 : Int), (126 : Int), (127 : Int),
          (128 : Int), (160 : Int), (233 : Int), (255 : Int), (256 : Int), (931 : Int), (8203 : Int), (12354 : Int),
          (20013 : Int), (65279 : Int), (128512 : Int), (1114111 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg codes⦋i⦌, pyPrintArg (ascii_flag codes⦋i⦌)]
      let mut texts : List String :=
        ["", "abc", "a b", "ab\tc", PastaLean.pyChr (233 : Int) +ₚ "abc", "abc" +ₚ PastaLean.pyChr (233 : Int),
          "ab" +ₚ PastaLean.pyChr (233 : Int) +ₚ "cd", "x" +ₚ PastaLean.pyChr (128 : Int),
          "x" +ₚ PastaLean.pyChr (127 : Int), PastaLean.pyChr (20013 : Int), "A-1_b"]
      for i in (PastaLean.pyRange (PastaLean.pyLen texts)) do
        let _ ← PastaLean.ProofMode.pyPrintProof [pyPrintArg i, pyPrintArg (text_flag texts⦋i⦌)]) :
    PastaLean.ProofMode.PyProofM _)

attribute [simp] main'

def main''rn :=
  ((do
      let mut codes : Array Int :=
        #[(0 : Int), (9 : Int), (10 : Int), (32 : Int), (48 : Int), (65 : Int), (97 : Int), (126 : Int), (127 : Int),
          (128 : Int), (160 : Int), (233 : Int), (255 : Int), (256 : Int), (931 : Int), (8203 : Int), (12354 : Int),
          (20013 : Int), (65279 : Int), (128512 : Int), (1114111 : Int)]
      for i in (PastaLean.pyRange (PastaLean.pyLen codes)) do
        let _ ← pyPrintIO [pyPrintArg codes⦋i⦌, pyPrintArg (ascii_flag'rn codes⦋i⦌)]
      let mut texts : Array String :=
        #["", "abc", "a b", "ab\tc", PastaLean.pyChr (233 : Int) +ₚ "abc", "abc" +ₚ PastaLean.pyChr (233 : Int),
          "ab" +ₚ PastaLean.pyChr (233 : Int) +ₚ "cd", "x" +ₚ PastaLean.pyChr (128 : Int),
          "x" +ₚ PastaLean.pyChr (127 : Int), PastaLean.pyChr (20013 : Int), "A-1_b"]
      for i in (PastaLean.pyRange (PastaLean.pyLen texts)) do
        let _ ← pyPrintIO [pyPrintArg i, pyPrintArg (text_flag'rn texts⦋i⦌)]) :
    IO _)

def main : IO Unit := do
  let _ := main'
  pure ()

def main'rn : IO Unit := do
  let _ := main''rn
  pure ()

end PastaLean.User.Root
