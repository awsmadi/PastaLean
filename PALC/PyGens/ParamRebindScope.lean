import PastaLean.PyGens.UseCases.FuncDef

/-!
# A parameter rebound to another type inside a block

`a = [a]` on a `str` parameter rebinds it to a value of another type, which TypeInfer marks by
stamping the target `PyAny`. Inside a block that assignment would bind a fresh `let mut a'rbN` that
ends with the block. `nestedRebindEscapes` decides when a later read reaches past the block; the
parameter's shadow is then a `PyAny` slot that takes the new value in place. These guards pin which
shapes count.
-/

open Lean

namespace PastaLean.ParamRebindScopeGuards

/-- `a = [a]`, with the `PyAny` stamp of a rebind to another type. -/
def rebindA : Json := json% {
  "node_type": "Assign",
  "target": {"node_type": "Name", "id": "a", "_ty": {"node_type": "Name", "id": "PyAny"}},
  "value": {"node_type": "List", "elts": [{"node_type": "Name", "id": "a"}]}
}

/-- `a = a + a`, a reassignment of the same type, which carries no `PyAny` stamp. -/
def sameTypeA : Json := json% {
  "node_type": "Assign",
  "target": {"node_type": "Name", "id": "a"},
  "value": {"node_type": "BinOp", "op": "add",
            "left": {"node_type": "Name", "id": "a"}, "right": {"node_type": "Name", "id": "a"}}
}

/-- `return len(a)`. -/
def readA : Json := json% {
  "node_type": "Return",
  "value": {"node_type": "Call", "func": {"node_type": "Name", "id": "len"},
            "args": [{"node_type": "Name", "id": "a"}]}
}

/-- `return 0`. -/
def returnZero : Json := json% {"node_type": "Return", "value": {"node_type": "Constant", "value": 0}}

def nameNode (n : String) : Json := Json.mkObj [("node_type", Json.str "Name"), ("id", Json.str n)]

/-- `if c: <body> else: <orelse>`. -/
def ifNode (body orelse : Array Json) : Json :=
  Json.mkObj [("node_type", Json.str "If"), ("test", nameNode "c"),
    ("body", Json.arr body), ("orelse", Json.arr orelse)]

/-- `for _ in xs: <body>`. -/
def forNode (body : Array Json) : Json :=
  Json.mkObj [("node_type", Json.str "For"), ("target", nameNode "_"), ("iter", nameNode "xs"),
    ("body", Json.arr body), ("orelse", Json.arr #[])]

/-- `try: <body> except: <handler>`. -/
def tryNode (body handler : Array Json) : Json :=
  Json.mkObj [("node_type", Json.str "Try"), ("body", Json.arr body),
    ("handlers", Json.arr #[Json.mkObj [("node_type", Json.str "ExceptHandler"), ("body", Json.arr handler)]]),
    ("orelse", Json.arr #[]), ("finalbody", Json.arr #[])]

-- The rebind is in the `if` body and `a` is read after the `if`.
#guard nestedRebindEscapes #[ifNode #[rebindA] #[], readA] "a"

-- The rebind is in the `else` arm and `a` is read after the `if`.
#guard nestedRebindEscapes #[ifNode #[returnZero] #[rebindA], readA] "a"

-- The rebind is inside a loop body: the next pass reads `a`, even with no read after the loop.
#guard nestedRebindEscapes #[forNode #[ifNode #[rebindA] #[]], returnZero] "a"

-- The read follows an inner `if`, still inside the outer one.
#guard nestedRebindEscapes #[ifNode #[ifNode #[rebindA] #[], readA] #[], returnZero] "a"

-- The rebind is in a `try` body and its handler reads `a`.
#guard nestedRebindEscapes #[tryNode #[rebindA] #[readA], returnZero] "a"

-- Every read of `a` follows the rebind inside the same block, where the fresh binding reaches it.
#guard !(nestedRebindEscapes #[ifNode #[rebindA, readA] #[], returnZero] "a")

-- The only read is in the other arm of the `if`, which never runs after the rebind.
#guard !(nestedRebindEscapes #[ifNode #[rebindA] #[readA], returnZero] "a")

-- A rebind at the top of the function body is not inside a block.
#guard !(nestedRebindEscapes #[rebindA, readA] "a")

-- A same-type reassignment inside the block is not a rebind to another type.
#guard !(nestedRebindEscapes #[ifNode #[sameTypeA] #[], readA] "a")

-- A rebind of `a` says nothing about `b`.
#guard !(nestedRebindEscapes #[ifNode #[rebindA] #[], readA] "b")

end PastaLean.ParamRebindScopeGuards
