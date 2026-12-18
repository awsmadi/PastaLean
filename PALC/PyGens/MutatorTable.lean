import PastaLean.PyGens.Calls.CallExpr
import PastaLean.PyGens.UseCases.ListComp

/-!
# The mutator table has exactly one source of truth

`Libraries.builtinMutator?` says WHICH builtin methods mutate their receiver, with what arity, and
whether they grow the receiver; every analysis in the pipeline reads it. `statementMutatorRebuild?`
says which RUNTIME FUNCTION rebuilds the receiver, and has to live where checked `Name` literals are
legal (`Libraries/Mutator.lean` is on the Mathlib-free side of the build). These guards hold the two
halves together, so extending one without the other fails the build instead of drifting apart —
which is how the nine independent lists this table replaced came to disagree.
-/

open Lean PastaLean

-- Every declared mutator either has a rebuild or is a documented exception.
#guard Libraries.builtinMutatorNames.all fun n =>
  (statementMutatorRebuild? n).isSome || statementMutatorExceptions.contains n

-- The exception list names only real mutators — a stale entry is itself drift.
#guard statementMutatorExceptions.all Libraries.isBuiltinMutator

-- `builtinMutatorNames` enumerates `builtinMutator?` exactly, so the Python driver (which is served
-- that list over `libraryInfo`) and the Lean analyses see the same set. A rebuild entry for a name
-- NOT in the table is dead code: the statement path takes its arity from `builtinMutator?`.
#guard Libraries.builtinMutatorNames.all Libraries.isBuiltinMutator

-- A value+mutate method (`valueAndMutateMethod?`) is a declared mutator, marked `paired`.
#guard ["pop", "popleft", "setdefault"].all fun n =>
  ((Libraries.builtinMutator? n).map (·.paired)).getD false

-- Only growing mutators get the re-reading index-`while` lowering of `for x in recv`.
#guard ["append", "appendleft", "extend", "extendleft", "insert"].all Libraries.builtinMutatorGrows

#guard !(["pop", "remove", "clear", "sort", "discard"].any Libraries.builtinMutatorGrows)

/-! ### Library members that return a value and change state

A comprehension whose element calls such a member (`heappop(h)`, `heappushpop(h, v)`) cannot be a
pure `map`. `Desugar` opens it into a loop where it is evaluated once; anywhere else
`imperativeComprehensionElement` must reject it. Both decide from the member's `mutator` in the
library's own table (`valueRestFns?`), so every such member counts, whatever its name. -/

/-- A call of `moduleName.memberName` with no arguments, stamped the way the Python driver stamps a
library reference. -/
private def libraryMemberCall (moduleName memberName : String) : Json :=
  Json.mkObj [("node_type", .str "Call"),
    ("func", Json.mkObj [("node_type", .str "Name"), ("id", .str memberName),
      ("library_module", .str moduleName), ("library_member", .str memberName)]),
    ("args", Json.arr #[]), ("keywords", Json.mkObj [])]

-- The heapq members that pop or replace, CPython's private max-heap half included.
#guard ["heappop", "heapreplace", "heappushpop", "_heappop_max", "_heapreplace_max"].all fun n =>
  imperativeComprehensionElement (libraryMemberCall "heapq" n)

-- Every library member whose mutator also yields a value, in every library.
#guard Libraries.behaviourTable.all fun (m, es) => es.all fun (n, b) =>
  !(b.mutator.any (·.valueRestFns?.isSome))
    || imperativeComprehensionElement (libraryMemberCall m n)
