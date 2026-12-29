"""Controllers are text: a Python function that anyone can read, and that can do nothing but arithmetic.

    def controller(obs, memory):
        room = 26.5 if obs["it_load"] > 0.9 else 27.0
        return {"room": room, "water": 10.0}

The text may come from a language model, so it is checked before it runs: only the grammar below, no imports, no
attributes beyond `math` and the methods of its own memory, no `while` and no recursion (it always ends), and a limit on
its size. What an engineer cannot read in a couple of minutes is not a result of this project.
"""
from __future__ import annotations

import ast
import math

from .plant import LEVERS, SENSORS, Controller

READS = ("month", "hour", *SENSORS, *LEVERS)
MAX_SIZE = 300                      # nodes of the syntax tree: about 30 lines
MAX_LOOP = 200
MATH = ("sqrt", "exp", "log", "sin", "cos", "tanh", "atan", "floor", "ceil", "pi")
BUILTINS = {"abs": abs, "min": min, "max": max, "round": round, "sum": sum, "len": len, "range": range, "float": float,
            "int": int, "bool": bool, "sorted": sorted, "enumerate": enumerate, "zip": zip}
METHODS = ("get", "setdefault", "append", "pop")
GRAMMAR = (
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return, ast.Assign, ast.AugAssign, ast.Expr, ast.If, ast.For,
    ast.Break, ast.Continue, ast.Pass, ast.Name, ast.Load, ast.Store, ast.Constant, ast.Dict, ast.List, ast.Tuple,
    ast.Subscript, ast.Slice, ast.Attribute, ast.Call, ast.IfExp, ast.Compare, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp,
    ast.Not, ast.USub, ast.UAdd, ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.FloorDiv, ast.Pow, ast.Eq,
    ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Is, ast.IsNot, ast.GeneratorExp, ast.ListComp,
    ast.comprehension,
)


class NotAllowed(ValueError):
    """The text is not a controller. The message says why, for whoever wrote it, person or model."""


def size(source: str) -> int:
    """How much there is to read: the nodes of the syntax tree, without comments, documentation or annotations."""
    return _count(_parse(source))


def load(source: str) -> Controller:
    """The function, ready to call. Raises NotAllowed if the text does anything that a controller has no need to do."""
    tree = _parse(source)
    check(tree)
    space: dict = {"__builtins__": {}, "math": math, **BUILTINS}
    exec(compile(tree, "controller", "exec"), space)        # noqa: S102  (checked above, and with no builtins)
    return space["controller"]


class _Bare(ast.NodeTransformer):
    """The code alone: no documentation and no annotations, which say nothing to the plant."""

    def visit_Module(self, node):
        return self._body(node)

    def visit_FunctionDef(self, node):
        node.returns = None
        for a in node.args.args:
            a.annotation = None
        return self._body(node)

    def visit_AnnAssign(self, node):
        if node.value is None:
            return None
        return ast.copy_location(ast.Assign(targets=[node.target], value=self.visit(node.value)), node)

    def _body(self, node):
        if ast.get_docstring(node) is not None:
            node.body = node.body[1:]
        self.generic_visit(node)
        node.body = node.body or [ast.Pass()]
        return node


def _parse(source: str) -> ast.Module:
    try:
        return ast.fix_missing_locations(_Bare().visit(ast.parse(source)))
    except (SyntaxError, ValueError, RecursionError) as e:
        raise NotAllowed(f"it is not valid Python: {e}") from None


def _count(tree: ast.Module) -> int:
    return sum(1 for node in ast.walk(tree) if not isinstance(node, (ast.Load, ast.Store)))


def check(tree: ast.Module) -> None:
    for node in ast.walk(tree):
        if not isinstance(node, GRAMMAR):
            raise NotAllowed(f"line {getattr(node, 'lineno', '?')}: {type(node).__name__} is not allowed")
    if (n := _count(tree)) > MAX_SIZE:
        raise NotAllowed(f"it is too long to be read: {n} nodes, and the limit is {MAX_SIZE}")
    known: set[str] = set()                     # the functions written so far: calling only those rules out recursion
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            if node.decorator_list or node.args.vararg or node.args.kwarg or node.args.kwonlyargs or node.args.defaults:
                raise NotAllowed(f"line {node.lineno}: a plain function, with no decorators, defaults or *args")
            _function(node, known)
            known.add(node.name)
        elif not isinstance(node, ast.Assign):
            raise NotAllowed(f"line {node.lineno}: outside the functions there can only be constants")
        else:
            _expressions(node, known)
    main = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "controller"), None)
    if main is None or [a.arg for a in main.args.args] != ["obs", "memory"]:
        raise NotAllowed("it needs a function called controller(obs, memory)")
    for node in ast.walk(main):
        if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "obs"
                and not (isinstance(node.slice, ast.Constant) and node.slice.value in READS)):
            raise NotAllowed(f"line {node.lineno}: obs only has {', '.join(READS)}")


def _function(function: ast.FunctionDef, known: set[str]) -> None:
    for node in ast.walk(function):
        if node is not function and isinstance(node, ast.FunctionDef):
            raise NotAllowed(f"line {node.lineno}: a function inside another")
    _expressions(function, known)


def _expressions(root: ast.AST, known: set[str]) -> None:
    strings = set()                             # text is only good as a key: "a" * 10**9 would fill the memory
    for node in ast.walk(root):
        if isinstance(node, ast.Subscript):
            strings.add(id(node.slice))
        elif isinstance(node, ast.Dict):
            strings.update(id(k) for k in node.keys)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.args:
            strings.add(id(node.args[0]))
        elif isinstance(node, ast.Compare) and isinstance(node.ops[0], (ast.In, ast.NotIn)):
            strings.add(id(node.left))
    for node in ast.walk(root):
        where = f"line {getattr(node, 'lineno', '?')}"
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            raise NotAllowed(f"{where}: names cannot start with an underscore")
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str) and id(node) not in strings:
                raise NotAllowed(f"{where}: text can only be the name of a reading or of a memory")
            if not isinstance(node.value, (str, int, float, bool, type(None))):
                raise NotAllowed(f"{where}: {type(node.value).__name__} is not allowed")
        if isinstance(node, ast.Attribute):
            of_math = isinstance(node.value, ast.Name) and node.value.id == "math"
            if node.attr not in (MATH if of_math else METHODS):
                raise NotAllowed(f"{where}: .{node.attr} is not allowed")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id not in BUILTINS and node.func.id not in known:
                raise NotAllowed(f"{where}: {node.func.id}() is not known here")
            if isinstance(node.func, ast.Name) and node.func.id == "range" and not all(
                    isinstance(a, ast.Constant) and isinstance(a.value, int) and abs(a.value) <= MAX_LOOP
                    for a in node.args):
                raise NotAllowed(f"{where}: range() with fixed numbers, {MAX_LOOP} at most")
            if not isinstance(node.func, (ast.Name, ast.Attribute)):
                raise NotAllowed(f"{where}: only functions with a name can be called")
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow) and not (
                    isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float))
                    and abs(node.right.value) <= 4):
                raise NotAllowed(f"{where}: powers with a fixed exponent, 4 at most")
            if isinstance(node.left, (ast.List, ast.Tuple)) or isinstance(node.right, (ast.List, ast.Tuple)):
                raise NotAllowed(f"{where}: arithmetic is for numbers")
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Name) and any(
                isinstance(n, ast.Attribute) and n.attr == "append" for n in ast.walk(node)):
            raise NotAllowed(f"{where}: a list cannot grow while it is read")
        if isinstance(node, (ast.For, ast.comprehension)):
            inside = node.iter
            if not (isinstance(inside, (ast.List, ast.Tuple)) or isinstance(inside, ast.Name) or (
                    isinstance(inside, ast.Call) and isinstance(inside.func, ast.Name)
                    and inside.func.id in ("range", "enumerate", "zip", "sorted"))):
                raise NotAllowed(f"line {getattr(inside, 'lineno', '?')}: loops go over range(), a list or a tuple")
